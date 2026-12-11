# Tide Prediction Engine

**An end-to-end harmonic tide engine in pure Python (standard library
only): synthesize a tide from astronomical constituents, recover those
constituents from an observed record by least squares written from
scratch, predict future heights, find high/low waters, classify the
tidal regime, and export CSV + SVG + Markdown reports.**

Coastal work — ports, flood defence, aquaculture, offshore operations —
depends on knowing the water height hours to years ahead. Operational
agencies do this with harmonic analysis: the tide is decomposed into
sinusoids at known astronomical frequencies (M2, S2, K1, O1, …), each
with a locally fitted amplitude and phase. This project implements
that full pipeline transparently, with no numpy and no black boxes, and
validates it against known ground truth.

## Demonstrated results (real runs, in `examples/output/`)

- **Exact constituent recovery:** fitting all 8 constituents to 60 days
  of noiseless hourly synthetic data recovers every amplitude to
  < 2×10⁻¹⁵ m and every phase to < 2×10⁻¹² degrees
  (RMSE 2.1×10⁻¹⁵ m, R² = 1.000000).
- **Robust under noise:** with seeded 1 cm Gaussian noise on the same
  record, amplitude errors stay ≤ 4.8×10⁻⁴ m and phase errors ≤ 0.28°
  (RMSE 9.9×10⁻³ m, R² = 0.999231).
- **Regime classification:** the synthetic Jakarta-like station has
  form factor F = (K1+O1)/(M2+S2) = (0.32+0.24)/(0.18+0.07) = **2.24**,
  i.e. **mixed, mainly diurnal**; its 7-day prediction spans
  0.166–1.871 m (range 1.705 m) with 21 high/low waters, charted in
  `examples/output/tide_curve.svg` and tabulated in
  `examples/output/report.md`.

> ⚠️ The bundled "Jakarta-like" station uses **invented** harmonic
> constants chosen to mimic a diurnal-leaning mixed regime. It is
> **not BMKG data** and must not be used for navigation or flood
> decisions. Feed the fitter a real gauge record to analyse a real
> station.

## Skills demonstrated

Python (stdlib-only design) · harmonic / Fourier analysis ·
least-squares estimation · numerical linear algebra from scratch
(normal equations, Gaussian elimination with partial pivoting) ·
signal extrema detection with parabolic refinement · tidal
oceanography (constituents, form factor, shallow-water overtides) ·
CLI design · CSV/JSON/SVG/Markdown reporting · unit testing against
ground truth (61 tests) · technical documentation with sourced research

## Quick start

```bash
export PYTHONPATH=src
python3 -m tide_prediction_engine fit --days 60        # fit + recovery check
python3 -m tide_prediction_engine extremes --days 3    # high/low waters
python3 -m tide_prediction_engine report --days 7 --out-dir report-out
python3 examples/jakarta_synthetic.py                  # 7-day demo + outputs
python3 examples/fit_recovery.py                       # validation demo
python3 -m unittest discover -s tests -v               # 61 tests
```

## How it works

```
h(t) = H0 + Σ A_i · cos(ω_i t − g_i)      i ∈ {M2, S2, N2, K1, O1, P1, Q1, M4}
```

| Constituent | Period (h) | | Constituent | Period (h) |
|---|---:|---|---|---:|
| M2 | 12.4206012 | | O1 | 25.81933871 |
| S2 | 12.0000000 | | P1 | 24.06588766 |
| N2 | 12.65834751 | | Q1 | 26.8683500 |
| K1 | 23.93447213 | | M4 | 6.2103006 |

Periods are the standard astronomical values, cross-checked against
NOAA Tides & Currents published constituent speeds (e.g. M2
28.984104 °/h). Fitting linearises each term as
`A cos(ωt−g) = a cos ωt + b sin ωt` and solves the normal equations;
amplitude/phase come back as `A = √(a²+b²)`, `g = atan2(b, a)`.
Extremes are refined parabolically for sub-sample timing. See
[`docs/THEORY.md`](docs/THEORY.md) and
[`docs/RESEARCH.md`](docs/RESEARCH.md) for the full derivation and
sources (NOAA, Doodson 1921, Pugh 1987).

## Project layout

```
src/tide_prediction_engine/   14 modules: constituents, model, linalg,
                              fitting, extremes, stats, scenarios,
                              io_csv, svg, report, validation, cli
tests/                        61 unittest tests mirroring the modules
examples/                     runnable demos + real generated outputs
docs/                         RESEARCH / THEORY / USAGE / ARCHITECTURE
```

## Limitations

Nodal (18.6-year) modulation, meteorological surge, seasonal terms and
datum transforms are out of scope; the phase constants absorb the
astronomical argument at the fitting epoch. Closely spaced
constituents need long records to separate (≥30 days recommended,
as NOAA advises) — the solver raises on singular systems rather than
inventing constants.

## License

MIT — see [`LICENSE`](LICENSE).
