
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
    
class NearbyRestaurantResponse(RestaurantSummary):
    distance_km: float


class DiscoveredRestaurantResponse(BaseModel):
    osm_id: str
    name: str
    address: str | None = None
    latitude: float
    longitude: float
    category: str | None = None
    distance_km: float
    source: str

