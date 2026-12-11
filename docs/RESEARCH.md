# Research notes

## Why harmonic constituents?

The tide at a coast is, to first order, the local response to periodic
astronomical forcing from the Moon and Sun. Because the forcing is a
sum of sinusoids with known astronomical frequencies, the observed
height can be modelled as a sum of sinusoids at those same frequencies
— the **harmonic constituents** — each with a station-specific
amplitude and phase lag. NOAA Tides & Currents states that 37
constituents normally have the greatest effect and are used to predict
tidal conditions for a location, that each constituent is represented
as a cosine curve, and that harmonic constants can only be calculated
through analysis of tidal data collected at the location (a minimum of
30 days, a year to observe all 37 directly). This engine implements
the eight constituents that dominate most records (M2, S2, N2, K1, O1,
P1, Q1) plus the shallow-water overtide M4.

NOAA writes the prediction formula as
`h = H0 + sum{ f H cos[a t + (V0 + u) - K] }`, where `f`/`u` are nodal
corrections, `V0` the astronomical argument at epoch, `H` the
amplitude and `K` the phase lag. This engine uses the equivalent
local form `h(t) = H0 + sum A_i cos(omega_i t - g_i)` with the
astronomical argument and nodal terms absorbed into `g_i` — exactly
what a least-squares fit of a local record recovers. Nodal (18.6-year)
modulation is therefore **not** modelled; see Limitations in the README.

## Constituent periods

Periods are the standard astronomical values. Cross-check against
NOAA's published constituent speeds (speed = 360° / period):
M2 28.984104 °/h → 12.4206012 h, S2 30.0 °/h → 12 h,
N2 28.43973 °/h → 12.65834751 h, K1 15.041069 °/h → 23.93447213 h,
M4 57.96821 °/h → 6.2103006 h. O1 (25.81933871 h), P1 (24.06588766 h)
and Q1 (26.86835 h) are the standard values tabulated in the same
references (rounded in NOAA station pages to 25.82 h, 24.07 h, 26.87 h).

| Name | Period (h) | Origin |
|---|---:|---|
| M2 | 12.4206012 | Principal lunar semidiurnal — largest constituent at most stations |
| S2 | 12.0 | Principal solar semidiurnal |
| N2 | 12.65834751 | Larger lunar elliptic (Moon's varying distance) |
| K1 | 23.93447213 | Lunisolar diurnal (declination) |
| O1 | 25.81933871 | Principal lunar diurnal |
| P1 | 24.06588766 | Principal solar diurnal |
| Q1 | 26.86835 | Larger lunar elliptic diurnal |
| M4 | 6.2103006 | Shallow-water overtide of M2 (nonlinear, period = M2/2) |

## Historical basis

- **Doodson (1921)**, *The harmonic development of the tide-generating
  potential*, expressed the tide-generating potential as a harmonic
  series (388 frequencies) — the theoretical basis for fixed-frequency
  constituent analysis.
- **Pugh, *Tides, Surges and Mean Sea-Level* (1987)** is the standard
  text on harmonic analysis/prediction practice, form-factor
  classification and shallow-water constituents.
- **NOAA Special Publication NOS CO-OPS 3**, *Tidal Analysis and
  Predictions*, documents the operational harmonic method NOAA
  recommends for the mathematics.

## Form factor classification

F = (K1 + O1) / (M2 + S2) compares diurnal with semidiurnal strength
(Courtier's form number, in use since van der Stok 1897). Bands used
here, consistent across NOAA-derived references: F ≤ 0.25 semidiurnal;
0.25 < F ≤ 1.5 mixed mainly semidiurnal; 1.5 < F ≤ 3 mixed mainly
diurnal; F > 3 diurnal.

## Record length and separability

Closely spaced constituents need long records to separate (Rayleigh
criterion): M2/S2 beat over ~14.8 days, K1/O1 over ~13.7 days,
S2/K2 and K1/P1 over ~6 months. That is why the fitting examples use
60–90 day records and why NOAA asks for at least 30 days. Fitting
eight constituents to a few days of data would be ill-conditioned;
the solver raises on a singular system instead of inventing constants.

## References

- NOAA Tides & Currents — *About Harmonic Constituents*:
  https://tidesandcurrents.noaa.gov/about_harmonic_constituents
- NOAA Tides & Currents — *Harmonic Constituents* (station example with
  published speeds, e.g. M2 28.984104 °/h):
  https://tidesandcurrents.noaa.gov/harcon.html?id=8516661
- Doodson, A. T. (1921), *The harmonic development of the
  tide-generating potential*, Proc. R. Soc. A 100:
  http://hsiaoscu.pbworks.com/w/file/fetch/145432551/rspa.1921.0088.pdf
- Pugh, D. T. (1987), *Tides, Surges and Mean Sea-Level*, Wiley.
  (Book; no URL.)
- Form-factor bands cross-checked against:
  https://tideref.us/guides/types-of-tides.html and
  https://www.calcoasttides.com/learn/mixed-semidiurnal-tides
