
import logging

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


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI Assistant"])

client = genai.Client(
    api_key=settings.GEMINI_API_KEY.get_secret_value()
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)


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
        "Search available menu items stored in the RestroFind database. "
        "Use this when the user asks about a dish or wants to compare it."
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
                "description": "Optional restaurant name to narrow the search."
            }
        },
        "required": ["search_term"]
    }
}


COMPARISON_TOOL = {
    "type": "function",
    "name": "compare_menu_prices",
    "description": (
        "Compare final prices of a menu item across available ordering "
        "platforms. Use only a menu_item_id returned by search_menu_items."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "menu_item_id": {
                "type": "integer",
                "description": "Database ID returned by menu search."
            },
            "coupon_code": {
                "type": "string",
                "description": "Optional coupon code entered by the user."
            }
        },
        "required": ["menu_item_id"]
    }
}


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
            Restaurant.name.ilike(f"%{restaurant_name.strip()}%")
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

def execute_function(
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

    return {"error": "Unknown function."}


# --------------------------------------------------
# AI CHAT ENDPOINT
# --------------------------------------------------

@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    if (request.latitude is None) != (request.longitude is None):
        raise HTTPException(
            status_code=400,
            detail="Both latitude and longitude are required."
        )

    tools = [MENU_TOOL, COMPARISON_TOOL]

    if request.latitude is not None:
        tools.append(RESTAURANT_TOOL)

    prompt = f"""
    You are RestroFind's AI food assistant.

    Rules:
    - Give short, direct answers in simple English.
    - Keep responses within 2-3 sentences when possible.
    - Never invent restaurant names, menus, prices or offers.
    - Use menu search for food item requests.
    - Use price comparison only with a menu item ID returned by menu search.
    - If a user asks to compare a dish, search for it first.
    - If multiple matching menu items are found, ask the user which one
      they mean instead of choosing an arbitrary item.
    - Use nearby restaurant search for GPS-based discovery.
    - Ask the user to enable location if GPS is unavailable.
    - OpenStreetMap restaurants do not have verified menu prices.
    - Never compare prices for restaurants or menu items absent from
      the database.
    - If no database results exist, clearly explain that.
    - Never claim an order has been placed.

    User message: {request.message}
    """

    found_restaurants = []
    found_menu_items = []
    found_comparisons = []

    try:

        # First Gemini interaction
        interaction = client.interactions.create(
            model=settings.GEMINI_MODEL,
            input=prompt,
            tools=tools
        )

        # Allow multiple rounds of function calling
        for _ in range(5):

            function_calls = [
                step
                for step in (interaction.steps or [])
                if step.type == "function_call"
            ]

            if not function_calls:
                break

            function_results = []

            for step in function_calls:

                arguments = dict(step.arguments or {})

                result = execute_function(
                    name=step.name,
                    arguments=arguments,
                    request=request,
                    db=db
                )

                # Wrap list results in dictionaries.
                # The Interactions API expects an object result.

                if step.name == "search_nearby_restaurants":

                    if isinstance(result, list):
                        found_restaurants.extend(result)
                        result_payload = {
                            "restaurants": result
                        }
                    else:
                        result_payload = result

                elif step.name == "search_menu_items":

                    if isinstance(result, list):
                        found_menu_items.extend(result)
                        result_payload = {
                            "menu_items": result
                        }
                    else:
                        result_payload = result

                elif step.name == "compare_menu_prices":

                    if isinstance(result, list):
                        found_comparisons.extend(result)
                        result_payload = {
                            "comparisons": result
                        }

                    elif isinstance(result, dict):
                        if isinstance(result.get("results"), list):
                            found_comparisons.extend(result["results"])

                        result_payload = result

                    else:
                        result_payload = {
                            "result": result
                        }

                else:
                    result_payload = {
                        "result": result
                    }

                function_results.append(
                    {
                        "type": "function_result",
                        "name": step.name,
                        "call_id": step.id,
                        "result": jsonable_encoder(result_payload)
                    }
                )

            # Send function results back to Gemini
            interaction = client.interactions.create(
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
