"""Command-line interface: synth, fit, predict, extremes, report.

Examples (from the repository root):

    PYTHONPATH=src python3 -m tide_prediction_engine synth --days 7 --out obs.csv
    PYTHONPATH=src python3 -m tide_prediction_engine fit --input obs.csv
    PYTHONPATH=src python3 -m tide_prediction_engine predict --days 3
    PYTHONPATH=src python3 -m tide_prediction_engine extremes --days 3
    PYTHONPATH=src python3 -m tide_prediction_engine report --out-dir out
"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

from .constituents import DEFAULT_CONSTITUENT_NAMES
from .extremes import find_model_extremes
from .fitting import compare_models, fit_constituents
from .io_csv import read_series_csv, write_constituents_csv, write_model_json, write_series_csv
from .report import write_report
from .scenarios import SCENARIOS, get_scenario
from .stats import classify_tide, series_stats
from .svg import write_svg


def _add_scenario(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--scenario", default="jakarta",
                        choices=sorted(SCENARIOS),
                        help="synthetic station scenario (default: jakarta)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="tide-prediction-engine",
        description="Harmonic tide synthesis, least-squares fitting and prediction.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("synth", help="synthesize an observation series to CSV")
    _add_scenario(p)
    p.add_argument("--days", type=float, default=30.0)
    p.add_argument("--step-hours", type=float, default=1.0)
    p.add_argument("--noise-m", type=float, default=0.0,
                   help="Gaussian noise sigma in metres (seeded, reproducible)")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--out", default="observations.csv")

    p = sub.add_parser("fit", help="fit constituents to an observation CSV")
    _add_scenario(p)
    p.add_argument("--input", help="CSV with t_hours,height_m; "
                   "omit to fit a freshly synthesized series")
    p.add_argument("--days", type=float, default=60.0,
                   help="synthetic record length when --input is omitted")
    p.add_argument("--constituents", default=",".join(DEFAULT_CONSTITUENT_NAMES))
    p.add_argument("--out-json", help="also write fitted model JSON here")

    p = sub.add_parser("predict", help="predict heights over a window")
    _add_scenario(p)
    p.add_argument("--start-hours", type=float, default=0.0)
    p.add_argument("--days", type=float, default=3.0)
    p.add_argument("--step-hours", type=float, default=1.0)
    p.add_argument("--out", help="write CSV here instead of stdout")

    p = sub.add_parser("extremes", help="list high/low waters in a window")
    _add_scenario(p)
    p.add_argument("--start-hours", type=float, default=0.0)
    p.add_argument("--days", type=float, default=3.0)

    p = sub.add_parser("report", help="write CSV + SVG + Markdown report")
    _add_scenario(p)
    p.add_argument("--days", type=float, default=7.0)
    p.add_argument("--step-hours", type=float, default=0.25)
    p.add_argument("--out-dir", default="report-out")
    return parser


def _cmd_synth(args) -> int:
    model = get_scenario(args.scenario)
    series = model.predict(0.0, args.days * 24.0, args.step_hours)
    if args.noise_m > 0:
        rng = random.Random(args.seed)
        series = [(t, h + rng.gauss(0.0, args.noise_m)) for t, h in series]
    write_series_csv(args.out, series)
    print(f"wrote {len(series)} samples to {args.out} "
          f"({model.label}; noise sigma={args.noise_m} m, seed={args.seed})")
    return 0


def _cmd_fit(args) -> int:
    names = tuple(n.strip().upper() for n in args.constituents.split(",") if n.strip())
    if args.input:
        series = read_series_csv(args.input)
        reference = None
    else:
        reference = get_scenario(args.scenario)
        series = reference.predict(0.0, args.days * 24.0, 1.0)
    result = fit_constituents([t for t, _ in series], [h for _, h in series], names)
    model = result.model
    print(f"fit: n={result.n_observations}  H0={model.h0_m:.4f} m  "
          f"RMSE={result.rmse_m:.3e} m  max|err|={result.max_abs_error_m:.3e} m  "
          f"R^2={result.r_squared:.6f}")
    print(f"{'name':<5} {'ampl (m)':>10} {'phase (deg)':>12}")
    for term in model.terms:
        print(f"{term.name:<5} {term.amplitude_m:>10.4f} {term.phase_deg:>12.2f}")
    f_value, regime = classify_tide(model)
    print(f"form factor F={f_value:.3f} -> {regime}")
    if reference is not None:
        print("recovery vs embedded truth:")
        for row in compare_models(reference, model):
            print(f"  {row['name']:<4} dA={row['amplitude_error_m']:+.2e} m  "
                  f"dg={row['phase_error_deg']:+.2e} deg")
    if args.out_json:
        write_model_json(args.out_json, model)
        print(f"wrote fitted model to {args.out_json}")
    return 0


def _cmd_predict(args) -> int:
    model = get_scenario(args.scenario)
    series = model.predict(args.start_hours,
                           args.start_hours + args.days * 24.0, args.step_hours)
    if args.out:
        write_series_csv(args.out, series)
        stats = series_stats(series)
        print(f"wrote {len(series)} predictions to {args.out}; "
              f"range {stats.min_m:.3f}..{stats.max_m:.3f} m")
    else:
        print("t_hours,height_m")
        for t, h in series:
            print(f"{t:.4f},{h:.6f}")
    return 0


def _cmd_extremes(args) -> int:
    model = get_scenario(args.scenario)
    extremes = find_model_extremes(
        model, args.start_hours, args.start_hours + args.days * 24.0)
    print(f"{'type':<6} {'t (h)':>10} {'height (m)':>11}")
    for e in extremes:
        print(f"{e.kind:<6} {e.t_hours:>10.2f} {e.height_m:>11.3f}")
    return 0


def _cmd_report(args) -> int:
    model = get_scenario(args.scenario)
    out_dir = Path(args.out_dir)
    series = model.predict(0.0, args.days * 24.0, args.step_hours)
    extremes = find_model_extremes(model, 0.0, args.days * 24.0)
    write_series_csv(out_dir / "prediction.csv", series)
    write_constituents_csv(out_dir / "constituents.csv", model)
    write_svg(out_dir / "tide_curve.svg", series,
              title=f"{model.label} — {args.days:g}-day prediction",
              extremes=extremes)
    write_report(out_dir / "report.md", model, series, extremes)
    f_value, regime = classify_tide(model)
    print(f"report written to {out_dir}/ (prediction.csv, constituents.csv, "
          f"tide_curve.svg, report.md); F={f_value:.3f} -> {regime}")
    return 0


_COMMANDS = {
    "synth": _cmd_synth,
    "fit": _cmd_fit,
    "predict": _cmd_predict,
    "extremes": _cmd_extremes,
    "report": _cmd_report,
}


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return _COMMANDS[args.command](args)
    except (ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
