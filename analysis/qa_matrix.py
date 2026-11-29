"""Audit experiment trials and report matrix completeness."""

from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path

import pandas as pd

STRATEGIES = ["adaptive", "fixed_high", "fixed_low"]
SCENARIOS = ["good", "moderate", "poor", "dynamic"]


def nested(data: dict, *keys, default=None):
    value = data
    for key in keys:
        if not isinstance(value, dict):
            return default
        value = value.get(key)
    return default if value is None else value


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--results-dir", default="results/raw")
    parser.add_argument("--label", choices=["dev", "pilot", "final"], default="final")
    parser.add_argument("--reps", type=int, default=3)
    parser.add_argument("--out", default="results/qa")
    args = parser.parse_args()

    rows = []
    for path in sorted(Path(args.results_dir).rglob("metadata.json")):
        metadata = json.loads(path.read_text())
        source = metadata.get("source", {})
        source_kind = source.get("kind") if isinstance(source, dict) else source
        complete = bool(nested(metadata, "completeness", "ok", default=False))
        mock = bool(nested(metadata, "server", "health", "mock", default=True))

        reasons = []
        if metadata.get("label") != args.label:
            reasons.append("wrong_label")
        if not complete:
            reasons.append("incomplete")
        if mock:
            reasons.append("mock_detector")
        if source_kind != "screen":
            reasons.append("wrong_source")

        rows.append({
            "trial_id": metadata.get("trial_id", path.parent.name),
            "label": metadata.get("label"),
            "strategy": metadata.get("strategy"),
            "scenario": metadata.get("scenario"),
            "rep": metadata.get("rep"),
            "complete": complete,
            "mock": mock,
            "source": source_kind,
            "valid": not reasons,
            "issues": ",".join(reasons),
            "path": str(path.parent),
        })

    inventory = pd.DataFrame(rows)
    expected = []

    for strategy, scenario, rep in itertools.product(
        STRATEGIES, SCENARIOS, range(1, args.reps + 1)
    ):
        matches = inventory[
            inventory["valid"]
            & (inventory["strategy"] == strategy)
            & (inventory["scenario"] == scenario)
            & (inventory["rep"] == rep)
        ]
        count = len(matches)
        expected.append({
            "strategy": strategy,
            "scenario": scenario,
            "rep": rep,
            "valid_trials": count,
            "status": "ok" if count == 1 else "missing" if count == 0 else "duplicate",
        })

    matrix = pd.DataFrame(expected)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    inventory.to_csv(out / f"{args.label}_inventory.csv", index=False)
    matrix.to_csv(out / f"{args.label}_matrix.csv", index=False)

    print(f"Scanned trials: {len(inventory)}")
    print(f"Valid {args.label} trials: {int(inventory['valid'].sum())}")
    print("\nMatrix status:")
    print(matrix.groupby(["strategy", "scenario", "status"]).size().to_string())
    print(f"\nMissing trial slots: {(matrix['status'] == 'missing').sum()}")
    print(f"Duplicate trial slots: {(matrix['status'] == 'duplicate').sum()}")
    print(f"Wrote QA reports to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
