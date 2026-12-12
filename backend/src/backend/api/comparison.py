
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.services.comparison_service import compare_prices
from backend.services.database_comparison_service import get_platform_prices
from backend.services.offer_service import is_offer_valid
from backend.core.database import get_db
from backend.schemas.comparison import ComparisonResult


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

    # Validate the entered coupon against available offers.
    if coupon_code:

        entered_coupon = coupon_code.strip().upper()

        if not entered_coupon:
            raise HTTPException(
                status_code=400,
                detail="Coupon code cannot be empty.",
            )

        coupon_exists = False

        for platform in platform_prices:

            for offer in platform.get("offers", []):

                if (
                    offer.coupon_code
                    and offer.coupon_code.strip().upper() == entered_coupon
                    and is_offer_valid(offer)
                ):
                    coupon_exists = True
                    break

            if coupon_exists:
                break

        if not coupon_exists:
            raise HTTPException(
                status_code=400,
                detail="Invalid, inactive or expired coupon code.",
            )

    results = compare_prices(
        platform_prices,
        coupon_code=coupon_code,
    )

    return results
