from decimal import Decimal
from sqlalchemy import select
from backend.core.database import SessionLocal
from backend.models.category import Category
from backend.models.menu import Menu
from backend.models.menu_item import MenuItem
from backend.models.platform import Platform
from backend.models.price import MenuItemPrice
from backend.models.restaurant import Restaurant
from backend.models.restaurant_category import RestaurantCategory
from backend.models.restaurant_platform import RestaurantPlatform

def seed_database():
    db = SessionLocal()
    try:
        restaurant = Restaurant(
                name="Spice Garden",
                description="Indian restaurant serving biryani and other dishes.",
                address="Nizamabad, Telangana",
                latitude=18.6725,
                longitude=78.0941,
                rating=4.3,
                review_count=1250,
            )
        db.add(restaurant)
        db.flush()
        
        category = Category(name="Biryani")
        db.add(category)
        db.flush()
        
        db.add(RestaurantCategory(restaurant_id=restaurant.id, category_id=category.id))
        menu = Menu(name="Main Menu", restaurant_id=restaurant.id)
        db.add(menu)
        db.flush()
        
        menu_item = MenuItem(
                menu_id=menu.id,
                name="Chicken Biryani",
                description="Fragrant basmati rice with chicken and spices.",
                category="Biryani",
                base_price=Decimal("250.00"),
                is_available=True,
            )
        db.add(menu_item)
        db.flush()
        
        platform_a = Platform(
            name="Platform A",
            website_url="https://example.com/platform-a",
        )

        platform_b = Platform(
            name="Platform B",
            website_url="https://example.com/platform-b",
        )

        db.add_all([platform_a, platform_b])
        db.flush()
        
        restaurant_platform_a = RestaurantPlatform(
                restaurant_id=restaurant.id,
                platform_id=platform_a.id,
                external_restaurant_id="A-SPICE-001",
                restaurant_url="https://example.com/platform-a/spice-garden",
            )

        restaurant_platform_b = RestaurantPlatform(
            restaurant_id=restaurant.id,
            platform_id=platform_b.id,
            external_restaurant_id="B-SPICE-001",
            restaurant_url="https://example.com/platform-b/spice-garden",
        )

        db.add_all([restaurant_platform_a, restaurant_platform_b])
        db.flush()
        
        price_a = MenuItemPrice(
            restaurant_platform_id=restaurant_platform_a.id,
            menu_item_id=menu_item.id,
            price=Decimal("250.00"),
            delivery_fee=Decimal("30.00"),
            packaging_fee=Decimal("10.00"),
            platform_fee=Decimal("5.00"),
            tax=Decimal("20.00"),
        )

            # Platform B
        price_b = MenuItemPrice(
            restaurant_platform_id=restaurant_platform_b.id,
            menu_item_id=menu_item.id,
            price=Decimal("240.00"),
            delivery_fee=Decimal("0.00"),
            packaging_fee=Decimal("15.00"),
            platform_fee=Decimal("5.00"),
            tax=Decimal("20.00"),
        )
        db.add_all([price_a, price_b])
        db.commit()
        
        print("Database seeded successfully.")
        print(f"Restaurant ID: {restaurant.id}")
        print(f"Menu Item ID: {menu_item.id}")
        print(f"Platform A ID: {platform_a.id}")
        print(f"Platform B ID: {platform_b.id}")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()