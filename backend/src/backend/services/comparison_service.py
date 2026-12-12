
from decimal import Decimal
from backend.utils.price import calculate_discount, calculate_effective_price


def compare_prices(platform_prices: list[dict]) -> list[dict]:
    results = []

    for platform in platform_prices:
        subtotal = Decimal(str(platform["price"]))

        # Support the discount field used by the existing tests
        best_discount = Decimal(str(platform.get("discount", 0)))
        best_offer = None

        # Also support database-driven offers
        for offer in platform.get("offers", []) or []:
            discount = calculate_discount(
                subtotal=subtotal,
                discount_type=offer.discount_type,
                discount_value=offer.discount_value,
                maximum_discount=offer.maximum_discount,
                minimum_order=offer.minimum_order,
            )

            if discount > best_discount:
                best_discount = discount
                best_offer = offer

        delivery_fee = Decimal(str(platform.get("delivery_fee", 0)))
        packaging_fee = Decimal(str(platform.get("packaging_fee", 0)))
        platform_fee = Decimal(str(platform.get("platform_fee", 0)))
        tax = Decimal(str(platform.get("tax", 0)))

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
            "effective_price": final_price,
            "restaurant_url": platform.get("restaurant_url"),
        })
    results.sort(key=lambda x: x["effective_price"])

    return results
