from .base import RateLimiter


class LeakyBucket(RateLimiter):
    """Requests fill a queue that leaks (drains) at a fixed rate.

    Unlike Token Bucket, there's no reservoir of allowance to spend up
    front - the queue only has so much room, and it only empties at
    `leak_rate` regardless of how fast requests arrive. This smooths
    bursty input into steady output rather than permitting a burst outright.
    """

    def __init__(self, capacity: float, leak_rate: float):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        if leak_rate <= 0:
            raise ValueError("leak_rate must be positive")
        self.capacity = capacity
        self.leak_rate = leak_rate  # requests drained per second
        self.queue_size = 0.0
        # Same lazy-init reasoning as TokenBucket: must be set from the
        # first real timestamp seen, not construction time.
        self._last_checked = None

    def allow(self, timestamp: float) -> bool:
        if self._last_checked is None:
            self._last_checked = timestamp

        elapsed = max(0.0, timestamp - self._last_checked)
        self._last_checked = timestamp

        self.queue_size = max(0.0, self.queue_size - elapsed * self.leak_rate)

        if self.queue_size < self.capacity:
            self.queue_size += 1.0
            return True
        return False
