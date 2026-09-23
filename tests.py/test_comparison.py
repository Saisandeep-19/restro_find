from decimal import Decimal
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
    assert results[0]["effective_price"] == Decimal("250")

    assert results[1]["platform"] == "Platform A"
    assert results[1]["effective_price"] == Decimal("265")
    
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
    assert results[0]["effective_price"] == Decimal("270")
    assert results[1]["effective_price"] == Decimal("300")
    
    