# Usage

Pure Python 3.10+ standard library — nothing to install. From the
repository root, put `src/` on `PYTHONPATH` (or `pip install .`).

## CLI

```bash
export PYTHONPATH=src

# 1. Synthesize a 60-day hourly observation record (synthetic station)
python3 -m tide_prediction_engine synth --days 60 --out observations.csv

#    ... optionally with reproducible measurement noise
python3 -m tide_prediction_engine synth --days 60 --noise-m 0.01 --seed 42 \
    --out observations_noisy.csv

# 2. Fit harmonic constituents to a record (or to a fresh synthetic one)
python3 -m tide_prediction_engine fit --input observations.csv
python3 -m tide_prediction_engine fit --days 60

# 3. Predict heights (CSV to stdout, or --out file.csv)
python3 -m tide_prediction_engine predict --days 3 --step-hours 1

# 4. List high/low waters
python3 -m tide_prediction_engine extremes --days 3

# 5. Full report bundle: prediction.csv, constituents.csv,
#    tide_curve.svg, report.md
python3 -m tide_prediction_engine report --days 7 --out-dir report-out
```

Scenarios: `--scenario jakarta|semidiurnal|diurnal` (all synthetic).
Fit a subset with `--constituents M2,S2,K1,O1`.

Input CSV format for `fit`: header `t_hours,height_m`, one row per
observation, times in hours from any fixed epoch.

## Library

```python
from tide_prediction_engine import (
    jakarta_synthetic, fit_constituents, find_model_extremes, classify_tide,
)

model = jakarta_synthetic()               # synthetic, NOT BMKG data
series = model.predict(0, 7 * 24, step_hours=0.25)
extremes = find_model_extremes(model, 0, 7 * 24)
f_value, regime = classify_tide(model)    # 2.24, "mixed, mainly diurnal"

# Harmonic analysis of an observed record:
result = fit_constituents(times_hours, heights_m)
print(result.model.h0_m, result.rmse_m, result.r_squared)
```

## Tests and examples

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 examples/jakarta_synthetic.py
PYTHONPATH=src python3 examples/fit_recovery.py
```
