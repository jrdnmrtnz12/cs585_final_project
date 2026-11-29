# Analysis workflow

## Environment

From the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-client.txt -e .
```

The offline accuracy analysis also requires the server dependencies:

```bash
python -m pip install -r requirements-server.txt -e .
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

Only the corrected trials under `results/raw/final-verified` are used for final analysis. Failed, development, pilot, and shaping-validation runs must remain excluded.

## Data QA

```bash
python analysis/qa_matrix.py \
  --results-dir results/raw/final-verified \
  --label final \
  --reps 3 \
  --out results/qa/final-verified
```

The final matrix must report:

- 36 scanned trials
- 36 valid final trials
- 0 missing slots
- 0 duplicate slots

## Offline profile quality

```bash
python analysis/accuracy_offline.py \
  --video 18516073-hd_1920_1080_30fps.mp4 \
  --every-n 30 \
  --limit 120 \
  --weights models/yolo11n.pt \
  --device 0 \
  --out results/accuracy_by_profile.csv
```

This measures agreement with full-resolution YOLO on the same sampled frames. It is not accuracy against human-labeled ground truth.

## Summary tables

```bash
python analysis/summarize.py \
  --results-dir results/raw/final-verified \
  --label final \
  --accuracy results/accuracy_by_profile.csv \
  --out results/processed/final-verified
```

This produces:

- `results/processed/final-verified/trials.csv`
- `results/processed/final-verified/cells.csv`

Confidence intervals use trials—not individual frames—as the unit of replication.

## Figures

```bash
python analysis/plot_results.py \
  --cells results/processed/final-verified/cells.csv \
  --out results/figures/final-verified
```

The figures compare:

- Median latency
- 95th-percentile latency
- Percentage of frames meeting the 300 ms target
- Effective FPS
- Application uplink payload rate
- Estimated detection quality

## Interpretation rules

- Use only `results/raw/final-verified` for final analysis.
- Never combine failed, mock, development, pilot, and final runs.
- Do not treat frames as independent experimental repetitions.
- Do not report confidence intervals until repeated trials exist.
- Preserve raw data unchanged.
- Treat offline accuracy as agreement with the full-resolution reference, not ground-truth accuracy.
- Interpret estimated quality alongside target success and effective FPS because quality is conditional on successful responses.
