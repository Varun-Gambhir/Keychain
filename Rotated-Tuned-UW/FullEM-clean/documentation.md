# Clean full-board EM investigation

Prototype investigation only. **Hold fabrication.** This directory contains a
corrected openEMS model of the rotated Rev U and Rev W keychain boards. The
earlier Codex runs under `../FullEM/` are left untouched.

## What was wrong in the original model

The original `FullEM/model.py` exported each copper shape by rasterising it
onto the grid and emitting 1-D `AddBox` segments along the sampled cells.
That treats a filled 2-D copper polygon as a grid of wire-like line boxes:

- A 0.5 mm printed run collapses to a single grid-row/column wire whose
  effective width changes with pitch.
- Thin runs that fall between grid samples can disappear entirely.
- The local width/edge error depends on whether the grid is 0.20 mm or
  0.16 mm. That explains why the original "normal" and "fine" sweeps
  disagreed on S11 even though both sampled the same board.
- Component boxes could also miss pad copper or contact it at one node.

The clean model (`geom2.py` + `model2.py`) instead:

- extracts exact copper and pads with Shapely from the KiCad board;
- emits 2-D zero-thickness PEC sheets made from merged grid cells
  (`add_sheet`), preserving the real copper span at any pitch;
- uses a locally dense graded mesh over the RF/antenna area (uniform 0.10 mm
  in-plane) and grades out to the same 36 x 41 mm board domain;
- aligns the excitation port gap to grid lines so the 50 Ω port cannot
  overlap the ground sheet;
- handles the W synthetic copper link and U ground-clearance geometry
  explicitly.

## Lumped component contact model

The legacy lumped-element box was a one-cell line across the component gap.
With openEMS `caps=True`, a line box that spans only one transverse cell
creates no end-cap surface and contacts the pad copper at a single node.
The default is now a full-pad-width sheet box spanning the exact raster gap
(`--lumped-geom sheet`); `--lumped-geom line` retains the legacy geometry for
comparison.

Minimal 1.8–2.8 GHz lumped test (`ltests/lumped_test.py`, air pads):

| Element | Geometry | Effective value at 2440 MHz |
|---|---|---|
| C 1.2 pF, sheet `LEtype=0` | 2-cell gap, 3 mm wide | 1.399 pF (incl. ~0.07 pF gap) |
| C 1.2 pF, line | one cell wide | 1.619 pF |
| L 3 nH, sheet `LEtype=0` | 2-cell gap, 3 mm wide | 3.710 nH |
| L 3 nH, line | one cell wide | 3.942 nH |
| R 50 Ω, sheet | 2-cell gap, 3 mm wide | 51.98 + 3.82j Ω |

For single-line boxes `LEtype=1` is equivalent, but for multi-cell sheet
boxes SERIES (`LEtype=1`) is unstable; use PARALLEL (`LEtype=0`, default).

## Critical run-configuration finding: the hood

In both the original and clean model, the dielectric `Hood` polymer
(εr = 2.8, from `profile.json`) was selected by testing whether the output
directory name contained the string `hood`. Many exploratory matching runs
(`W-M1-*`, `W-*-z1pilot`, `U-y*`) did **not** contain `hood` and therefore
silently ran without the hood, while the reference cases
(`W1.2hood-*`, `U2.2hood-*`) included it. This alone explains much of the
apparent ideal-network-versus-EM conflict.

`model2.py` now has explicit `--hood` and `--no-hood` options (while keeping
the old name-based behaviour for compatibility) and prints
`hood polymer ON/OFF` in every log. At the same zref2 mesh, converged W bare
board results are:

| W bare board, zref2 converged | Hood | Worst 50 Ω BLE | Z2440 |
|---|---|---|---|
| `W1.2-sheet-bare-z2long` | OFF | −4.39 dB | 16.9 + 4.1j Ω |
| `W1.2hood-bare-z2long` | ON | −8.08 dB | 33.5 + 15.4j Ω |

The hood is part of the official product model (`FullEM` cases `U1.2hood`,
`W1.2hood`), so all design recommendations must use hooded runs.

## Convergence and mesh observations

- Pilot runs (26,000 steps) are **not** energy-converged (typically −25 to
  −33 dB at zref2) and must not be used for final BOM sign-off. At a fixed
  zref2 mesh, however, they track converged results well enough for
  screening: W hooded bare pilot gave Z2440 = 34.3 + 14.7j and worst
  −8.37 dB versus converged 33.5 + 15.4j and −8.08 dB; W-M1 sheet no-hood
  pilot gave 74.1 − 85.6j / −3.62 dB versus converged 79.8 − 83.9j /
  −3.90 dB.
- Spatial convergence is incomplete at zref1. For W bare with hood:
  zref1 pilot Z2440 = 20.5 + 9.2j (worst −5.29 dB), zref2 converged
  33.5 + 15.4j (−8.08 dB), zref3-long converged 40.0 + 17.1j (−9.37 dB).
  zref2 is a reasonable screening mesh; zref3 is the spatial reference.
- Long runs are reported only if the −50 dB energy criterion was reached.
  The `verify_runs.py` script audits convergence, hood state, and lumped
  values for every run.

## Component inventory constraint (bench stock)

Only parts already on hand may be used in C13/C14/L2, one part per footprint:

- C13, C14 (0402 C0G): 1.5 pF or DNP. (The 15 pF 0603 C0G is roughly a
  short at 2.44 GHz and is not useful as a shunt matching capacitor here.)
- L2 (0402 footprint): 0 ohm jumper or 2.4 nH 0402 in the stock builds, or
  one of the 1.5 pF 0402 C0G parts in series for the new U trim variant
  (same 0402 land pattern). The 2 nH 0603, 22 nH and 24 nH parts do not fit
  the 0402 L2 footprint cleanly; 22/24 nH are also an RF open at 2.44 GHz.
  They are not assumed for the recommended BOM.

This limits the W buildable combinations to L2 = 0 ohm or 2.4 nH with each
shunt position open or 1.5 pF. Two 1.5 pF parts stacked to make 3 pF are not
treated as a production option; any such bench experiment is labelled
separately.

## Results and recommendations

All numbers below are hood ON, sheet lumped geometry, zref2, and converged
to the -50 dB energy criterion unless marked otherwise. Worst S11 is over
2402-2480 MHz, referenced to 35 ohm for U and 50 ohm for W.

### W

| W build (stock parts only) | Worst | Dip | Z2440 | Status |
|---|---|---|---|---|
| **L2 0 ohm, C13/C14 DNP (baseline)** | **-8.08 dB @2402** | 2477 MHz, -14.0 dB | 33.5 + 15.4j | CONV, 62,361 steps |
| L2 2.4 nH, C13/C14 1.5/1.5 pF | -8.50 dB @2480 | 2408 MHz, -9.8 dB | 36.4 - 27.5j | CONV, 49,348 steps |
| L2 2.4 nH, C13 1.5 pF, C14 3.0 pF (stacked) | -6.26 dB @2402 | 2466 MHz, -12.1 dB | 79.5 - 28.7j | CONV, 52,390 steps |
| L2 0 ohm, C14 1.5 pF, C13 DNP | -4.86 dB @2402 | 2465 MHz, -9.4 dB | 21.8 + 0.5j | CONV, 56,446 steps |
| M1: C13 1.2 pF / L2 3 nH / C14 1.5 pF (not stock) | -6.53 dB @2402 | 2535 MHz, -14.6 dB | 49.3 - 41.5j | CONV, 50,531 steps |

W conclusion: with the parts actually on hand, the baseline 0 ohm link
with C13/C14 unpopulated is the best worst-case match. The only tied-ish
stock alternative is 2.4 nH + both 1.5 pF, which is 0.4 dB worse in
worst-case and much shallower at the band edge. The ideal-pi calibration
is only a local model around the fitted point: it predicts the M1 and
2.4 nH/1.5/1.5 builds reasonably, but fails badly for the 0 ohm + C14 and
stacked-C14 builds (predicted -8.4 and -11.4 dB vs measured -4.9 and
-6.3 dB). Do not use the surrogate alone to change stock values; the
converged runs above are the evidence.

### U

| U build (stock parts only) | Worst @35 ohm | Dip | Z2440 | Status |
|---|---|---|---|---|
| Stock C13 1.5 pF / C14 1.5 pF / L2 2.4 nH | -1.60 dB @2480 | 2297 MHz, -20.8 dB | 10.2 + 38.7j | CONV, 83,905 steps |
| L2 2.4 nH + C13 1.5 pF, C14 DNP | -2.05 dB @2480 | 2272 MHz, -12.9 dB | 5.6 + 6.6j | CONV, 91,344 steps |
| L2 2.4 nH only, C13/C14 DNP | -3.86 dB @2402 | 2561 MHz, -8.5 dB | 82.8 - 60.9j | CONV, 109,682 steps |
| **Bare antenna (0 ohm link, C13/C14 DNP)** | **-5.32 dB @2402** | 2468 MHz, -5.5 dB | 81.4 - 49.1j | CONV, 155,008 steps (260k cap) |

The U antenna itself is much better matched than the stock pi network:
the 1.5 pF shunts pull the U antenna resonance down to ~2300 MHz and
leave the 2402-2480 MHz band at -1.6 dB worst. C13-only is still only
-2.05 dB; L2 = 2.4 nH alone is -3.86 dB. The converged bare-bridge run
remains -5.32 dB worst, so the best buildable stock U option is the
bare antenna with a 0 ohm link at L2 and C13/C14 DNP. Note that at the
U feed reference (35 ohm) the bare antenna is still only roughly -5.4 dB
across the band, so neither board is strongly matched from stock parts.

### Rev U trim + series 1.5 pF investigation

Re-arranging the stock parts without changing the U copper was also
screened. The swapped high-pass T (C13 = 2.4 nH shunt, L2 = 1.5 pF
series, C14 = 2.4 nH shunt) gave only -0.81 dB worst @35 ohm
(Z2440 = 7.7 + 34.3j) in a 26k-step hooded sheet pilot, far from the
ideal-circuit estimate. It is not recommended.

The useful lever is the open stub of the AE1/BottomIFA antenna. Trimming
the far end of that stub lowers the antenna resistance toward the U
reference and, combined with a single 1.5 pF 0402 C0G capacitor in
**series at the L2 footprint** (C13/C14 DNP), cancels the remaining
inductive reactance across 2402-2480 MHz. The trim is the only copper
change: in `candidates/U-y330.kicad_pcb` the BottomIFA `fp_rect` on
F.Cu changes from `(start 11.54 2.26)` to `(start 11.54 3.30)` (the
other edge stays at `end 12.04 4.65`), shortening the stub by 1.04 mm.
The copper rectangle spans board x = 118.99-119.49 mm, y =
107.61-110.0 mm; the trim removes the far-end portion at y =
107.61-108.65 mm.

Hooded sheet-geometry zref2 pilots (26k steps, energy -16 to -18 dB;
screening only, not converged) for the series-1.5-pF build were:

| Stub trim (start y in footprint) | Z2440 | Worst @35 ohm | Worst @50 ohm | Status |
|---|---|---|---|---|
| `y318` (0.92 mm) | 44.1 + 9.7j | -12.22 dB @2480 | -10.00 dB @2402 | pilot |
| `y320`-`y330` (same raster mask) | 40.6 + 11.2j | -12.07 dB @2402 | -9.04 dB @2402 | pilot |
| `y340` (1.14 mm) | 34.1 + 12.7j | -10.31 dB @2402 | -7.48 dB @2402 | pilot |
| `y350`-`y360` (same raster mask) | 31.2 + 13.0j | -9.53 dB @2402 | -6.83 dB @2402 | pilot |
| `y390` (1.64 mm) | 22.1 + 12.0j | -7.00 dB @2402 | -4.91 dB @2402 | pilot |
| `y415` (1.89 mm) | 18.8 + 10.9j | -6.08 dB @2402 | -4.25 dB @2402 | pilot |

Because the 0.10 mm in-plane raster quantises the stub edge, adjacent
trim values can map to the same copper cells (`y320`-`y330` and
`y350`-`y360` did). Two adjacent distinct masks, `y330` and `y318`, were
then run to the -50 dB energy criterion on both the zref2 comparison mesh
and the zref3 spatial-reference mesh:

| Build (L2 = 1.5 pF series, C13/C14 DNP) | Mesh | Worst @35 ohm | Worst @50 ohm | Dip (35 ohm) | Z2440 | Status |
|---|---|---|---|---|---|---|
| **`y330` trim 1.04 mm** | zref2 | **-10.88 dB @2402** | -8.10 dB @2402 | 2447 MHz, -14.1 dB | 39.4 + 14.4j | CONV, 136,151 steps |
| **`y330` trim 1.04 mm** | zref3 | **-10.51 dB @2480** | -9.94 dB @2402 | 2429 MHz, -14.0 dB | 48.0 + 11.3j | CONV, 126,636 steps |
| `y318` trim 0.92 mm | zref2 | -11.23 dB @2480 | -8.96 dB @2402 | 2438 MHz, -14.1 dB | 43.7 + 13.3j | CONV, 134,248 steps |
| `y318` trim 0.92 mm | zref3 | -9.69 dB @2480 | -11.11 dB @2402 | 2421 MHz, -14.0 dB | 52.5 + 8.4j | CONV, 129,404 steps |

Both spatial meshes confirm roughly -10 dB worst-case at the official
U 35 ohm reference. `y330` is the more consistent choice on that metric
(-10.88 dB zref2, -10.51 dB zref3); `y318` is the alternate that trades
about 0.8 dB at 35 ohm on zref3 for a better raw 50 ohm match there.
The two trims are adjacent raster masks 0.12 mm apart, so as-fabricated
trim tolerance of about +/-0.1 mm spans roughly the -9.7 to -11.2 dB
range at 35 ohm. Note that for the earlier `y330` zref2 run truncated at
110k steps, the worst @35 ohm was -10.90 dB at energy -42.9 dB; the
260k-cap converged result is -10.88 dB, so the convergence shift was
small but the -50 dB criterion is still required.

Recommended U build: `candidates/U-y330.kicad_pcb` (or the equivalent
1.04 mm stub trim on the AE1/BottomIFA copper) with **L2 = 1.5 pF 0402
C0G in series, C13 = DNP, C14 = DNP**. This uses only one stock 0402
1.5 pF capacitor per board (none of the 2.4 nH or 0603 parts). Bench VNA
validation of the assembled prototype is still required.

### Plots and tables

- `plots/W_stock_z2.png`, `stock_w_current.csv`
- `plots/W_bare_hood_mesh.png`, `plots/W_matched_hood_off.png`
- `plots/U_stock_z2.png`, `stock_u_current.csv`
- `plots/U_trim_z2_35.png`, `plots/U_trim_z3_35.png`,
  `plots/U_trim_z3_50.png`, `u_trim_current.csv`
- Archived plots in `../FullEM/` are historic and must not be used for
  design decisions.

### Final stock BOM recommendation

- **Rev W:** L2 = 0 ohm link, C13 = DNP, C14 = DNP. Worst -8.08 dB at
  50 ohm; equivalent to baseline. Keep 2.4 nH and 1.5 pF available for
  bench tuning but do not fit them initially. (The only close stock
  alternative is 2.4 nH + 1.5 pF at both shunts, worst -8.50 dB but with
  a much shallower band-edge dip.)
- **Rev U:** use `candidates/U-y330.kicad_pcb` (trim the AE1/BottomIFA
  open stub 1.04 mm as described above), L2 = 1.5 pF 0402 C0G in series
  (stock part), C13 = DNP, C14 = DNP. Worst -10.88 dB @35 ohm on zref2
  and -10.51 dB @35 ohm on zref3 (converged -50 dB); raw 50 ohm worst is
  -8.10 dB (zref2) and -9.94 dB (zref3). The `y318` trim is the alternate
  if a better raw 50 ohm balance is preferred. Without the antenna trim,
  the original U board with stock parts tops out at -5.32 dB @35 ohm
  (bare bridge); the original 1.5 pF/2.4 nH/1.5 pF network is -1.60 dB.

### Limitations

- Spatial mesh convergence is incomplete: W bare zref2 is 33.5 + 15.4j /
  -8.08 dB and zref3 is 40.0 + 17.1j / -9.37 dB. The original stock U
  comparisons are zref2; the new trim runs were checked on both zref2
  and zref3.
- The 0.10 mm in-plane mesh quantises the trimmed stub edge. Trims
  `y320`-`y330` and `y350`-`y360` mapped to identical copper cells, and
  the recommended `y330` and alternate `y318` are adjacent masks 0.12 mm
  apart. Expect roughly the -9.7 to -11.2 dB worst-case spread at 35 ohm
  for +/-0.1 mm trim tolerance.
- Real 0402 1.5 pF capacitor parasitics (ESL/ESR), solder fillets, and
  component tolerance are not included; the model uses an ideal lumped
  capacitor. The series capacitor is doing the reactance cancellation,
  so bench VNA trimming may need small capacitor/trim adjustment.
- Play/orientation, battery/body loading, housing assembly tolerances and
  radiation efficiency are not included.
- Prototype VNA measurement is required; no production sign-off.
