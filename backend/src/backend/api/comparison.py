from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.services.comparison_service import compare_prices
from backend.services.database_comparison_service import get_platform_prices
from backend.services.offer_service import is_offer_valid
from backend.core.database import get_db
from backend.schemas.comparison import ComparisonResult
from backend.utils.price import to_decimal


router = APIRouter(
    prefix="/comparison",
    tags=["Comparison"],
)


@router.get("/{menu_item_id}/", response_model=list[ComparisonResult])
def compare_menu_item(
    menu_item_id: int,
    coupon_code: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    platform_prices = get_platform_prices(db, menu_item_id)

    if not platform_prices:
        return []

    if coupon_code is not None:
        entered_coupon = coupon_code.strip().upper()

        if not entered_coupon:
            raise HTTPException(
                status_code=400,
                detail="Coupon code cannot be empty.",
            )

        matching_offers = []

        for platform in platform_prices:
            subtotal = to_decimal(platform["price"])

            for offer in platform.get("offers", []):
                offer_coupon = (
                    offer.coupon_code.strip().upper()
                    if offer.coupon_code
                    else None
                )

                if offer_coupon == entered_coupon:
                    matching_offers.append((offer, subtotal))

        if not matching_offers:
            raise HTTPException(
                status_code=400,
                detail="Invalid coupon code.",
            )

        valid_offers = [
            (offer, subtotal)
            for offer, subtotal in matching_offers
            if is_offer_valid(offer)
        ]

        if not valid_offers:
            raise HTTPException(
                status_code=400,
                detail="Coupon is inactive or expired.",
            )

        eligible_offers = [
            (offer, subtotal)
            for offer, subtotal in valid_offers
            if subtotal >= to_decimal(offer.minimum_order or 0)
        ]

        if not eligible_offers:
            raise HTTPException(
                status_code=400,
                detail="Minimum order amount not met for this coupon.",
            )

    return compare_prices(
        platform_prices,
        coupon_code=coupon_code,
    )