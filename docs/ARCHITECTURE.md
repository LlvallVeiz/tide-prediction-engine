# Architecture

```
src/tide_prediction_engine/
├── constituents.py   astronomical catalogue (periods, speeds, species)
├── model.py          HarmonicTerm + TideModel: h(t) synthesis/prediction
├── linalg.py         normal equations + Gaussian elimination (from scratch)
├── fitting.py        least-squares harmonic analysis + recovery comparison
├── extremes.py       high/low water detection, parabolic refinement
├── stats.py          series statistics, form factor, regime classification
├── scenarios.py      labelled synthetic stations (jakarta/semidiurnal/diurnal)
├── io_csv.py         CSV/JSON import-export for series and models
├── svg.py            dependency-free SVG tide-curve chart
├── report.py         Markdown report builder
├── validation.py     input checks shared by CLI/examples
├── cli.py            synth / fit / predict / extremes / report subcommands
└── __main__.py       python3 -m tide_prediction_engine
tests/                unittest suite (61 tests) mirroring the modules
examples/             jakarta_synthetic.py, fit_recovery.py + real outputs
docs/                 RESEARCH.md, THEORY.md, USAGE.md, ARCHITECTURE.md
```

Design choices:

- **Standard library only.** No numpy: the linear algebra is small
  (17 parameters for 8 constituents) and writing it out makes the
  method auditable and the project portable anywhere Python runs.
- **Immutable dataclasses** for terms/models; validation at
  construction (unknown constituent, negative amplitude, duplicates).
- **Ground truth first.** Synthetic scenarios with known constants let
  the test suite assert exact recovery, not just plausible output.
- **Honest labelling.** Synthetic data is labelled synthetic in code,
  CLI output, reports and docs; nothing here impersonates BMKG/NOAA
  observations.
