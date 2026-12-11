"""Harmonic tide model:  h(t) = H0 + sum_i A_i * cos(omega_i * t - g_i).

Time ``t`` is in hours from an arbitrary epoch chosen by the caller;
heights are in metres, amplitudes in metres and phases ``g_i`` in
degrees.  This is the classical harmonic form described by NOAA
(h = H0 + sum f H cos[a t + (V0+u) - K]) with the astronomical argument
and nodal corrections absorbed into the phase, which is exactly the
form recovered by least-squares fitting of a local record.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from .constituents import angular_frequency, get_constituent


@dataclass(frozen=True)
class HarmonicTerm:
    """One fitted/specified constituent: amplitude (m) and phase lag (deg)."""

    name: str
    amplitude_m: float
    phase_deg: float

    def __post_init__(self) -> None:
        get_constituent(self.name)  # validates the name
        if self.amplitude_m < 0:
            raise ValueError("amplitude_m must be >= 0")
        object.__setattr__(self, "name", self.name.strip().upper())
        object.__setattr__(self, "phase_deg", self.phase_deg % 360.0)

    @property
    def omega(self) -> float:
        return angular_frequency(self.name)

    def height_at(self, t_hours: float) -> float:
        return self.amplitude_m * math.cos(
            self.omega * t_hours - math.radians(self.phase_deg)
        )

    def derivative_at(self, t_hours: float) -> float:
        """dh/dt in metres per hour."""
        return -self.amplitude_m * self.omega * math.sin(
            self.omega * t_hours - math.radians(self.phase_deg)
        )


@dataclass(frozen=True)
class TideModel:
    """Mean level H0 plus a set of harmonic terms."""

    h0_m: float
    terms: tuple[HarmonicTerm, ...] = field(default_factory=tuple)
    label: str = ""

    def __post_init__(self) -> None:
        names = [t.name for t in self.terms]
        if len(set(names)) != len(names):
            raise ValueError(f"duplicate constituents in model: {names}")

    # -- lookup ---------------------------------------------------------
    def term(self, name: str) -> HarmonicTerm | None:
        key = name.strip().upper()
        for term in self.terms:
            if term.name == key:
                return term
        return None

    def amplitude(self, name: str) -> float:
        term = self.term(name)
        return term.amplitude_m if term is not None else 0.0

    @property
    def constituent_names(self) -> tuple[str, ...]:
        return tuple(t.name for t in self.terms)

    # -- synthesis / prediction ----------------------------------------
    def height_at(self, t_hours: float) -> float:
        return self.h0_m + sum(term.height_at(t_hours) for term in self.terms)

    def derivative_at(self, t_hours: float) -> float:
        return sum(term.derivative_at(t_hours) for term in self.terms)

    def predict(
        self, start_hours: float, end_hours: float, step_hours: float = 1.0
    ) -> list[tuple[float, float]]:
        """Sample heights from start to end inclusive at a fixed step."""
        if step_hours <= 0:
            raise ValueError("step_hours must be positive")
        if end_hours < start_hours:
            raise ValueError("end_hours must be >= start_hours")
        count = int(round((end_hours - start_hours) / step_hours))
        return [
            (start_hours + i * step_hours,
             self.height_at(start_hours + i * step_hours))
            for i in range(count + 1)
        ]

    def with_terms(self, terms: tuple[HarmonicTerm, ...]) -> "TideModel":
        return TideModel(self.h0_m, terms, self.label)
