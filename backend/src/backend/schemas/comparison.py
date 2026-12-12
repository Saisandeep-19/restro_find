
from decimal import Decimal

from pydantic import BaseModel


class ComparisonResult(BaseModel):
    platform: str
    item_name: str

    price: Decimal
    delivery_fee: Decimal
    packaging_fee: Decimal
    platform_fee: Decimal
    tax: Decimal

    discount: Decimal
    offer: str | None = None
    coupon_code: str | None = None

    effective_price: Decimal

    restaurant_url: str | None = None
