"""Input validation helpers shared by the CLI and examples."""
from __future__ import annotations

import math


def require_finite_series(series: list[tuple[float, float]]) -> None:
    for t, h in series:
        if not (math.isfinite(t) and math.isfinite(h)):
            raise ValueError(f"non-finite value in series at t={t!r}")


def require_increasing_times(times: list[float]) -> None:
    for prev, cur in zip(times, times[1:]):
        if cur <= prev:
            raise ValueError("times must be strictly increasing")


def require_positive(value: float, name: str) -> float:
    if value <= 0:
        raise ValueError(f"{name} must be positive, got {value}")
    return value


def phase_difference_deg(a: float, b: float) -> float:
    """Smallest signed difference a - b in degrees, within [-180, 180)."""
    return (a - b + 180.0) % 360.0 - 180.0
