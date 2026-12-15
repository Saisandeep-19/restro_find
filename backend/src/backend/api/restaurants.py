
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.core.database import get_db

from backend.schemas.restaurant import (
    MenuItemResponse,
    RestaurantDetail,
    RestaurantSummary,
    NearbyRestaurantResponse,
    DiscoveredRestaurantResponse,
)

from backend.services.restaurant_service import (
    get_restaurant,
    get_restaurant_menu,
    get_restaurants,
    get_nearby_restaurants,
)

from backend.services.osm_service import discover_nearby_restaurants


router = APIRouter(
    prefix="/restaurants",
    tags=["Restaurants"],
)


@router.get("/", response_model=list[RestaurantSummary])
def list_restaurants(
    search: str | None = Query(default=None, max_length=100),
    category: str | None = Query(default=None, max_length=50),
    min_rating: float | None = Query(default=None, ge=0, le=5),
    location: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    sort_by: str = Query(default="name", pattern="^(name|rating)$"),
    sort_order: str = Query(default="asc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
):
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


# GPS-based nearby restaurant search from PostgreSQL
@router.get(
    "/nearby",
    response_model=list[NearbyRestaurantResponse],
)
def nearby_restaurants(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(default=10, gt=0, le=100),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return get_nearby_restaurants(
        db,
        latitude=latitude,
        longitude=longitude,
        radius_km=radius_km,
        limit=limit,
    )


# Automatic restaurant discovery using OpenStreetMap
@router.get(
    "/discover",
    response_model=list[DiscoveredRestaurantResponse],
)
def discover_restaurants(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(default=10, gt=0, le=25),
    limit: int = Query(default=20, ge=1, le=50),
):
    try:
        return discover_nearby_restaurants(
            latitude=latitude,
            longitude=longitude,
            radius_km=radius_km,
            limit=limit,
        )

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        )


@router.get(
    "/{restaurant_id}",
    response_model=RestaurantDetail,
)
def restaurant_details(
    restaurant_id: int,
    db: Session = Depends(get_db),
):
    restaurant = get_restaurant(db, restaurant_id)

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
    restaurant = get_restaurant(db, restaurant_id)

    if restaurant is None:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found",
        )

    return get_restaurant_menu(db, restaurant_id)
