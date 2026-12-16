
import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from google import genai

from backend.core.config import settings
from backend.services.osm_service import discover_nearby_restaurants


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
    restaurants: list[dict] = []


RESTAURANT_TOOL = {
    "type": "function",
    "name": "search_nearby_restaurants",
    "description": (
        "Search for real restaurants near the user's current GPS "
        "location using OpenStreetMap. Use this when the user asks "
        "to find nearby restaurants or restaurants within a distance."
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


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    if (request.latitude is None) != (request.longitude is None):
        raise HTTPException(
            status_code=400,
            detail="Both latitude and longitude are required."
        )

    tools = []
    if request.latitude is not None:
        tools = [RESTAURANT_TOOL]

    prompt = f"""
    You are RestroFind's AI food assistant.

    Rules:
    - Give short, direct answers.
    - Use simple English.
    - Keep responses within 2-3 sentences when possible.
    - Never invent restaurant names, prices, menus or offers.
    - Use the restaurant search function for nearby restaurant requests.
    - If GPS coordinates are unavailable, ask the user to enable location.
    - Do not claim that a restaurant was found unless the tool returns it.
    - OSM discovery does not provide verified menu prices.

    User message: {request.message}
    """

    try:
        interaction = client.interactions.create(
            model=settings.GEMINI_MODEL,
            input=prompt,
            tools=tools
        )

        found_restaurants = []

        function_results = []

        for step in interaction.steps or []:

            if (
                step.type == "function_call"
                and step.name == "search_nearby_restaurants"
            ):
                radius = float(
                    step.arguments.get("radius_km", 5)
                )

                if not 0.5 <= radius <= 30:
                    result = {
                        "error": "Search radius must be between 0.5 and 30 km."
                    }
                else:
                    found_restaurants = discover_nearby_restaurants(
                        latitude=request.latitude,
                        longitude=request.longitude,
                        radius_km=radius,
                        limit=20
                    )

                    result = {
                        "count": len(found_restaurants),
                        "restaurants": found_restaurants
                    }

                function_results.append({
                    "type": "function_result",
                    "name": step.name,
                    "call_id": step.id,
                    "result": result
                })

        if function_results:
            interaction = client.interactions.create(
                model=settings.GEMINI_MODEL,
                previous_interaction_id=interaction.id,
                tools=tools,
                input=function_results
            )

        return ChatResponse(
            reply=interaction.output_text or "I couldn't generate a response.",
            restaurants=found_restaurants
        )

    except Exception as e:
        logger.exception(
            "RestroFind AI request failed: %s",
            type(e).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="AI request failed. Check the backend terminal."
        )
