"""Least-squares harmonic analysis of an observed height series.

Each constituent is linearised as

    A cos(omega t - g) = a cos(omega t) + b sin(omega t),
    a = A cos g,  b = A sin g,

so the whole model is linear in (H0, a_1, b_1, a_2, b_2, ...) and can
be solved with the normal equations.  Amplitude and phase are then
recovered as A = hypot(a, b), g = atan2(b, a).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .constituents import DEFAULT_CONSTITUENT_NAMES, angular_frequency
from .linalg import least_squares
from .model import HarmonicTerm, TideModel


@dataclass(frozen=True)
class FitResult:
    model: TideModel
    rmse_m: float
    max_abs_error_m: float
    r_squared: float
    n_observations: int
    residuals_m: tuple[float, ...]


def design_row(t_hours: float, names: tuple[str, ...]) -> list[float]:
    row = [1.0]
    for name in names:
        omega = angular_frequency(name)
        row.append(math.cos(omega * t_hours))
        row.append(math.sin(omega * t_hours))
    return row


def fit_constituents(
    times_hours: list[float],
    heights_m: list[float],
    names: tuple[str, ...] = DEFAULT_CONSTITUENT_NAMES,
    label: str = "least-squares fit",
) -> FitResult:
    """Fit H0 and the named constituents to (time, height) observations."""
    if len(times_hours) != len(heights_m):
        raise ValueError("times and heights must have the same length")
    n_params = 1 + 2 * len(names)
    if len(times_hours) < n_params:
        raise ValueError(
            f"need at least {n_params} observations for {len(names)} "
            f"constituents, got {len(times_hours)}"
        )
    if len(set(n.upper() for n in names)) != len(names):
        raise ValueError("duplicate constituent names")

    design = [design_row(t, names) for t in times_hours]
    coeffs = least_squares(design, list(heights_m))

    terms: list[HarmonicTerm] = []
    for i, name in enumerate(names):
        a, b = coeffs[1 + 2 * i], coeffs[2 + 2 * i]
        amplitude = math.hypot(a, b)
        phase_deg = math.degrees(math.atan2(b, a)) % 360.0
        terms.append(HarmonicTerm(name.upper(), amplitude, phase_deg))

    model = TideModel(coeffs[0], tuple(terms), label)
    residuals = tuple(
        y - model.height_at(t) for t, y in zip(times_hours, heights_m)
    )
    rmse = math.sqrt(sum(r * r for r in residuals) / len(residuals))
    mean_y = sum(heights_m) / len(heights_m)
    ss_tot = sum((y - mean_y) ** 2 for y in heights_m)
    ss_res = sum(r * r for r in residuals)
    r_squared = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0
    return FitResult(
        model=model,
        rmse_m=rmse,
        max_abs_error_m=max(abs(r) for r in residuals),
        r_squared=r_squared,
        n_observations=len(times_hours),
        residuals_m=residuals,
    )


def compare_models(
    reference: TideModel, fitted: TideModel
) -> list[dict[str, float | str]]:
    """Per-constituent amplitude/phase recovery errors (fitted - reference)."""
    rows: list[dict[str, float | str]] = []
    for term in reference.terms:
        other = fitted.term(term.name)
        if other is None:
            continue
        phase_err = (other.phase_deg - term.phase_deg + 180.0) % 360.0 - 180.0
        rows.append(
            {
                "name": term.name,
                "amplitude_true_m": term.amplitude_m,
                "amplitude_fit_m": other.amplitude_m,
                "amplitude_error_m": other.amplitude_m - term.amplitude_m,
                "phase_true_deg": term.phase_deg,
                "phase_fit_deg": other.phase_deg,
                "phase_error_deg": phase_err,
            }
        )
    return rows
