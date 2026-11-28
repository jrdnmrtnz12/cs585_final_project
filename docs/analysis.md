# Analysis workflow

## Environment

From the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-client.txt -e .
```

## Final-data requirements

Final results require:

- Real YOLO detector
- Screen-capture source
- `label=final`
- Three strategies: Adaptive, Fixed High, and Fixed Low
- Four scenarios: Good, Moderate, Poor, and Dynamic
- Three repetitions per cell
- 36 valid trials total

## Data QA

```bash
python analysis/qa_matrix.py --label final --reps 3 --out results/qa/final
```

The final matrix must report:

- 36 valid final trials
- 0 missing slots
- 0 duplicate slots

## Summary tables

```bash
python analysis/summarize.py --results-dir results/raw --label final --out results/processed/final
```

This produces `trials.csv` and `cells.csv`. Confidence intervals use trials—not individual frames—as the unit of replication.

## Figures

```bash
python analysis/plot_results.py --cells results/processed/final/cells.csv --out results/figures/final
```

The figures compare median latency, p95 latency, percentage meeting the 300 ms target, effective FPS, and application uplink payload rate.

## Interpretation rules

- Never combine mock, development, pilot, and final runs.
- Do not treat frames as independent experimental repetitions.
- Do not report confidence intervals until repeated trials exist.
- Preserve raw data unchanged.
- Treat offline accuracy as agreement with the full-resolution reference, not ground-truth accuracy.