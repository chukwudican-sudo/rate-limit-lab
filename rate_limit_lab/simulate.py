"""Comparison harness: run identical traffic through each algorithm."""

from dataclasses import dataclass

from rate_limit_lab.algorithms.base import RateLimiter


@dataclass(frozen=True)
class RequestResult:
    timestamp: float
    allowed: bool


@dataclass(frozen=True)
class AlgorithmRun:
    name: str
    results: list[RequestResult]

    @property
    def allowed_count(self) -> int:
        return sum(1 for r in self.results if r.allowed)

    @property
    def rejected_count(self) -> int:
        return sum(1 for r in self.results if not r.allowed)


def run_simulation(limiter: RateLimiter, timestamps: list[float]) -> list[RequestResult]:
    """Feed timestamps through one limiter instance, in order."""
    return [RequestResult(ts, limiter.allow(ts)) for ts in timestamps]


def compare_algorithms(
    algorithms: dict[str, RateLimiter], timestamps: list[float]
) -> list[AlgorithmRun]:
    """Run the same timestamp sequence through each algorithm.

    Each algorithm gets a fresh pass over the identical `timestamps` list,
    so results are directly comparable request-for-request.
    """
    return [
        AlgorithmRun(name=name, results=run_simulation(limiter, timestamps))
        for name, limiter in algorithms.items()
    ]
