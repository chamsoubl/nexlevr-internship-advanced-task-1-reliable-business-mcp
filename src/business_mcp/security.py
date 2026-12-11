
from collections import deque
from threading import Lock
from time import monotonic


class RateLimitExceeded(Exception):
    """Raised when the request limit has been exceeded."""


class SlidingWindowRateLimiter:
    """
    Limit the number of requests within a rolling time window.
    """

    def __init__(
        self,
        max_requests: int,
        window_seconds: float,
    ):
        if type(max_requests) is not int or max_requests < 1:
            raise ValueError("max_requests must be a positive integer.")

        if (
            isinstance(window_seconds, bool)
            or not isinstance(window_seconds, (int, float))
            or window_seconds <= 0
        ):
            raise ValueError("window_seconds must be positive.")

        self.max_requests = max_requests
        self.window_seconds = float(window_seconds)

        # Store request timestamps
        self._timestamps = deque()

        # Protect shared state when requests run concurrently
        self._lock = Lock()

    def check(self) -> None:
        """
        Check whether another request is allowed.
        """

        now = monotonic()

        with self._lock:

            # Remove requests outside the current time window
            window_start = now - self.window_seconds

            while (
                self._timestamps
                and self._timestamps[0] <= window_start
            ):
                self._timestamps.popleft()

            # Reject the request if the limit is reached
            if len(self._timestamps) >= self.max_requests:

                retry_after = (
                    self.window_seconds
                    - (now - self._timestamps[0])
                )

                raise RateLimitExceeded(
                    f"Rate limit exceeded. "
                    f"Try again in {retry_after:.1f} seconds."
                )

            # Record the accepted request
            self._timestamps.append(now)
