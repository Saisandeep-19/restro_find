from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from backend.services.offer_service import is_offer_valid


def make_offer(**kwargs):
    values = {
        "is_active": True,
        "valid_from": None,
        "valid_until": None,
    }
    values.update(kwargs)
    return SimpleNamespace(**values)


def test_active_offer_is_valid():
    assert is_offer_valid(make_offer()) is True


def test_inactive_offer_is_invalid():
    assert is_offer_valid(make_offer(is_active=False)) is False


def test_future_offer_is_invalid():
    future = datetime.now(timezone.utc) + timedelta(days=1)

    assert is_offer_valid(
        make_offer(valid_from=future)
    ) is False


def test_expired_offer_is_invalid():
    past = datetime.now(timezone.utc) - timedelta(days=1)

    assert is_offer_valid(
        make_offer(valid_until=past)
    ) is False


def test_naive_datetime_is_supported():
    future = datetime.utcnow() + timedelta(days=1)

    assert is_offer_valid(
        make_offer(valid_from=future)
    ) is False


def test_timezone_aware_datetime_is_supported():
    future = datetime.now(timezone(timedelta(hours=5, minutes=30))) + timedelta(days=1)

    assert is_offer_valid(
        make_offer(valid_from=future)
    ) is False
    