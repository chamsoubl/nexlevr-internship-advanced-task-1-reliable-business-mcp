
import pytest

from business_mcp.security import (
    SlidingWindowRateLimiter,
    RateLimitExceeded,
)


def test_allows_requests_within_limit():
    """Requests below the limit should be accepted."""

    limiter = SlidingWindowRateLimiter(
        max_requests=2,
        window_seconds=60,
    )

    limiter.check()
    limiter.check()


def test_rejects_requests_over_limit():
    """Requests exceeding the limit should be rejected."""

    limiter = SlidingWindowRateLimiter(
        max_requests=2,
        window_seconds=60,
    )

    limiter.check()
    limiter.check()

    with pytest.raises(RateLimitExceeded):
        limiter.check()


def test_allows_request_after_window_expires(monkeypatch):
    """An expired request should no longer count."""

    current_time = [100.0]

    # Control the clock without waiting 60 seconds
    monkeypatch.setattr(
        "business_mcp.security.monotonic",
        lambda: current_time[0],
    )

    limiter = SlidingWindowRateLimiter(
        max_requests=1,
        window_seconds=10,
    )

    # First request is accepted
    limiter.check()

    # Second request is rejected
    with pytest.raises(RateLimitExceeded):
        limiter.check()

    # Move time forward beyond the window
    current_time[0] = 110.1

    # A new request should now be accepted
    limiter.check()


def test_rejects_invalid_request_limit():
    """The maximum request count must be positive."""

    with pytest.raises(ValueError):
        SlidingWindowRateLimiter(
            max_requests=0,
            window_seconds=60,
        )


def test_rejects_invalid_time_window():
    """The time window must be positive."""

    with pytest.raises(ValueError):
        SlidingWindowRateLimiter(
            max_requests=10,
            window_seconds=0,
        )
