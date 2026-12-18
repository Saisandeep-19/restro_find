from datetime import datetime, timezone
from decimal import Decimal

from backend.models.offer import Offer
from backend.utils.price import calculate_discount, to_decimal


def normalize_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def is_offer_valid(
    offer: Offer,
    now: datetime | None = None,
) -> bool:
    if not offer.is_active:
        return False

    current_time = normalize_datetime(now or datetime.now(timezone.utc))

    if offer.valid_from:
        valid_from = normalize_datetime(offer.valid_from)
        if current_time < valid_from:
            return False

    if offer.valid_until:
        valid_until = normalize_datetime(offer.valid_until)
        if current_time > valid_until:
            return False

    return True


def calculate_offer_price(
    offer: Offer,
    subtotal: Decimal,
) -> Decimal:
    if not is_offer_valid(offer):
        return Decimal("0.00")

    return calculate_discount(
        subtotal=subtotal,
        discount_type=offer.discount_type,
        discount_value=to_decimal(offer.discount_value),
        maximum_discount=(
            to_decimal(offer.maximum_discount)
            if offer.maximum_discount is not None
            else None
        ),
        minimum_order=to_decimal(offer.minimum_order),
    )