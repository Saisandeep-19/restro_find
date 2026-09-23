from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models.menu import Menu
from backend.models.menu_item import MenuItem
from backend.models.restaurant import Restaurant


def get_restaurants(db: Session) -> list[Restaurant]:
    stmt = select(Restaurant).order_by(Restaurant.name)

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