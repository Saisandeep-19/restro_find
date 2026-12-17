
import logging
import re
from difflib import SequenceMatcher

from fastapi import APIRouter, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from google import genai

from backend.core.config import settings
from backend.core.database import get_db

from backend.models.menu import Menu
from backend.models.menu_item import MenuItem
from backend.models.restaurant import Restaurant

from backend.services.osm_service import discover_nearby_restaurants
from backend.services.database_comparison_service import get_platform_prices
from backend.services.comparison_service import compare_prices
from backend.services.offer_service import is_offer_valid
from backend.services.swiggy_service import search_menu


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI Assistant"])

client = genai.Client(
    api_key=settings.GEMINI_API_KEY.get_secret_value()
)


# --------------------------------------------------
# REQUEST AND RESPONSE MODELS
# --------------------------------------------------

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)

    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)

    address_id: str | None = None

    history: list[dict] = Field(
        default_factory=list,
        max_length=12
    )


class ChatResponse(BaseModel):
    reply: str
    restaurants: list[dict] = Field(default_factory=list)
    menu_items: list[dict] = Field(default_factory=list)
    comparisons: list[dict] = Field(default_factory=list)


# --------------------------------------------------
# GEMINI FUNCTION DECLARATIONS
# --------------------------------------------------

RESTAURANT_TOOL = {
    "type": "function",
    "name": "search_nearby_restaurants",
    "description": (
        "Find real nearby restaurants using OpenStreetMap "
        "and the user's GPS location."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "radius_km": {
                "type": "number",
                "description": "Search radius in kilometers. Default is 5."
            }
        },
        "required": []
    }
}


MENU_TOOL = {
    "type": "function",
    "name": "search_menu_items",
    "description": (
        "Search available menu items stored in the RestroFind database."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "search_term": {
                "type": "string",
                "description": "Food or menu item name to search for."
            },
            "restaurant_name": {
                "type": "string",
                "description": "Optional restaurant name."
            }
        },
        "required": ["search_term"]
    }
}


COMPARISON_TOOL = {
    "type": "function",
    "name": "compare_menu_prices",
    "description": (
        "Compare prices using the existing RestroFind database. "
        "Use only a menu_item_id returned by search_menu_items."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "menu_item_id": {
                "type": "integer"
            },
            "coupon_code": {
                "type": "string"
            }
        },
        "required": ["menu_item_id"]
    }
}


SWIGGY_MENU_TOOL = {
    "type": "function",
    "name": "search_swiggy_menu",
    "description": (
        "Search live Swiggy menu items by dish name. "
        "Use this for live food searches when a Swiggy address "
        "has been selected. Returns actual menu items, prices, "
        "restaurant names, ratings and distances when available. "
        "Never invent results."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Dish or food name to search for."
            },
            "restaurant_id": {
                "type": "string",
                "description": "Optional Swiggy restaurant ID."
            },
            "offset": {
                "type": "integer",
                "description": "Pagination offset. Start with 0."
            },
            "veg_filter": {
                "type": "integer",
                "description": "1 for vegetarian, 0 for non-vegetarian."
            }
        },
        "required": ["query"]
    }
}


# --------------------------------------------------
# SWIGGY RESULT EXTRACTION
# --------------------------------------------------

def extract_swiggy_items(result):
    if isinstance(result, list):
        return result

    if not isinstance(result, dict):
        return []

    possible_keys = [
        "items",
        "menuItems",
        "menu_items",
        "results",
        "data"
    ]

    for key in possible_keys:
        value = result.get(key)

        if isinstance(value, list):
            return value

        if isinstance(value, dict):
            nested = extract_swiggy_items(value)

            if nested:
                return nested

    return []


# --------------------------------------------------
# SWIGGY ITEM NORMALIZATION
# --------------------------------------------------

def get_value(item, *keys, default=None):
    if not isinstance(item, dict):
        return default

    for key in keys:
        value = item.get(key)

        if value is not None:
            return value

    return default


def normalize_swiggy_item(item):
    if not isinstance(item, dict):
        return None

    restaurant = item.get("restaurant") or {}

    name = get_value(
        item,
        "name",
        "itemName",
        "item_name",
        "menuItemName",
        "menu_item_name",
        "dishName",
        default=""
    )

    restaurant_name = get_value(
        item,
        "restaurantName",
        "restaurant_name",
        default=get_value(restaurant, "name", default="")
    )

    price = get_value(
        item,
        "price",
        "finalPrice",
        "final_price",
        "displayPrice",
        "display_price"
    )

    rating = get_value(
        item,
        "restaurantRating",
        "restaurant_rating",
        "avgRating",
        "avg_rating",
        default=get_value(restaurant, "avgRating")
    )

    distance = get_value(
        item,
        "distanceKm",
        "distance_km",
        "distance"
    )

    if not name or price is None:
        return None

    try:
        price = float(price)
    except (ValueError, TypeError):
        return None

    try:
        rating = float(rating) if rating is not None else None
    except (ValueError, TypeError):
        rating = None

    try:
        distance = float(distance) if distance is not None else None
    except (ValueError, TypeError):
        distance = None

    return {
        "item_name": str(name),
        "price": price,
        "restaurant_name": str(
            restaurant_name or "Unknown restaurant"
        ),
        "restaurant_id": get_value(
            item,
            "restaurantId",
            "restaurant_id",
            default=get_value(restaurant, "id")
        ),
        "menu_item_id": get_value(
            item,
            "id",
            "menuItemId",
            "menu_item_id"
        ),
        "restaurant_rating": rating,
        "distance_km": distance,
        "is_veg": get_value(item, "isVeg", "is_veg"),
        "availability": get_value(
            item,
            "availabilityStatus",
            "availability_status"
        ),
        "match_type": "similar",
        "match_score": 0,
        "value_score": 0,
        "recommendation_rank": 0,
        "is_cheapest": False
    }


# --------------------------------------------------
# DISH MATCHING
# --------------------------------------------------

def normalize_dish_name(name):
    name = str(name).lower()
    name = re.sub(r"[^a-z0-9\s]", " ", name)

    ignored = {
        "the",
        "with",
        "and",
        "special",
        "best",
        "combo",
        "offer"
    }

    words = [
        word for word in name.split()
        if word not in ignored
    ]

    return " ".join(words)


def match_dish(query, item_name):
    query = normalize_dish_name(query)
    item_name = normalize_dish_name(item_name)

    if not query or not item_name:
        return 0

    if query == item_name:
        return 1.0

    similarity = SequenceMatcher(
        None,
        query,
        item_name
    ).ratio()

    query_words = set(query.split())
    item_words = set(item_name.split())

    overlap = len(query_words & item_words) / max(
        len(query_words),
        1
    )

    return max(similarity, overlap * 0.9)


# --------------------------------------------------
# BEST VALUE RANKING
# --------------------------------------------------

def rank_swiggy_items(items, query):
    ranked = []

    for item in items:
        score = match_dish(
            query,
            item["item_name"]
        )

        item["match_score"] = round(score, 2)

        if score >= 0.65:
            item["match_type"] = (
                "exact" if score >= 0.95 else "similar"
            )

            ranked.append(item)

    if not ranked:
        return []

    prices = [item["price"] for item in ranked]

    min_price = min(prices)
    max_price = max(prices)

    for item in ranked:
        price = item["price"]
        rating = item["restaurant_rating"]
        distance = item["distance_km"]

        price_score = (
            1 if max_price == min_price
            else (max_price - price) / (max_price - min_price)
        )

        rating_score = (
            rating / 5 if rating is not None else 0
        )

        distance_score = (
            1 / (1 + distance)
            if distance is not None else 0
        )

        item["value_score"] = round(
            price_score * 0.50
            + rating_score * 0.35
            + distance_score * 0.15,
            3
        )

    ranked.sort(
        key=lambda item: (
            -item["value_score"],
            item["price"]
        )
    )

    for index, item in enumerate(ranked):
        item["recommendation_rank"] = index + 1
        item["is_cheapest"] = item["price"] == min_price

    return ranked


# --------------------------------------------------
# DATABASE MENU SEARCH
# --------------------------------------------------

def search_menu_items(
    db: Session,
    search_term: str,
    restaurant_name: str | None = None
):
    stmt = (
        select(
            MenuItem.id,
            MenuItem.name,
            MenuItem.description,
            MenuItem.category,
            MenuItem.base_price,
            Restaurant.id.label("restaurant_id"),
            Restaurant.name.label("restaurant_name")
        )
        .join(Menu, Menu.id == MenuItem.menu_id)
        .join(Restaurant, Restaurant.id == Menu.restaurant_id)
        .where(
            MenuItem.is_available.is_(True),
            MenuItem.name.ilike(f"%{search_term.strip()}%")
        )
        .order_by(MenuItem.name)
        .limit(10)
    )

    if restaurant_name:
        stmt = stmt.where(
            Restaurant.name.ilike(
                f"%{restaurant_name.strip()}%"
            )
        )

    rows = db.execute(stmt).all()

    return [
        {
            "menu_item_id": row.id,
            "item_name": row.name,
            "description": row.description,
            "category": row.category,
            "base_price": float(row.base_price),
            "restaurant_id": row.restaurant_id,
            "restaurant_name": row.restaurant_name
        }
        for row in rows
    ]


# --------------------------------------------------
# DATABASE PRICE COMPARISON
# --------------------------------------------------

def compare_menu_prices(
    db: Session,
    menu_item_id: int,
    coupon_code: str | None = None
):
    platform_prices = get_platform_prices(db, menu_item_id)

    if not platform_prices:
        return {
            "message": "No platform prices are available for this menu item.",
            "results": []
        }

    if coupon_code:
        entered_coupon = coupon_code.strip().upper()

        if not entered_coupon:
            return {"error": "Coupon code cannot be empty."}

        coupon_exists = any(
            offer.coupon_code
            and offer.coupon_code.strip().upper() == entered_coupon
            and is_offer_valid(offer)
            for platform in platform_prices
            for offer in platform.get("offers", [])
        )

        if not coupon_exists:
            return {
                "error": "Invalid, inactive or expired coupon code."
            }

    results = compare_prices(
        platform_prices,
        coupon_code=coupon_code
    )

    return jsonable_encoder(results)


# --------------------------------------------------
# FUNCTION EXECUTION
# --------------------------------------------------

async def execute_function(
    name: str,
    arguments: dict,
    request: ChatRequest,
    db: Session
):
    if name == "search_nearby_restaurants":

        if request.latitude is None or request.longitude is None:
            return {"error": "GPS location is required."}

        radius = float(arguments.get("radius_km", 5))

        if not 0.5 <= radius <= 30:
            return {
                "error": "Search radius must be between 0.5 and 30 km."
            }

        return discover_nearby_restaurants(
            latitude=request.latitude,
            longitude=request.longitude,
            radius_km=radius,
            limit=20
        )

    if name == "search_menu_items":

        search_term = arguments.get("search_term", "").strip()

        if not search_term:
            return {"error": "A food item name is required."}

        return search_menu_items(
            db,
            search_term,
            arguments.get("restaurant_name")
        )

    if name == "compare_menu_prices":

        menu_item_id = int(arguments["menu_item_id"])

        return compare_menu_prices(
            db,
            menu_item_id,
            arguments.get("coupon_code")
        )

    if name == "search_swiggy_menu":

        if not request.address_id:
            return {"error": "No Swiggy address selected."}

        query = arguments.get("query", "").strip()

        if not query:
            return {"error": "A food item name is required."}

        logger.info("Searching live Swiggy menu: %s", query)

        result = await search_menu(
            query=query,
            address_id=request.address_id,
            restaurant_id=arguments.get("restaurant_id"),
            offset=arguments.get("offset", 0),
            veg_filter=arguments.get("veg_filter")
        )

        logger.info("Swiggy menu search completed.")

        return result

    return {"error": "Unknown function."}


# --------------------------------------------------
# AI CHAT ENDPOINT
# --------------------------------------------------

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    if (request.latitude is None) != (request.longitude is None):
        raise HTTPException(
            status_code=400,
            detail="Both latitude and longitude are required."
        )

    address_id = (
        request.address_id.strip()
        if request.address_id
        else None
    )

    tools = [MENU_TOOL, COMPARISON_TOOL]

    if request.latitude is not None:
        tools.append(RESTAURANT_TOOL)

    if address_id:
        tools.append(SWIGGY_MENU_TOOL)

    logger.info("Swiggy address selected: %s", bool(address_id))
    logger.info("Swiggy tool registered: %s", bool(address_id))

    if address_id:
        address_context = (
            "A Swiggy delivery address IS ALREADY SELECTED. "
            "You MUST use search_swiggy_menu for live food searches. "
            "Never ask the user to select an address."
        )
    else:
        address_context = (
            "No Swiggy delivery address is selected. "
            "Ask the user to select a saved address before "
            "performing live Swiggy searches."
        )

    history_context = "\n".join(
        f"{item['role']}: {str(item.get('content', item.get('text', '')))[:1000]}"
        for item in request.history[-12:]
        if item.get("role") in {"user", "assistant"}
        and isinstance(item.get("content", item.get("text")), str)
    )

    prompt = f"""
You are RestroFind's AI food assistant.

DELIVERY ADDRESS STATUS:
{address_context}

CONVERSATION HISTORY:
{history_context}

CURRENT USER MESSAGE:
{request.message}

IMPORTANT TOOL INSTRUCTIONS:

- If a Swiggy address is selected and the user asks about food,
  dishes, prices or restaurants serving a dish, CALL search_swiggy_menu.
- Never answer a live food search without first calling the tool.
- Do not use the old database menu as a substitute for live Swiggy data.
- Use only actual results returned by Swiggy.
- For follow-up questions, use the conversation history.

GENERAL RULES:

- Give short, direct answers in simple English.
- Never invent restaurant names, dishes, prices, ratings or offers.
- Clearly distinguish exact dish matches from similar variants.
- Explain when a result is a similar dish rather than an exact match.
- Identify the cheapest matching dish.
- Use value_score to explain best-value recommendations.
- Consider price, rating and distance.
- Show restaurant name, menu price, rating and distance when available.
- Never invent missing information.
- Menu prices are not final checkout prices.
- Do not compare old database prices with live Swiggy prices.
- Use OpenStreetMap only for nearby restaurant discovery.
- Never claim that an order has been placed.
"""

    found_restaurants = []
    found_menu_items = []
    found_comparisons = []

    try:
        interaction = await __import__("asyncio").to_thread(
            client.interactions.create,
            model=settings.GEMINI_MODEL,
            input=prompt,
            tools=tools
        )

        for round_number in range(5):

            function_calls = [
                step
                for step in (interaction.steps or [])
                if step.type == "function_call"
            ]

            logger.info(
                "Gemini function calls in round %s: %s",
                round_number + 1,
                len(function_calls)
            )

            if not function_calls:
                break

            function_results = []

            for step in function_calls:

                arguments = dict(step.arguments or {})

                logger.info("Gemini requested: %s", step.name)

                result = await execute_function(
                    name=step.name,
                    arguments=arguments,
                    request=request,
                    db=db
                )

                if step.name == "search_nearby_restaurants":

                    if isinstance(result, list):
                        found_restaurants.extend(result)
                        result_payload = {"restaurants": result}
                    else:
                        result_payload = result

                elif step.name == "search_menu_items":

                    if isinstance(result, list):
                        result_payload = {"menu_items": result}
                    else:
                        result_payload = result

                elif step.name == "search_swiggy_menu":

                    raw_items = extract_swiggy_items(result)

                    normalized_items = []

                    for raw_item in raw_items:
                        item = normalize_swiggy_item(raw_item)

                        if item:
                            normalized_items.append(item)

                    ranked_items = rank_swiggy_items(
                        normalized_items,
                        arguments.get("query", "")
                    )

                    found_menu_items.extend(ranked_items)

                    # Build a separate restaurant list from actual Swiggy results.
                    existing_restaurant_keys = {
                        (
                            f"id:{item.get('restaurant_id')}"
                            if item.get("restaurant_id") is not None
                            else f"name:{str(item.get('restaurant_name', item.get('name', ''))).casefold()}"
                        )
                        for item in found_restaurants
                    }

                    for menu_item in ranked_items:
                        restaurant_id = menu_item.get("restaurant_id")
                        restaurant_name = menu_item.get("restaurant_name")

                        if not restaurant_name:
                            continue

                        restaurant_key = (
                            f"id:{restaurant_id}"
                            if restaurant_id is not None
                            else f"name:{restaurant_name.casefold()}"
                        )

                        if restaurant_key in existing_restaurant_keys:
                            continue

                        found_restaurants.append({
                            "restaurant_id": restaurant_id,
                            "restaurant_name": restaurant_name,
                            "restaurant_rating": menu_item.get("restaurant_rating"),
                            "distance_km": menu_item.get("distance_km"),
                        })

                        existing_restaurant_keys.add(restaurant_key)

                    result_payload = {
                        "restaurants": found_restaurants,
                        "menu_items": ranked_items,
                        "total_results": len(ranked_items),
                        "cheapest_price": min(
                            (
                                item["price"]
                                for item in ranked_items
                            ),
                            default=None
                        )
                    }

                    logger.info(
                        "Swiggy menu items extracted: %s",
                        len(ranked_items)
                    )

                elif step.name == "compare_menu_prices":

                    if isinstance(result, list):
                        found_comparisons.extend(result)
                        result_payload = {"comparisons": result}

                    elif isinstance(result, dict):

                        if isinstance(result.get("results"), list):
                            found_comparisons.extend(
                                result["results"]
                            )

                        result_payload = result

                    else:
                        result_payload = {"result": result}

                else:
                    result_payload = {"result": result}

                function_results.append(
                    {
                        "type": "function_result",
                        "name": step.name,
                        "call_id": step.id,
                        "result": jsonable_encoder(result_payload)
                    }
                )

            interaction = await __import__("asyncio").to_thread(
                client.interactions.create,
                model=settings.GEMINI_MODEL,
                previous_interaction_id=interaction.id,
                tools=tools,
                input=function_results
            )

        reply = (
            interaction.output_text
            or "I couldn't generate a response. Please try again."
        )

        return ChatResponse(
            reply=reply,
            restaurants=found_restaurants,
            menu_items=found_menu_items,
            comparisons=found_comparisons
        )

    except HTTPException:
        raise

    except Exception as e:

        logger.exception(
            "RestroFind AI request failed: %s",
            type(e).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="AI request failed. Check the backend terminal."
        )
