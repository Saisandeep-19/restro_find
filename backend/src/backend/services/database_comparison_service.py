from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.models.price import MenuItemPrice
from backend.models.restaurant_platform import RestaurantPlatform
from backend.models.menu_item import MenuItem
from backend.models.platform import Platform
from backend.models.offer import Offer

def get_platform_prices(
    db: Session,
    menu_item_id: int,
) -> list[dict]:

    stmt = (
        select(
            Platform.id.label("platform_id"),
            Platform.name.label("platform"),
            MenuItem.id.label("menu_item_id"),
            MenuItem.name.label("item_name"),
            MenuItemPrice.price,
            MenuItemPrice.delivery_fee,
            MenuItemPrice.packaging_fee,
            MenuItemPrice.platform_fee,
            MenuItemPrice.tax,
            RestaurantPlatform.restaurant_id,
            RestaurantPlatform.restaurant_url.label("restaurant_url"),
        )
        .join(
            RestaurantPlatform,
            RestaurantPlatform.platform_id == Platform.id,
        )
        .join(
            MenuItemPrice,
            MenuItemPrice.restaurant_platform_id
            == RestaurantPlatform.id,
        )
        .join(
            MenuItem,
            MenuItem.id == MenuItemPrice.menu_item_id,
        )
        .where(MenuItem.id == menu_item_id)
    )

    rows = db.execute(stmt).all()

    results = []

    for row in rows:

        offer_stmt = (
            select(Offer)
            .where(
                Offer.platform_id == row.platform_id,
                Offer.is_active.is_(True),
                (
                    (Offer.restaurant_id == row.restaurant_id)
                    | (Offer.restaurant_id.is_(None))
                ),
            )
        )

        offers = db.execute(offer_stmt).scalars().all()

        results.append(
            {
                "platform_id": row.platform_id,
                "platform": row.platform,
                "menu_item_id": row.menu_item_id,
                "item_name": row.item_name,
                "price": row.price,
                "delivery_fee": row.delivery_fee,
                "packaging_fee": row.packaging_fee,
                "platform_fee": row.platform_fee,
                "tax": row.tax,
                "offers": offers,
            }
        )

    return results