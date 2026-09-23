from decimal import Decimal
from backend.utils.price import calculate_effective_price, calculate_discount

def test_no_discount():
    result = calculate_discount(
        subtotal=Decimal("500"),
        discount_type="FIXED",
        discount_value=Decimal("0"),
    )

    assert result == Decimal("0")

def test_fixed_discount():
    result = calculate_discount(
        subtotal=Decimal("500"),
        discount_type="FIXED",
        discount_value=Decimal("100"),
    )

    assert result == Decimal("100")
    
def test_percentage_discount():
    result = calculate_discount(
        subtotal=Decimal("500"),
        discount_type="PERCENTAGE",
        discount_value=Decimal("20"),
    )

    assert result == Decimal("100")

def total_maximum_discount():
    result = calculate_discount(
        subtotal=Decimal("1000"),
        discount_type="PERCENTAGE",
        discount_value=Decimal("30"),
        maximum_discount=Decimal("200"),
    )

    assert result == Decimal("200")
    
def test_minimum_order():
    result = calculate_discount(
        subtotal=Decimal("400"),
        discount_type="FIXED",
        discount_value=Decimal("100"),
        minimum_order=Decimal("500"),
    )

    assert result == Decimal("0")
    
def test_discount_cannot_exceed_subtotal():
    result = calculate_discount(
        subtotal=Decimal("100"),
        discount_type="FIXED",
        discount_value=Decimal("200"),
    )

    assert result == Decimal("100")

def test_effective_price():
    result = calculate_effective_price(
        price=Decimal("250"),
        delivery_fee=Decimal("30"),
        packaging_fee=Decimal("10"),
        platform_fee=Decimal("5"),
        tax=Decimal("20"),
        discount=Decimal("50"),
    )

    assert result == Decimal("265")