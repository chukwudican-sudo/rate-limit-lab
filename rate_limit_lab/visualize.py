"""Side-by-side visualization of algorithm runs over the same time axis."""

import matplotlib.pyplot as plt

from rate_limit_lab.simulate import AlgorithmRun

ALLOWED_COLOR = "#2ca02c"
REJECTED_COLOR = "#d62728"


def plot_comparison(runs: list[AlgorithmRun], output_path: str | None = None):
    fig, axes = plt.subplots(len(runs), 1, figsize=(11, 3 * len(runs)), sharex=True)
    if len(runs) == 1:
        axes = [axes]

    for ax, run in zip(axes, runs):
        allowed = [r.timestamp for r in run.results if r.allowed]
        rejected = [r.timestamp for r in run.results if not r.allowed]

        ax.scatter(allowed, [1] * len(allowed), color=ALLOWED_COLOR, marker="|", s=400, label="allowed")
        ax.scatter(rejected, [0] * len(rejected), color=REJECTED_COLOR, marker="|", s=400, label="rejected")

        ax.set_yticks([0, 1])
        ax.set_yticklabels(["rejected", "allowed"])
        ax.set_ylim(-0.5, 1.5)
        ax.set_title(f"{run.name} — {run.allowed_count} allowed / {run.rejected_count} rejected")
        ax.grid(axis="x", alpha=0.3)

    axes[-1].set_xlabel("time (seconds)")
    fig.suptitle("Rate Limiter Comparison: quiet period → burst → recovery", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.97))

    if output_path:
        fig.savefig(output_path, dpi=150)
    return fig
