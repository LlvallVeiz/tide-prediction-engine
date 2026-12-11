# Tide prediction report — Synthetic Jakarta-like station (NOT BMKG data)

> Harmonic model `h(t) = H0 + sum A_i cos(omega_i t - g_i)`, t in hours from epoch, heights in metres.

## Station summary

- Mean sea level H0: **1.050 m**
- Form factor F = (K1+O1)/(M2+S2): **2.240**
- Tidal regime: **mixed, mainly diurnal**
- Sum of constituent amplitudes: 1.015 m

## Harmonic constituents

| Constituent | Period (h) | Amplitude (m) | Phase g (deg) | Description |
|---|---:|---:|---:|---|
| M2 | 12.4206 | 0.1800 | 140.00 | Principal lunar semidiurnal |
| S2 | 12.0000 | 0.0700 | 175.00 | Principal solar semidiurnal |
| N2 | 12.6583 | 0.0400 | 115.00 | Larger lunar elliptic semidiurnal |
| K1 | 23.9345 | 0.3200 | 210.00 | Lunisolar diurnal |
| O1 | 25.8193 | 0.2400 | 195.00 | Principal lunar diurnal |
| P1 | 24.0659 | 0.1000 | 205.00 | Principal solar diurnal |
| Q1 | 26.8683 | 0.0500 | 180.00 | Larger lunar elliptic diurnal |
| M4 | 6.2103 | 0.0150 | 60.00 | Shallow-water overtide of M2 |

## Prediction window statistics

- Samples: 673
- Mean height: 1.048 m
- Minimum / maximum: 0.166 m / 1.871 m
- Range in window: 1.705 m
- Standard deviation: 0.410 m
- Mean high water / mean low water: 1.445 m / 0.654 m

## High and low waters

| Type | t (h) | Height (m) |
|---|---:|---:|
| high | 15.89 | 1.872 |
| low | 24.41 | 0.165 |
| high | 40.62 | 1.859 |
| low | 49.06 | 0.203 |
| high | 65.35 | 1.795 |
| low | 73.68 | 0.284 |
| high | 82.04 | 1.109 |
| low | 83.32 | 1.103 |
| high | 90.07 | 1.680 |
| low | 98.27 | 0.395 |
| high | 106.29 | 1.135 |
| low | 108.73 | 1.096 |
| high | 114.77 | 1.523 |
| low | 122.81 | 0.522 |
| high | 130.66 | 1.186 |
| low | 134.24 | 1.082 |
| high | 139.46 | 1.338 |
| low | 147.28 | 0.650 |
| high | 155.12 | 1.258 |
| low | 160.02 | 1.043 |
| high | 164.10 | 1.140 |
