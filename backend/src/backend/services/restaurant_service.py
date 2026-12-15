from math import radians, sin, cos, sqrt, atan2
from sqlalchemy import select, asc, desc, or_, exists
from sqlalchemy.orm import Session

from backend.models.menu import Menu
from backend.models.menu_item import MenuItem
from backend.models.restaurant import Restaurant
from backend.models.category import Category
from backend.models.restaurant_category import RestaurantCategory

def get_restaurants(
    db: Session,
    search: str | None = None,
    category: str | None = None,
    min_rating: float | None = None,
    location: str | None = None,
    limit: int = 20,
    offset: int = 0,
    sort_by: str = "name",
    sort_order: str = "asc",
) -> list[Restaurant]:

    stmt = select(Restaurant)

    if search and search.strip():
        search_text = f"%{search.strip()}%"

        menu_item_match = exists(
            select(MenuItem.id)
            .join(Menu, Menu.id == MenuItem.menu_id)
            .where(
                Menu.restaurant_id == Restaurant.id,
                MenuItem.name.ilike(search_text),
            )
        )

        stmt = stmt.where(
            or_(
                Restaurant.name.ilike(search_text),
                menu_item_match,
            )
        )

    if category:
        stmt = (
            stmt.join(
                RestaurantCategory,
                RestaurantCategory.restaurant_id == Restaurant.id,
            )
            .join(
                Category,
                Category.id == RestaurantCategory.category_id,
            )
            .where(Category.name.ilike(f"%{category.strip()}%"))
        )

    if min_rating is not None:
        stmt = stmt.where(Restaurant.rating >= min_rating)

    if location and location.strip():
        stmt = stmt.where(
            Restaurant.address.ilike(f"%{location.strip()}%")
        )

    sort_column = getattr(Restaurant, sort_by)
    sort_function = asc if sort_order == "asc" else desc

    stmt = (
        stmt
        .distinct()
        .order_by(
            sort_function(sort_column).nulls_last(),
            Restaurant.id,
        )
        .offset(offset)
        .limit(limit)
    )

    return list(db.scalars(stmt).all())

def get_restaurant(
    db: Session,
    restaurant_id: int,
) -> Restaurant | None:

    stmt = select(Restaurant).where(
        Restaurant.id == restaurant_id
    )

    return db.scalar(stmt)

def get_restaurant_menu(
    db: Session,
    restaurant_id: int,
) -> list[MenuItem]:

    stmt = (
        select(MenuItem)
        .join(Menu, Menu.id == MenuItem.menu_id)
        .where(Menu.restaurant_id == restaurant_id)
        .order_by(MenuItem.name)
    )

    return list(db.scalars(stmt).all())

def calculate_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float,
) -> float:

    earth_radius = 6371

    lat1 = radians(lat1)
    lon1 = radians(lon1)
    lat2 = radians(lat2)
    lon2 = radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return earth_radius * c


def get_nearby_restaurants(
    db: Session,
    latitude: float,
    longitude: float,
    radius_km: float = 10,
    limit: int = 20,
) -> list[Restaurant]:

    stmt = select(Restaurant).where(
        Restaurant.latitude.is_not(None),
        Restaurant.longitude.is_not(None),
    )

    restaurants = db.scalars(stmt).all()

    nearby = []

    for restaurant in restaurants:

        distance = calculate_distance(
            latitude,
            longitude,
            restaurant.latitude,
            restaurant.longitude,
        )

        if distance <= radius_km:
            restaurant.distance_km = round(distance, 2)
            nearby.append(restaurant)

    nearby.sort(key=lambda x: x.distance_km)

    return nearby[:limit]