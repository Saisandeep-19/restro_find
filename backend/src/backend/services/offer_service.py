
from datetime import datetime
from decimal import Decimal

from backend.models.offer import Offer
from backend.utils.price import calculate_discount


def is_offer_valid(offer: Offer) -> bool:
    now = datetime.now()

    if not offer.is_active:
        return False

    if offer.valid_from and now < offer.valid_from:
        return False

    if offer.valid_until and now > offer.valid_until:
        return False

    return True


def calculate_offer_price(
    offer: Offer,
    subtotal: Decimal,
) -> Decimal:

    if not is_offer_valid(offer):
        return Decimal("0")

    return calculate_discount(
        subtotal=subtotal,
        discount_type=offer.discount_type,
        discount_value=Decimal(str(offer.discount_value)),
        maximum_discount=(
            Decimal(str(offer.maximum_discount))
            if offer.maximum_discount is not None
            else None
        ),
        minimum_order=Decimal(str(offer.minimum_order or 0)),
    )
