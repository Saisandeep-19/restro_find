from decimal import Decimal
from types import SimpleNamespace

from backend.services.comparison_service import compare_prices


def test_compare_prices():
    platform_prices = [
        {
            "platform": "Platform A",
            "price": 250,
            "delivery_fee": 30,
            "packaging_fee": 10,
            "platform_fee": 5,
            "tax": 20,
            "discount": 50,
        },
        {
            "platform": "Platform B",
            "price": 240,
            "delivery_fee": 0,
            "packaging_fee": 15,
            "platform_fee": 5,
            "tax": 20,
            "discount": 30,
        },
    ]

    results = compare_prices(platform_prices)

    assert len(results) == 2
    assert results[0]["platform"] == "Platform B"
    assert results[0]["effective_price"] == Decimal("250.00")
    assert results[1]["platform"] == "Platform A"
    assert results[1]["effective_price"] == Decimal("265.00")


def test_compare_prices_with_missing_fees():
    platform_prices = [
        {
            "platform": "Platform A",
            "price": 300,
        },
        {
            "platform": "Platform B",
            "price": 250,
            "delivery_fee": 20,
        },
    ]

    results = compare_prices(platform_prices)

    assert results[0]["platform"] == "Platform B"
    assert results[0]["effective_price"] == Decimal("270.00")
    assert results[1]["effective_price"] == Decimal("300.00")


def test_best_offer_is_selected():
    offers = [
        SimpleNamespace(
            is_active=True,
            valid_from=None,
            valid_until=None,
            coupon_code=None,
            title="10 Percent Off",
            discount_type="PERCENTAGE",
            discount_value=Decimal("10"),
            maximum_discount=None,
            minimum_order=Decimal("0"),
        ),
        SimpleNamespace(
            is_active=True,
            valid_from=None,
            valid_until=None,
            coupon_code=None,
            title="Flat 80 Off",
            discount_type="FIXED",
            discount_value=Decimal("80"),
            maximum_discount=None,
            minimum_order=Decimal("0"),
        ),
    ]

    results = compare_prices([
        {
            "platform": "Platform A",
            "price": 500,
            "offers": offers,
        }
    ])

    assert results[0]["discount"] == Decimal("80.00")
    assert results[0]["offer"] == "Flat 80 Off"
    assert results[0]["effective_price"] == Decimal("420.00")


def test_coupon_offer_requires_matching_code():
    offer = SimpleNamespace(
        is_active=True,
        valid_from=None,
        valid_until=None,
        coupon_code="SAVE50",
        title="Coupon Discount",
        discount_type="FIXED",
        discount_value=Decimal("50"),
        maximum_discount=None,
        minimum_order=Decimal("0"),
    )

    platform = {
        "platform": "Platform A",
        "price": 300,
        "offers": [offer],
    }

    without_coupon = compare_prices([platform])
    with_coupon = compare_prices([platform], coupon_code="SAVE50")

    assert without_coupon[0]["discount"] == Decimal("0.00")
    assert with_coupon[0]["discount"] == Decimal("50.00")


def test_offer_below_minimum_order_is_not_applied():
    offer = SimpleNamespace(
        is_active=True,
        valid_from=None,
        valid_until=None,
        coupon_code=None,
        title="Minimum Order Offer",
        discount_type="FIXED",
        discount_value=Decimal("50"),
        maximum_discount=None,
        minimum_order=Decimal("500"),
    )

    results = compare_prices([
        {
            "platform": "Platform A",
            "price": 300,
            "offers": [offer],
        }
    ])

    assert results[0]["discount"] == Decimal("0.00")
    assert results[0]["effective_price"] == Decimal("300.00")


def test_coupon_code_is_case_insensitive():
    offer = SimpleNamespace(
        is_active=True,
        valid_from=None,
        valid_until=None,
        coupon_code="SAVE50",
        title="Coupon Discount",
        discount_type="FIXED",
        discount_value=Decimal("50"),
        maximum_discount=None,
        minimum_order=Decimal("0"),
    )

    results = compare_prices(
        [{
            "platform": "Platform A",
            "price": 300,
            "offers": [offer],
        }],
        coupon_code="save50",
    )

    assert results[0]["discount"] == Decimal("50.00")