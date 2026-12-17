
import logging

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from backend.services.swiggy_service import get_saved_addresses, search_menu


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/swiggy", tags=["Swiggy"])


class MenuSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=100)
    address_id: str = Field(min_length=1)
    restaurant_id: str | None = None
    offset: int = Field(default=0, ge=0)
    veg_filter: int | None = Field(default=None, ge=0, le=1)


@router.get("/addresses")
async def saved_addresses(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
):
    try:
        addresses = await get_saved_addresses(latitude, longitude)
        return {"addresses": addresses, "total": len(addresses)}

    except Exception as error:
        logger.exception(
            "Swiggy address lookup failed: %s",
            type(error).__name__,
        )
        raise HTTPException(
            status_code=502,
            detail="Could not retrieve Swiggy addresses.",
        )


@router.post("/menu")
async def live_menu_search(request: MenuSearchRequest):
    query = request.query.strip()

    if not query:
        raise HTTPException(
            status_code=400,
            detail="Search query cannot be empty.",
        )

    try:
        return await search_menu(
            query=query,
            address_id=request.address_id,
            restaurant_id=request.restaurant_id,
            offset=request.offset,
            veg_filter=request.veg_filter,
        )

    except Exception as error:
        logger.exception(
            "Swiggy menu search failed: %s",
            type(error).__name__,
        )
        raise HTTPException(
            status_code=502,
            detail="Swiggy menu search failed. Check the backend terminal.",
        )
