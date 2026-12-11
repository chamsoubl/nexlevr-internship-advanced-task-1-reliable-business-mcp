
import pytest

import business_mcp.server as server_module

from business_mcp.security import (
    SlidingWindowRateLimiter,
    RateLimitExceeded,
)


BLUE_HAWAII_ID = "0d58b80a-0af5-4837-b844-a13560c5972d"


@pytest.fixture(autouse=True)
def reset_rate_limiter(monkeypatch):
    """Give every test a fresh rate limiter."""

    monkeypatch.setattr(
        server_module,
        "RATE_LIMITER",
        SlidingWindowRateLimiter(
            max_requests=100,
            window_seconds=60,
        ),
    )


def test_get_business_info():
    result = server_module.get_business_info()

    assert result["name"] == "HYFUX MIXBAR"
    assert result["currency"] == "DZD"


def test_get_product():
    result = server_module.get_product_info(BLUE_HAWAII_ID)

    assert result["name"] == "Blue Hawaii"
    assert result["price"] == 250


def test_get_product_rejects_invalid_uuid():
    with pytest.raises(ValueError, match="valid product UUID"):
        server_module.get_product_info("invalid-uuid")


def test_list_products():
    results = server_module.list_products_tool(
        category="Coffee",
        orderable_only=True,
        limit=5,
    )

    assert len(results) == 5

    for product in results:
        assert product["category"] == "Coffee"
        assert product["is_orderable"] == 1


def test_search_products():
    results = server_module.search_products_tool(
        search_term="mocha",
        limit=5,
    )

    names = [product["name"] for product in results]

    assert "Mocha Frappe" in names
    assert "Mocha Macchiato" in names


def test_list_categories():
    results = server_module.list_categories_tool()

    assert len(results) == 6
    assert "Coffee" in results
    assert "Mocktails" in results


def test_rate_limit_is_shared_between_tools(monkeypatch):
    """All five tools must share the same rate limiter."""

    monkeypatch.setattr(
        server_module,
        "RATE_LIMITER",
        SlidingWindowRateLimiter(
            max_requests=1,
            window_seconds=60,
        ),
    )

    # First tool consumes the allowed request
    server_module.get_business_info()

    # Second tool must be rejected
    with pytest.raises(RateLimitExceeded):
        server_module.list_categories_tool()
