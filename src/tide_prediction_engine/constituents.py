"""Catalogue of the principal tidal harmonic constituents.

Periods are the standard astronomical values used in harmonic tide
prediction (speed = 360 deg / period).  They agree, to the precision
published there, with the constituent speeds listed by NOAA Tides &
Currents (e.g. M2 speed 28.984104 deg/h -> period 12.4206012 h,
S2 30.0 deg/h -> 12 h, N2 28.43973 deg/h, K1 15.041069 deg/h,
M4 57.96821 deg/h).  See docs/RESEARCH.md for sources.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class ConstituentInfo:
    """Static astronomical facts about one harmonic constituent."""

    name: str
    period_hours: float
    description: str
    species: str  # "semidiurnal", "diurnal" or "shallow-water"

    @property
    def speed_deg_per_hour(self) -> float:
        return 360.0 / self.period_hours

    @property
    def angular_frequency(self) -> float:
        """Angular frequency omega in radians per hour."""
        return 2.0 * math.pi / self.period_hours

    @property
    def cycles_per_day(self) -> float:
        return 24.0 / self.period_hours


CONSTITUENTS: dict[str, ConstituentInfo] = {
    info.name: info
    for info in (
        ConstituentInfo("M2", 12.4206012, "Principal lunar semidiurnal", "semidiurnal"),
        ConstituentInfo("S2", 12.0, "Principal solar semidiurnal", "semidiurnal"),
        ConstituentInfo("N2", 12.65834751, "Larger lunar elliptic semidiurnal", "semidiurnal"),
        ConstituentInfo("K1", 23.93447213, "Lunisolar diurnal", "diurnal"),
        ConstituentInfo("O1", 25.81933871, "Principal lunar diurnal", "diurnal"),
        ConstituentInfo("P1", 24.06588766, "Principal solar diurnal", "diurnal"),
        ConstituentInfo("Q1", 26.86835, "Larger lunar elliptic diurnal", "diurnal"),
        ConstituentInfo("M4", 6.2103006, "Shallow-water overtide of M2", "shallow-water"),
    )
}

#: Default fitting/prediction set, in a stable order.
DEFAULT_CONSTITUENT_NAMES: tuple[str, ...] = (
    "M2", "S2", "N2", "K1", "O1", "P1", "Q1", "M4",
)


def get_constituent(name: str) -> ConstituentInfo:
    key = name.strip().upper()
    try:
        return CONSTITUENTS[key]
    except KeyError:
        known = ", ".join(sorted(CONSTITUENTS))
        raise ValueError(f"unknown constituent {name!r}; known: {known}") from None


def period_hours(name: str) -> float:
    return get_constituent(name).period_hours


def angular_frequency(name: str) -> float:
    return get_constituent(name).angular_frequency
