from decimal import Decimal
from backend.utils.price import calculate_discount, calculate_effective_price


def compare_prices(platform_prices: list[dict]) -> list[dict]:
    results = []

    for platform in platform_prices:

        subtotal = Decimal(str(platform["price"]))
        best_discount = Decimal("0")
        best_offer = None

        for offer in platform.get("offers", []):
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

        final_price = calculate_effective_price(
            price=Decimal(str(platform["price"])),
            delivery_fee=Decimal(str(platform.get("delivery_fee", 0))),
            packaging_fee=Decimal(str(platform.get("packaging_fee", 0))),
            platform_fee=Decimal(str(platform.get("platform_fee", 0))),
            tax=Decimal(str(platform.get("tax", 0))),
            discount=best_discount,
        )

        results.append(
            {
                "platform": platform["platform"],
                "item_name": platform["item_name"],
                "price": platform["price"],
                "delivery_fee": platform["delivery_fee"],
                "packaging_fee": platform["packaging_fee"],
                "platform_fee": platform["platform_fee"],
                "tax": platform["tax"],
                "discount": best_discount,
                "offer": (
                    best_offer.title
                    if best_offer
                    else None
                ),
                "effective_price": final_price,
            }
        )

    return sorted(
        results,
        key=lambda result: result["effective_price"],
    )