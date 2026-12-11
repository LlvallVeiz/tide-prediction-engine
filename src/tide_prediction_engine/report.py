"""Markdown report generation from a model and its prediction."""
from __future__ import annotations

from pathlib import Path

from .constituents import get_constituent
from .extremes import Extreme, mean_high_low
from .model import TideModel
from .stats import amplitude_sum, classify_tide, series_stats


def build_report(
    model: TideModel,
    series: list[tuple[float, float]],
    extremes: list[Extreme],
    fit_note: str = "",
) -> str:
    stats = series_stats(series)
    f_value, regime = classify_tide(model)
    mean_high, mean_low = mean_high_low(extremes)
    lines = [
        f"# Tide prediction report — {model.label or 'unnamed station'}",
        "",
        "> Harmonic model `h(t) = H0 + sum A_i cos(omega_i t - g_i)`, "
        "t in hours from epoch, heights in metres.",
        "",
        "## Station summary",
        "",
        f"- Mean sea level H0: **{model.h0_m:.3f} m**",
        f"- Form factor F = (K1+O1)/(M2+S2): **{f_value:.3f}**",
        f"- Tidal regime: **{regime}**",
        f"- Sum of constituent amplitudes: {amplitude_sum(model):.3f} m",
        "",
        "## Harmonic constituents",
        "",
        "| Constituent | Period (h) | Amplitude (m) | Phase g (deg) | Description |",
        "|---|---:|---:|---:|---|",
    ]
    for term in model.terms:
        info = get_constituent(term.name)
        lines.append(
            f"| {term.name} | {info.period_hours:.4f} | {term.amplitude_m:.4f} "
            f"| {term.phase_deg:.2f} | {info.description} |"
        )
    lines += [
        "",
        "## Prediction window statistics",
        "",
        f"- Samples: {stats.count}",
        f"- Mean height: {stats.mean_m:.3f} m",
        f"- Minimum / maximum: {stats.min_m:.3f} m / {stats.max_m:.3f} m",
        f"- Range in window: {stats.range_m:.3f} m",
        f"- Standard deviation: {stats.std_m:.3f} m",
    ]
    if mean_high is not None and mean_low is not None:
        lines.append(
            f"- Mean high water / mean low water: {mean_high:.3f} m / {mean_low:.3f} m"
        )
    lines += ["", "## High and low waters", "",
              "| Type | t (h) | Height (m) |", "|---|---:|---:|"]
    for extreme in extremes:
        lines.append(
            f"| {extreme.kind} | {extreme.t_hours:.2f} | {extreme.height_m:.3f} |"
        )
    if fit_note:
        lines += ["", "## Fit quality", "", fit_note]
    lines.append("")
    return "\n".join(lines)


def write_report(path: str | Path, model, series, extremes, fit_note="") -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build_report(model, series, extremes, fit_note), encoding="utf-8")
    return path
