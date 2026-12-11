from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.core.database import get_db
from backend.schemas.restaurant import (
    MenuItemResponse,
    RestaurantDetail,
    RestaurantSummary,
)
from backend.services.restaurant_service import (
    get_restaurant,
    get_restaurant_menu,
    get_restaurants,
)

router = APIRouter(
    prefix="/restaurants",
    tags=["Restaurants"],
)




@router.get(
    "/",
    response_model=list[RestaurantSummary],
)
def list_restaurants(
    search: str | None = None,
    category: str | None = None,
    min_rating: float | None = None,
    location: str | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    sort_by: str = Query(default="name", pattern="^(name|rating)$"),
    sort_order: str = Query(default="asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
    if min_rating is not None and not 0 <= min_rating <= 5:
        raise HTTPException(
            status_code=400,
            detail="Rating must be between 0 and 5",
        )

    return get_restaurants(
        db,
        search=search,
        category=category,
        min_rating=min_rating,
        location=location,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_order=sort_order,
    )

@router.get(
    "/{restaurant_id}",
    response_model=RestaurantDetail,
)
def restaurant_details(
    restaurant_id: int,
    db: Session = Depends(get_db),
):
    restaurant = get_restaurant(
        db,
        restaurant_id,
    )

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found",
        )

    return restaurant

@router.get(
    "/{restaurant_id}/menu",
    response_model=list[MenuItemResponse],
)
def restaurant_menu(
    restaurant_id: int,
    db: Session = Depends(get_db),
):
    restaurant = get_restaurant(
        db,
        restaurant_id,
    )

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found",
        )

    return get_restaurant_menu(
        db,
        restaurant_id,
    )