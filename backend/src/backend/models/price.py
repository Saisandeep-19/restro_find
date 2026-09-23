from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column
from backend.core.base import Base


class MenuItemPrice(Base):
    __tablename__ = "menu_item_prices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    restaurant_platform_id: Mapped[int] = mapped_column(
        ForeignKey("restaurant_platforms.id", ondelete="CASCADE"),
        nullable=False,
    )

    menu_item_id: Mapped[int] = mapped_column(
        ForeignKey("menu_items.id", ondelete="CASCADE"),
        nullable=False,
    )

    price: Mapped[float] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )

    delivery_fee: Mapped[float] = mapped_column(
        Numeric(10, 2),
        default=0,
    )

    packaging_fee: Mapped[float] = mapped_column(
        Numeric(10, 2),
        default=0,
    )

    platform_fee: Mapped[float] = mapped_column(
        Numeric(10, 2),
        default=0,
    )

    tax: Mapped[float] = mapped_column(
        Numeric(10, 2),
        default=0,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )