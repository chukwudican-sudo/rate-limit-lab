"""Simulated traffic generator.

Produces a list of request timestamps (seconds, starting near 0) shaped
like realistic bursty traffic: a quiet period, a sudden burst, then a
steady recovery stream. This specific shape is what actually reveals
behavioral differences between the three algorithms - uniform traffic
would make them all look identical.
"""

import random
from dataclasses import dataclass


@dataclass(frozen=True)
class TrafficProfile:
    quiet_duration: float = 5.0
    quiet_rate: float = 0.5       # requests/sec during the quiet period
    burst_count: int = 40         # requests crammed into the burst
    burst_duration: float = 1.0   # seconds the burst is crammed into
    recovery_duration: float = 10.0
    recovery_rate: float = 3.0    # requests/sec during recovery
    seed: int = 42


def generate_traffic(profile: TrafficProfile = TrafficProfile()) -> list[float]:
    """Generate a sorted list of request arrival timestamps in seconds."""
    rng = random.Random(profile.seed)
    timestamps: list[float] = []

    # Quiet period: sparse Poisson-process arrivals.
    t = 0.0
    while True:
        t += rng.expovariate(profile.quiet_rate)
        if t >= profile.quiet_duration:
            break
        timestamps.append(t)

    # Burst: many requests crammed into a short window, arriving in any order.
    burst_start = profile.quiet_duration
    for _ in range(profile.burst_count):
        timestamps.append(burst_start + rng.uniform(0, profile.burst_duration))

    # Recovery: steady Poisson-process arrivals at a moderate rate.
    t = burst_start + profile.burst_duration
    recovery_end = t + profile.recovery_duration
    while True:
        t += rng.expovariate(profile.recovery_rate)
        if t >= recovery_end:
            break
        timestamps.append(t)

    timestamps.sort()
    return timestamps
