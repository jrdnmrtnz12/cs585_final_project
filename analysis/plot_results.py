"""Generate presentation-ready comparison figures from cells.csv."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

STRATEGIES = ["adaptive", "fixed_high", "fixed_low"]
SCENARIOS = ["good", "moderate", "poor", "dynamic"]
LABELS = {
    "adaptive": "Adaptive",
    "fixed_high": "Fixed High",
    "fixed_low": "Fixed Low",
}
COLORS = {
    "adaptive": "#377eb8",
    "fixed_high": "#e41a1c",
    "fixed_low": "#4daf4a",
}
METRICS = {
    "latency_p50_ms": ("Median latency", "Latency (ms)"),
    "latency_p95_ms": ("95th-percentile latency", "Latency (ms)"),
    "pct_meet_target": ("Frames meeting latency target", "Frames meeting target (%)"),
    "eff_fps": ("Effective processing rate", "Effective FPS"),
    "uplink_payload_mbps": ("Application uplink payload", "Payload rate (Mbit/s)"),
    "accuracy_est": ("Estimated detection quality", "Agreement with full-resolution reference (F1)"),
}


def plot_metric(cells: pd.DataFrame, metric: str, title: str, ylabel: str, out: Path) -> None:
    scenarios = [s for s in SCENARIOS if s in set(cells["scenario"])]
    x = np.arange(len(scenarios))
    width = 0.24

    fig, ax = plt.subplots(figsize=(8, 5))
    value_format = "%.3f" if metric == "accuracy_est" else "%.1f"

    for index, strategy in enumerate(STRATEGIES):
        rows = cells[cells["strategy"] == strategy].set_index("scenario")
        values = np.array([
            rows.at[s, f"{metric}_mean"] if s in rows.index else np.nan
            for s in scenarios
        ])
        ci_column = f"{metric}_ci95"
        errors = np.array([
            rows.at[s, ci_column]
            if s in rows.index and ci_column in rows.columns
            else np.nan
            for s in scenarios
        ])

        positions = x + (index - 1) * width
        bars = ax.bar(
            positions,
            values,
            width,
            label=LABELS[strategy],
            color=COLORS[strategy],
            yerr=np.nan_to_num(errors, nan=0.0),
            capsize=4,
        )
        ax.bar_label(bars, fmt=value_format, padding=3, fontsize=8)

    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.set_xticks(x, [s.title() for s in scenarios])
    if metric.startswith("latency_"):
        ax.axhline(
            300,
            color="#333333",
            linestyle="--",
            linewidth=1.2,
            label="300 ms target",
        )

    if metric == "accuracy_est":
        ax.set_ylim(0, 1.05)
    ax.legend()
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(out / f"{metric}.png", dpi=200)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cells", required=True, help="Path to processed cells.csv")
    parser.add_argument("--out", required=True, help="Output figure directory")
    args = parser.parse_args()

    cells = pd.read_csv(args.cells)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    for metric, (title, ylabel) in METRICS.items():
        required = f"{metric}_mean"
        if required in cells.columns:
            plot_metric(cells, metric, title, ylabel, out)

    print(f"Wrote figures to {out}")


if __name__ == "__main__":
    main()