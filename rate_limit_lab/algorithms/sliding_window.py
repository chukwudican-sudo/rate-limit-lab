from collections import deque

from .base import RateLimiter


class SlidingWindow(RateLimiter):
    """Rolling log of recent request timestamps.

    On each request, timestamps older than `window_size` seconds are
    discarded, then the request is allowed only if the remaining count is
    under `limit`. No smoothing or burst allowance beyond the raw count in
    the window - the most precise of the three, and the least forgiving of
    bursts.
    """

    def __init__(self, limit: int, window_size: float):
        if limit <= 0:
            raise ValueError("limit must be positive")
        if window_size <= 0:
            raise ValueError("window_size must be positive")
        self.limit = limit
        self.window_size = window_size
        self._timestamps: deque[float] = deque()

    def allow(self, timestamp: float) -> bool:
        cutoff = timestamp - self.window_size
        while self._timestamps and self._timestamps[0] <= cutoff:
            self._timestamps.popleft()

        if len(self._timestamps) < self.limit:
            self._timestamps.append(timestamp)
            return True
        return False
