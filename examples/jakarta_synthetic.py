"""End-to-end demo: synthetic Jakarta-like station -> 7-day prediction.

Writes prediction.csv, constituents.csv, tide_curve.svg and report.md
into examples/output/.  The station constants are invented (see
scenarios.py) — this is NOT BMKG data.

Run from the repository root:
    PYTHONPATH=src python3 examples/jakarta_synthetic.py
"""
from pathlib import Path

from tide_prediction_engine import classify_tide, find_model_extremes, jakarta_synthetic
from tide_prediction_engine.io_csv import write_constituents_csv, write_series_csv
from tide_prediction_engine.report import write_report
from tide_prediction_engine.stats import series_stats
from tide_prediction_engine.svg import write_svg

OUT = Path(__file__).parent / "output"


def main() -> None:
    model = jakarta_synthetic()
    series = model.predict(0.0, 7 * 24.0, step_hours=0.25)
    extremes = find_model_extremes(model, 0.0, 7 * 24.0)
    write_series_csv(OUT / "prediction.csv", series)
    write_constituents_csv(OUT / "constituents.csv", model)
    write_svg(OUT / "tide_curve.svg", series,
              title="Synthetic Jakarta-like station — 7-day prediction",
              extremes=extremes)
    write_report(OUT / "report.md", model, series, extremes)

    f_value, regime = classify_tide(model)
    stats = series_stats(series)
    print(model.label)
    print(f"H0 = {model.h0_m:.3f} m | form factor F = {f_value:.3f} -> {regime}")
    print(f"7-day window: {stats.min_m:.3f} .. {stats.max_m:.3f} m "
          f"(range {stats.range_m:.3f} m), {len(extremes)} extremes")
    for e in extremes[:6]:
        print(f"  {e.kind:<4} t={e.t_hours:6.2f} h  h={e.height_m:.3f} m")
    print(f"outputs written to {OUT}/")


if __name__ == "__main__":
    main()
