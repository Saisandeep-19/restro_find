from decimal import Decimal

from backend.utils.price import (
    calculate_effective_price,
    round_money,
    to_decimal,
)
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
        if coupon_code and coupon_code.strip()
        else None
    )

    for platform in platform_prices:
        subtotal = to_decimal(platform["price"])

        best_discount = round_money(
            to_decimal(platform.get("discount", 0))
        )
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

            if offer_coupon and offer_coupon != entered_coupon:
                continue

            discount = calculate_offer_price(
                offer=offer,
                subtotal=subtotal,
            )

            if discount > best_discount:
                best_discount = discount
                best_offer = offer

        delivery_fee = to_decimal(platform.get("delivery_fee"))
        packaging_fee = to_decimal(platform.get("packaging_fee"))
        platform_fee = to_decimal(platform.get("platform_fee"))
        tax = to_decimal(platform.get("tax"))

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
            "price": round_money(subtotal),
            "delivery_fee": round_money(delivery_fee),
            "packaging_fee": round_money(packaging_fee),
            "platform_fee": round_money(platform_fee),
            "tax": round_money(tax),
            "discount": round_money(best_discount),
            "offer": best_offer.title if best_offer else None,
            "coupon_code": (
                best_offer.coupon_code if best_offer else None
            ),
            "effective_price": final_price,
            "restaurant_url": platform.get("restaurant_url"),
        })

    results.sort(key=lambda result: result["effective_price"])

    return results