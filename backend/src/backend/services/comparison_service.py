
from decimal import Decimal

from backend.utils.price import calculate_effective_price
from backend.services.offer_service import (
    calculate_offer_price,
    is_offer_valid,
)


def compare_prices(
    platform_prices: list[dict],
    coupon_code: str | None = None,
) -> list[dict]:

    results = []

    entered_coupon = (
        coupon_code.strip().upper()
        if coupon_code
        else None
    )

    for platform in platform_prices:

        subtotal = Decimal(str(platform["price"]))

        best_discount = Decimal(str(platform.get("discount", 0)))
        best_offer = None

        offers = platform.get("offers", []) or []

        for offer in offers:

            if not is_offer_valid(offer):
                continue

            offer_coupon = (
                offer.coupon_code.strip().upper()
                if offer.coupon_code
                else None
            )

            # Coupon offers require the matching coupon code.
            if offer_coupon and offer_coupon != entered_coupon:
                continue

            discount = calculate_offer_price(
                offer=offer,
                subtotal=subtotal,
            )

            if discount > best_discount:
                best_discount = discount
                best_offer = offer

        delivery_fee = Decimal(
            str(platform.get("delivery_fee") or 0)
        )

        packaging_fee = Decimal(
            str(platform.get("packaging_fee") or 0)
        )

        platform_fee = Decimal(
            str(platform.get("platform_fee") or 0)
        )

        tax = Decimal(
            str(platform.get("tax") or 0)
        )

        final_price = calculate_effective_price(
            price=subtotal,
            delivery_fee=delivery_fee,
            packaging_fee=packaging_fee,
            platform_fee=platform_fee,
            tax=tax,
            discount=best_discount,
        )

        results.append({
            "platform": platform["platform"],
            "item_name": platform.get("item_name", ""),
            "price": subtotal,
            "delivery_fee": delivery_fee,
            "packaging_fee": packaging_fee,
            "platform_fee": platform_fee,
            "tax": tax,
            "discount": best_discount,
            "offer": best_offer.title if best_offer else None,
            "coupon_code": (
                best_offer.coupon_code if best_offer else None
            ),
            "effective_price": final_price,
            "restaurant_url": platform.get("restaurant_url"),
        })

    results.sort(key=lambda x: x["effective_price"])

    return results
