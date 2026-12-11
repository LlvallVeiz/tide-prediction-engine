"""Summary statistics and tidal-regime classification.

The form factor (form number) F = (K1 + O1) / (M2 + S2) compares the
main diurnal amplitudes with the main semidiurnal ones.  Courtier's
classification bands, as used by NOAA-derived references:

    F <= 0.25        semidiurnal
    0.25 < F <= 1.5  mixed, mainly semidiurnal
    1.5  < F <= 3.0  mixed, mainly diurnal
    F > 3.0          diurnal
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .model import TideModel


@dataclass(frozen=True)
class SeriesStats:
    count: int
    mean_m: float
    min_m: float
    max_m: float
    range_m: float
    std_m: float


def series_stats(series: list[tuple[float, float]]) -> SeriesStats:
    if not series:
        raise ValueError("series is empty")
    heights = [h for _, h in series]
    mean = sum(heights) / len(heights)
    variance = sum((h - mean) ** 2 for h in heights) / len(heights)
    return SeriesStats(
        count=len(heights),
        mean_m=mean,
        min_m=min(heights),
        max_m=max(heights),
        range_m=max(heights) - min(heights),
        std_m=math.sqrt(variance),
    )


def form_factor(model: TideModel) -> float:
    """F = (K1 + O1) / (M2 + S2) from constituent amplitudes."""
    diurnal = model.amplitude("K1") + model.amplitude("O1")
    semidiurnal = model.amplitude("M2") + model.amplitude("S2")
    if semidiurnal == 0.0:
        return math.inf if diurnal > 0 else 0.0
    return diurnal / semidiurnal


def classify_form_factor(f_value: float) -> str:
    if f_value <= 0.25:
        return "semidiurnal"
    if f_value <= 1.5:
        return "mixed, mainly semidiurnal"
    if f_value <= 3.0:
        return "mixed, mainly diurnal"
    return "diurnal"


def classify_tide(model: TideModel) -> tuple[float, str]:
    f_value = form_factor(model)
    return f_value, classify_form_factor(f_value)


def amplitude_sum(model: TideModel) -> float:
    """Upper bound on |h - H0| if every constituent peaked together."""
    return sum(term.amplitude_m for term in model.terms)
