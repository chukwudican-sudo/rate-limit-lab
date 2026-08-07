from abc import ABC, abstractmethod


class RateLimiter(ABC):
    """Common interface for all rate-limiting algorithms.

    Every algorithm is driven by an explicit timestamp rather than reading
    the system clock internally. This is what lets the exact same
    implementation be used against simulated traffic (timestamps starting
    near 0) and live traffic (timestamps from time.time()).
    """

    @abstractmethod
    def allow(self, timestamp: float) -> bool:
        """Return True if a request arriving at `timestamp` is allowed."""
        raise NotImplementedError
