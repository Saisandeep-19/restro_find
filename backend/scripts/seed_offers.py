from decimal import Decimal

from backend.core.database import SessionLocal
from backend.models.offer import Offer


def seed_offers():
    db = SessionLocal()

    try:
        offer_a = Offer(
            platform_id=1,
            restaurant_id=1,
            title="₹50 Off on Chicken Biryani",
            coupon_code="SAVE50",
            discount_type="FIXED",
            discount_value=Decimal("50.00"),
            minimum_order=Decimal("200.00"),
            maximum_discount=None,
            is_active=True,
        )

        offer_b = Offer(
            platform_id=2,
            restaurant_id=1,
            title="10% Off on Orders",
            coupon_code="SAVE10",
            discount_type="PERCENTAGE",
            discount_value=Decimal("10.00"),
            minimum_order=Decimal("200.00"),
            maximum_discount=Decimal("100.00"),
            is_active=True,
        )

        db.add_all([offer_a, offer_b])
        db.commit()

        print("Offers seeded successfully.")

    except Exception as e:
        db.rollback()
        print("Offer seeding failed!")
        print(e)

    finally:
        db.close()


if __name__ == "__main__":
    seed_offers()