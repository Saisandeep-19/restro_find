
from sqlalchemy import select, asc, desc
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

    if search:
        stmt = stmt.where(
            Restaurant.name.ilike(f"%{search}%")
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
            .where(Category.name.ilike(f"%{category}%"))
        )

    if min_rating is not None:
        stmt = stmt.where(Restaurant.rating >= min_rating)

    if location:
        stmt = stmt.where(
            Restaurant.address.ilike(f"%{location}%")
        )

    sort_column = getattr(Restaurant, sort_by)
    sort_function = asc if sort_order == "asc" else desc

    stmt = (
        stmt
        .distinct()
        .order_by(sort_function(sort_column), Restaurant.id)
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
