from decimal import Decimal

def calculate_effective_price(price: Decimal, 
                              delivery_fee: Decimal = Decimal("0"),
                              packaging_fee: Decimal = Decimal("0"),
                              platform_fee: Decimal = Decimal("0"),
                              tax: Decimal = Decimal("0"),
                              discount: Decimal = Decimal("0")) -> Decimal:
    
    total = price + delivery_fee + packaging_fee + platform_fee + tax - discount
    return max(total, Decimal("0")) 

def calculate_discount(subtotal: Decimal, discount_type: str, discount_value: Decimal,
                               maximum_discount: Decimal | None = None,
                               minimum_order: Decimal = Decimal("0")) -> Decimal:
    
    if subtotal < minimum_order:
        return Decimal("0")
    if discount_type == "FIXED":
        discount = discount_value
    elif discount_type == "PERCENTAGE":
        discount = subtotal * discount_value / Decimal("100")
    else:
        raise Decimal("0")

    if maximum_discount is not None:
        discount = min(discount, maximum_discount)
    return min(discount, subtotal)