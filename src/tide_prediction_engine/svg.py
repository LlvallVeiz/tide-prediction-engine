"""Dependency-free SVG line chart for a predicted tide curve."""
from __future__ import annotations

from pathlib import Path

from .extremes import Extreme


def render_svg(
    series: list[tuple[float, float]],
    title: str = "Predicted tide height",
    extremes: list[Extreme] | None = None,
    width: int = 960,
    height: int = 420,
) -> str:
    if len(series) < 2:
        raise ValueError("need at least two points to draw a chart")
    margin_l, margin_r, margin_t, margin_b = 64, 24, 44, 48
    plot_w = width - margin_l - margin_r
    plot_h = height - margin_t - margin_b
    t_min, t_max = series[0][0], series[-1][0]
    heights = [h for _, h in series]
    h_min, h_max = min(heights), max(heights)
    pad = 0.08 * (h_max - h_min or 1.0)
    h_min -= pad
    h_max += pad

    def x(t: float) -> float:
        return margin_l + (t - t_min) / (t_max - t_min or 1.0) * plot_w

    def y(h: float) -> float:
        return margin_t + (h_max - h) / (h_max - h_min) * plot_h

    points = " ".join(f"{x(t):.1f},{y(h):.1f}" for t, h in series)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">',
        f"<title>{title}</title>",
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="{width/2:.0f}" y="26" text-anchor="middle" '
        f'font-family="sans-serif" font-size="17" font-weight="bold">{title}</text>',
    ]
    # Horizontal gridlines + y labels (5 ticks).
    for i in range(5):
        value = h_min + (h_max - h_min) * i / 4
        yy = y(value)
        parts.append(
            f'<line x1="{margin_l}" y1="{yy:.1f}" x2="{width-margin_r}" y2="{yy:.1f}" '
            f'stroke="#e2e8f0" stroke-width="1"/>'
        )
        parts.append(
            f'<text x="{margin_l-8}" y="{yy+4:.1f}" text-anchor="end" '
            f'font-family="sans-serif" font-size="12">{value:.2f}</text>'
        )
    # X labels every 24 h when the span allows it.
    span_days = int((t_max - t_min) // 24)
    for d in range(span_days + 1):
        t = t_min + d * 24
        parts.append(
            f'<text x="{x(t):.1f}" y="{height-24}" text-anchor="middle" '
            f'font-family="sans-serif" font-size="12">day {d}</text>'
        )
    parts.append(
        f'<polyline fill="none" stroke="#0369a1" stroke-width="2" points="{points}"/>'
    )
    for extreme in extremes or []:
        color = "#dc2626" if extreme.kind == "high" else "#16a34a"
        parts.append(
            f'<circle cx="{x(extreme.t_hours):.1f}" cy="{y(extreme.height_m):.1f}" '
            f'r="4" fill="{color}"/>'
        )
    parts.append(
        f'<text x="{margin_l}" y="{height-6}" font-family="sans-serif" '
        f'font-size="12">time (days from epoch) · red = high water, green = low water</text>'
    )
    parts.append(
        f'<text x="16" y="{height/2:.0f}" font-family="sans-serif" font-size="12" '
        f'transform="rotate(-90 16 {height/2:.0f})" text-anchor="middle">height (m)</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def write_svg(path: str | Path, series, title="Predicted tide height",
              extremes=None) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_svg(series, title, extremes), encoding="utf-8")
    return path
