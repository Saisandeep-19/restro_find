from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from backend.core.base import Base

class RestaurantPlatform(Base):
    __tablename__ = "restaurant_platforms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    restaurant_id: Mapped[int] = mapped_column(
        ForeignKey("restaurants.id", ondelete="CASCADE"),
        nullable=False,
    )
    platform_id: Mapped[int] = mapped_column(
        ForeignKey("platforms.id", ondelete="CASCADE"),
        nullable=False,
    )
    external_restaurant_id: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )
    restaurant_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )
