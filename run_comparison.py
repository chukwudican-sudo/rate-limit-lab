"""Entry point: generate traffic, run it through all three algorithms
configured to equivalent limits, print a summary, and save a comparison
chart to output/comparison.png.

Usage:
    python run_comparison.py
"""

from rate_limit_lab.algorithms import LeakyBucket, SlidingWindow, TokenBucket
from rate_limit_lab.simulate import compare_algorithms
from rate_limit_lab.traffic import TrafficProfile, generate_traffic
from rate_limit_lab.visualize import plot_comparison

# Equivalent limits across algorithms: each permits a burst of up to 10
# requests, then throttles down to a steady 5 requests/sec.
BURST_CAPACITY = 10
STEADY_RATE = 5.0  # requests per second

OUTPUT_PATH = "output/comparison.png"


def build_algorithms() -> dict:
    return {
        "Token Bucket": TokenBucket(capacity=BURST_CAPACITY, refill_rate=STEADY_RATE),
        "Leaky Bucket": LeakyBucket(capacity=BURST_CAPACITY, leak_rate=STEADY_RATE),
        "Sliding Window": SlidingWindow(
            limit=BURST_CAPACITY, window_size=BURST_CAPACITY / STEADY_RATE
        ),
    }


def main():
    timestamps = generate_traffic(TrafficProfile())
    print(f"Simulated {len(timestamps)} requests over {timestamps[-1]:.1f}s "
          f"(quiet period -> burst -> recovery)\n")

    runs = compare_algorithms(build_algorithms(), timestamps)

    print(f"{'Algorithm':<16} {'Allowed':>8} {'Rejected':>9}")
    print("-" * 35)
    for run in runs:
        print(f"{run.name:<16} {run.allowed_count:>8} {run.rejected_count:>9}")

    plot_comparison(runs, output_path=OUTPUT_PATH)
    print(f"\nChart saved to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
