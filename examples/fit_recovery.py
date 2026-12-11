"""Validation demo: can least squares recover embedded constituents?

Synthesizes 60 days of hourly heights from the synthetic Jakarta-like
station (no noise, then with seeded 1 cm Gaussian noise), fits all
eight constituents from scratch, and prints recovery errors.

Run from the repository root:
    PYTHONPATH=src python3 examples/fit_recovery.py
"""
import random

from tide_prediction_engine import fit_constituents, jakarta_synthetic
from tide_prediction_engine.fitting import compare_models


def run(label: str, series: list[tuple[float, float]]) -> None:
    truth = jakarta_synthetic()
    result = fit_constituents([t for t, _ in series], [h for _, h in series])
    print(f"\n{label}: n={result.n_observations} RMSE={result.rmse_m:.3e} m "
          f"max|err|={result.max_abs_error_m:.3e} m R^2={result.r_squared:.6f}")
    print(f"{'name':<5} {'A true':>8} {'A fit':>8} {'dA (m)':>11} "
          f"{'g true':>8} {'g fit':>8} {'dg (deg)':>11}")
    for row in compare_models(truth, result.model):
        print(f"{row['name']:<5} {row['amplitude_true_m']:>8.4f} "
              f"{row['amplitude_fit_m']:>8.4f} {row['amplitude_error_m']:>+11.2e} "
              f"{row['phase_true_deg']:>8.2f} {row['phase_fit_deg']:>8.2f} "
              f"{row['phase_error_deg']:>+11.2e}")


def main() -> None:
    truth = jakarta_synthetic()
    clean = truth.predict(0.0, 60 * 24.0, step_hours=1.0)
    run("Noiseless 60-day hourly record", clean)
    rng = random.Random(42)
    noisy = [(t, h + rng.gauss(0.0, 0.01)) for t, h in clean]
    run("Same record + seeded Gaussian noise sigma=0.01 m", noisy)


if __name__ == "__main__":
    main()
