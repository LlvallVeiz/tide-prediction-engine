"""High/low water detection with parabolic refinement.

Local extrema are first located on a sampled series; the true turning
point is then refined by fitting a parabola through the extremum and
its two neighbours (valid for uniformly spaced samples), which gives
sub-sample timing and height.
"""
from __future__ import annotations

from dataclasses import dataclass

from .model import TideModel


@dataclass(frozen=True)
class Extreme:
    kind: str  # "high" or "low"
    t_hours: float
    height_m: float


def _parabolic_vertex(
    t0: float, y0: float, t1: float, y1: float, t2: float, y2: float
) -> tuple[float, float]:
    """Vertex of the parabola through three points (uniform spacing assumed)."""
    dt = t1 - t0
    denom = y0 - 2.0 * y1 + y2
    if denom == 0.0 or dt == 0.0:
        return t1, y1
    offset = 0.5 * (y0 - y2) / denom  # in units of dt, within [-1, 1]
    offset = max(-1.0, min(1.0, offset))
    t_vertex = t1 + offset * dt
    y_vertex = y1 - 0.25 * (y0 - y2) * offset
    return t_vertex, y_vertex


def find_extremes(series: list[tuple[float, float]]) -> list[Extreme]:
    """Detect high/low waters in a uniformly sampled (t, h) series."""
    if len(series) < 3:
        return []
    extremes: list[Extreme] = []
    for i in range(1, len(series) - 1):
        t_prev, y_prev = series[i - 1]
        t, y = series[i]
        t_next, y_next = series[i + 1]
        if y > y_prev and y >= y_next:
            kind = "high"
        elif y < y_prev and y <= y_next:
            kind = "low"
        else:
            continue
        t_ref, y_ref = _parabolic_vertex(t_prev, y_prev, t, y, t_next, y_next)
        extremes.append(Extreme(kind, t_ref, y_ref))
    return extremes


def find_model_extremes(
    model: TideModel,
    start_hours: float,
    end_hours: float,
    step_hours: float = 0.05,
) -> list[Extreme]:
    """Sample the model finely, then detect and refine its extremes."""
    series = model.predict(start_hours, end_hours, step_hours)
    return find_extremes(series)


def mean_high_low(extremes: list[Extreme]) -> tuple[float | None, float | None]:
    highs = [e.height_m for e in extremes if e.kind == "high"]
    lows = [e.height_m for e in extremes if e.kind == "low"]
    mean_high = sum(highs) / len(highs) if highs else None
    mean_low = sum(lows) / len(lows) if lows else None
    return mean_high, mean_low
