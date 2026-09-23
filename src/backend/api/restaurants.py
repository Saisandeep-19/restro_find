from fastapi import APIRouter, Depends, HTTPException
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
    db: Session = Depends(get_db),
):
    return get_restaurants(db)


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