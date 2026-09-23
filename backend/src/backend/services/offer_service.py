from decimal import Decimal
from backend.models.offer import Offer
from backend.utils.price import calculate_discount 

def calculate_offer_price(offer: Offer, subtotal: Decimal) -> Decimal:
    
    return calculate_discount(
        subtotal = subtotal,
        discount_type = offer.discount_type,
        discount_value = offer.discount_value,
        maximum_discount = offer.maximum_discount,
        minimum_order = offer.minimum_order
    )