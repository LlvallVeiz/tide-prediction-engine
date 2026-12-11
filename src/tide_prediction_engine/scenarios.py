"""Built-in synthetic station scenarios.

IMPORTANT: every scenario here is SYNTHETIC.  The "Jakarta-like"
station uses invented harmonic constants chosen to mimic the
diurnal-leaning mixed regime typical of the north Java coast; it is
NOT measured BMKG data and must not be used for navigation or flood
decisions.  It exists so the full synth -> fit -> predict pipeline can
be demonstrated and validated against known ground truth.
"""
from __future__ import annotations

from .model import HarmonicTerm, TideModel


def jakarta_synthetic() -> TideModel:
    """Synthetic Jakarta-like station (invented constants, labelled as such).

    Hand check of the form factor:
        F = (K1 + O1) / (M2 + S2) = (0.32 + 0.24) / (0.18 + 0.07)
          = 0.56 / 0.25 = 2.24  ->  mixed, mainly diurnal.
    """
    return TideModel(
        h0_m=1.05,
        terms=(
            HarmonicTerm("M2", 0.18, 140.0),
            HarmonicTerm("S2", 0.07, 175.0),
            HarmonicTerm("N2", 0.04, 115.0),
            HarmonicTerm("K1", 0.32, 210.0),
            HarmonicTerm("O1", 0.24, 195.0),
            HarmonicTerm("P1", 0.10, 205.0),
            HarmonicTerm("Q1", 0.05, 180.0),
            HarmonicTerm("M4", 0.015, 60.0),
        ),
        label="Synthetic Jakarta-like station (NOT BMKG data)",
    )


def semidiurnal_demo() -> TideModel:
    """Synthetic M2-dominated station: F = (0.08+0.06)/(0.90+0.35) = 0.112."""
    return TideModel(
        h0_m=2.40,
        terms=(
            HarmonicTerm("M2", 0.90, 80.0),
            HarmonicTerm("S2", 0.35, 120.0),
            HarmonicTerm("N2", 0.18, 55.0),
            HarmonicTerm("K1", 0.08, 150.0),
            HarmonicTerm("O1", 0.06, 140.0),
        ),
        label="Synthetic semidiurnal demo station",
    )


def diurnal_demo() -> TideModel:
    """Synthetic K1/O1-dominated station: F = (0.55+0.40)/(0.08+0.03) = 8.64."""
    return TideModel(
        h0_m=0.85,
        terms=(
            HarmonicTerm("M2", 0.08, 100.0),
            HarmonicTerm("S2", 0.03, 130.0),
            HarmonicTerm("K1", 0.55, 190.0),
            HarmonicTerm("O1", 0.40, 175.0),
            HarmonicTerm("P1", 0.17, 185.0),
        ),
        label="Synthetic diurnal demo station",
    )


SCENARIOS = {
    "jakarta": jakarta_synthetic,
    "semidiurnal": semidiurnal_demo,
    "diurnal": diurnal_demo,
}


def get_scenario(name: str) -> TideModel:
    try:
        return SCENARIOS[name.strip().lower()]()
    except KeyError:
        known = ", ".join(sorted(SCENARIOS))
        raise ValueError(f"unknown scenario {name!r}; known: {known}") from None
