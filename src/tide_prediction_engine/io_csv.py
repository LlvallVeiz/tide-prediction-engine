"""CSV / JSON import and export for series and harmonic constants."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from .model import HarmonicTerm, TideModel


def write_series_csv(path: str | Path, series: list[tuple[float, float]]) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["t_hours", "height_m"])
        for t, h in series:
            writer.writerow([f"{t:.4f}", f"{h:.6f}"])
    return path


def read_series_csv(path: str | Path) -> list[tuple[float, float]]:
    """Read a two-column CSV with header t_hours,height_m."""
    rows: list[tuple[float, float]] = []
    with Path(path).open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None or "t_hours" not in reader.fieldnames:
            raise ValueError("CSV must have header 't_hours,height_m'")
        for line_no, row in enumerate(reader, start=2):
            try:
                rows.append((float(row["t_hours"]), float(row["height_m"])))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"bad numeric value on CSV line {line_no}") from exc
    if not rows:
        raise ValueError("CSV contains no data rows")
    return rows


def write_constituents_csv(path: str | Path, model: TideModel) -> Path:
    from .constituents import get_constituent

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["constituent", "period_hours", "amplitude_m", "phase_deg"])
        for term in model.terms:
            info = get_constituent(term.name)
            writer.writerow(
                [term.name, f"{info.period_hours:.7f}",
                 f"{term.amplitude_m:.6f}", f"{term.phase_deg:.4f}"]
            )
    return path


def model_to_dict(model: TideModel) -> dict:
    return {
        "label": model.label,
        "h0_m": model.h0_m,
        "terms": [
            {"name": t.name, "amplitude_m": t.amplitude_m, "phase_deg": t.phase_deg}
            for t in model.terms
        ],
    }


def model_from_dict(data: dict) -> TideModel:
    terms = tuple(
        HarmonicTerm(t["name"], float(t["amplitude_m"]), float(t["phase_deg"]))
        for t in data.get("terms", [])
    )
    return TideModel(float(data["h0_m"]), terms, str(data.get("label", "")))


def write_model_json(path: str | Path, model: TideModel) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(model_to_dict(model), indent=2) + "\n", encoding="utf-8")
    return path


def read_model_json(path: str | Path) -> TideModel:
    return model_from_dict(json.loads(Path(path).read_text(encoding="utf-8")))
