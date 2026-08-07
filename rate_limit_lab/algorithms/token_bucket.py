from .base import RateLimiter


class TokenBucket(RateLimiter):
    """Bucket holds tokens, refilled at a steady rate up to a max capacity.

    Each request costs one token. Allows short bursts up to `capacity`,
    then throttles down to the steady-state `refill_rate`.
    """

    def __init__(self, capacity: float, refill_rate: float):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if refill_rate <= 0:
            raise ValueError("refill_rate must be positive")
        self.capacity = capacity
        self.refill_rate = refill_rate  # tokens per second
        self.tokens = float(capacity)
        # Lazily set on first `allow()` call, using that call's timestamp -
        # NOT wall-clock time at construction. If this defaulted to
        # time.time() here, a simulation starting at timestamp=0 would look
        # like it arrived years after the bucket was created, the refill
        # math would compute a huge elapsed time, and the very first
        # request would incorrectly get topped up (or, in the leaky/window
        # cases, incorrectly rejected). See README for the full writeup.
        self._last_checked = None

    def allow(self, timestamp: float) -> bool:
        if self._last_checked is None:
            self._last_checked = timestamp

        elapsed = max(0.0, timestamp - self._last_checked)
        self._last_checked = timestamp

        self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)

        if self.tokens >= 1.0:
            self.tokens -= 1.0
            return True
        return False
