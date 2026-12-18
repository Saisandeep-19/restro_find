from decimal import Decimal, ROUND_HALF_UP


TWO_PLACES = Decimal("0.01")


def to_decimal(value) -> Decimal:
    return Decimal(str(value if value is not None else 0))


def round_money(value: Decimal) -> Decimal:
    return to_decimal(value).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def calculate_effective_price(
    price: Decimal,
    delivery_fee: Decimal = Decimal("0"),
    packaging_fee: Decimal = Decimal("0"),
    platform_fee: Decimal = Decimal("0"),
    tax: Decimal = Decimal("0"),
    discount: Decimal = Decimal("0"),
) -> Decimal:
    total = (
        to_decimal(price)
        + to_decimal(delivery_fee)
        + to_decimal(packaging_fee)
        + to_decimal(platform_fee)
        + to_decimal(tax)
        - to_decimal(discount)
    )

    return round_money(max(total, Decimal("0")))


def calculate_discount(
    subtotal: Decimal,
    discount_type: str,
    discount_value: Decimal,
    maximum_discount: Decimal | None = None,
    minimum_order: Decimal = Decimal("0"),
) -> Decimal:
    subtotal = to_decimal(subtotal)
    discount_value = to_decimal(discount_value)
    minimum_order = to_decimal(minimum_order)

    if subtotal < minimum_order or subtotal <= 0:
        return Decimal("0.00")

    discount_type = discount_type.strip().upper()

    if discount_type == "FIXED":
        discount = discount_value
    elif discount_type == "PERCENTAGE":
        discount = subtotal * discount_value / Decimal("100")
    else:
        raise ValueError(f"Unsupported discount type: {discount_type}")

    if maximum_discount is not None:
        discount = min(discount, to_decimal(maximum_discount))

    discount = min(max(discount, Decimal("0")), subtotal)

    return round_money(discount)