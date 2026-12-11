"""Tide Prediction Engine — harmonic tide synthesis, fitting and prediction.

Pure Python 3 standard library.  Public API:

    from tide_prediction_engine import jakarta_synthetic, fit_constituents
    model = jakarta_synthetic()
    series = model.predict(0, 24 * 7, step_hours=1.0)
"""
from .constituents import CONSTITUENTS, DEFAULT_CONSTITUENT_NAMES, get_constituent
from .extremes import Extreme, find_extremes, find_model_extremes
from .fitting import FitResult, compare_models, fit_constituents
from .model import HarmonicTerm, TideModel
from .scenarios import diurnal_demo, get_scenario, jakarta_synthetic, semidiurnal_demo
from .stats import classify_form_factor, classify_tide, form_factor, series_stats

__version__ = "1.0.0"

__all__ = [
    "CONSTITUENTS",
    "DEFAULT_CONSTITUENT_NAMES",
    "Extreme",
    "FitResult",
    "HarmonicTerm",
    "TideModel",
    "__version__",
    "classify_form_factor",
    "classify_tide",
    "compare_models",
    "diurnal_demo",
    "find_extremes",
    "find_model_extremes",
    "fit_constituents",
    "form_factor",
    "get_constituent",
    "get_scenario",
    "jakarta_synthetic",
    "semidiurnal_demo",
    "series_stats",
]
