
from decimal import Decimal
from pydantic import BaseModel


class RestaurantSummary(BaseModel):
    id: int
    name: str
    description: str | None
    address: str
    latitude: float
    longitude: float
    rating: float | None
    review_count: int
    image_url: str | None = None


class RestaurantDetail(RestaurantSummary):
    pass


class MenuItemResponse(BaseModel):
    id: int
    name: str
    description: str | None
    category: str | None
    base_price: Decimal
    is_available: bool
    image_url: str | None = None
