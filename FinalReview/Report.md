# Keychain PCB Final Review — Rev U (ESP32-H2FH4S) & Rev W (CH592F)

**Date:** 26 December 2026  
**Scope:** fixed-BOM design integrity, fabrication/data reproducibility, full-board and antenna-only EM, SI/DC simulations, and open-source toolchain audit. **No component values or design files were modified.**

**Workspace:** `FinalReview/` (scripts + `plots/` + `reports/`). Root `Keychain.kicad_pcb` / `.kicad_sch` are byte-identical to Rev W.

---

## 1. Verdict at a glance

| Question | Rev U · ESP32-H2FH4S | Rev W · CH592F |
|---|---|---|
| **Overall disposition** | **HOLD / NOT FOR PRODUCTION** | **BEST CANDIDATE — PROTOTYPE ONLY, HOLD PRODUCTION** |
| Fabrication & data integrity | **GOOD** — 12/12 checks pass, fresh exports reproducible | **GOOD** — 12/12 checks pass; stencil omission exactly verified |
| RF / antenna match (full-board EM) | **BAD** — misses 35 Ω target badly | **MIXED / BORDERLINE** — coarse mesh passes −10 dB screen, 0.16 mm mesh fails it |
| SI (I²C / UART) | **CAUTION** — I²C fine at 100 kHz; UART unclamped overshoot | **CAUTION** — same I²C behaviour; slightly higher UART overshoot |
| Power delivery (3V3 drop / rail stress) | **WEAKER** — 35.6 mV MCU-pin DC drop; 2.986 V at 350 mA stress | **BETTER** — 9.9 mV MCU-pin drop; 3.049 V at 350 mA stress; 3.6× lower path R |
| Documentation | Clean except root README | Rev W docs consistent; **root README updated to Rev W** |

**Bottom line:** **No production release for either board.** **Rev W at 1.2 mm is the clearly better design**: stronger power delivery, clean and reproducible manufacturing data, consistent BOM/placement/schematic, and a full-board coarse-mesh result of −11.12 dB worst BLE reflection. But Rev W's 0.16 mm mesh run gives **−9.12 dB at 2480 MHz** (crossing the −10 dB screening target) with only **0.423 dB** truncation sensitivity, so RF must be verified on a physical assembly before production. **Rev U is not viable at the fixed BOM**: across 1.0/1.2/1.6 mm it only reaches **−2.29 to −2.91 dB** worst BLE return loss against its 35 Ω chip-side target.

> **Documentation note:** the root `README.md` was stale Rev T text at the start of this review (32 MHz 10 pF crystal, `RevT-Full-BOM.csv`, 20 × 20 × 5 mm cell). It has been updated to the consistent Rev W description (YSX321SL 32 MHz 12 pF crystal, `RevW-BOM.csv`, APL502030 20 × 30 × 5 mm cell); the audit now passes 30/30 checks with no warnings.

---

## 2. Scope, inputs and toolchain

| Item | Rev U | Rev W |
|---|---|---|
| Controller | ESP32-H2FH4S | CH592F |
| Board | 36.8 × 41.0 mm, 2-layer, 1.2 mm finished | 36.8 × 41.0 mm, 2-layer, 1.2 mm finished |
| BOM | `RevU/RevU-BOM.csv` — 49 populated refs | `RevW/RevW-BOM.csv` — 37 populated + 2 DNP refs |
| Input fingerprints | `88c2aae28d7c24c7…` PCB, `a9f0adb6d4f42b38…` schematic | `170857a3143fdb60…` PCB (= root), `3a422f34b12720bf…` schematic (= root) |
| RF parts | L1 22 nH, L2 2.4 nH, C7/C8 15 pF, C13/C14 1.5 pF, XL7EL89CKI 2016 | L2 0 Ω, C13/C14 DNP, Y1 YSX321SL 32 MHz 12 pF (16 pF bank trial documented) |

Open-source toolchain used (all checks rerun in this review):

- **KiCad 10.0.8** CLI — fresh DRC/ERC, board statistics, Gerber/drill/paste export, 3D renders, ZIP reproduction.
- **openEMS** + Python **3.12.14** (`numpy 2.5.5`, `scipy 1.18.1`, `matplotlib 3.11.2`, `shapely 2.2.0`, `sexpdata 1.0.2`, `gerbonara 1.6.3`) — full-board and antenna-only FDTD cases, Gerber antenna polygon extraction, geometry maps.
- **ngspice-47** — 294 transient cases per board (I²C 60, UART 162, rail stress 72), plus 25 µm-cell DC copper sheet solve.

Full hashes, check logs and tool versions are in `reports/audit-UW.txt` / `reports/audit-UW.json`.

---

## 3. EM results

### 3.1 Full-board openEMS — input reflection at the RF pin

![Full-board EM](plots/em_fullboard.png)

Data: `reports/em-fullboard-summary.csv` (50 Ω port; W referenced to 50 Ω, U referenced to its 35 Ω chip-side target; 1–3.9 GHz sweep; FR-4 εr 4.3, hood εr 2.8; APL502030 cell, USB and switch envelopes included).

| Board | Thickness / mesh | Local dip | Dip depth | 2402 MHz | 2440 MHz | 2480 MHz | **Worst BLE** | R / X at 2440 MHz |
|---|---|---:|---:|---:|---:|---:|---|---|
| W | 1.0 mm / 0.20 mm | 2509 MHz | −31.07 dB | −5.94 dB | −8.84 dB | −15.58 dB | **−5.94 dB @ 2402** | 97.9 / +25.5 Ω |
| W | **1.2 mm / 0.20 mm** | **2448 MHz** | **−26.77 dB** | **−11.12 dB** | **−23.42 dB** | **−13.48 dB** | **−11.12 dB @ 2402** | **56.2 / +3.6 Ω** |
| W | 1.6 mm / 0.20 mm | 2357 MHz | −20.45 dB | −9.28 dB | −5.07 dB | −2.98 dB | −2.98 dB @ 2480 | 21.5 / +33.5 Ω |
| W | **1.2 mm / 0.16 mm fine** | 2431 MHz | −17.84 dB | −12.71 dB | −16.95 dB | **−9.12 dB** | **−9.12 dB @ 2480** | 46.9 / +13.6 Ω |
| U | 1.0 mm / 0.20 mm | 2307 MHz | −10.14 dB | −5.16 dB | −3.79 dB | −2.91 dB | **−2.91 dB @ 2480** | 16.7 / −36.7 Ω |
| U | 1.2 mm / 0.20 mm | 2255 MHz | −9.30 dB | −3.42 dB | −2.76 dB | −2.32 dB | **−2.32 dB @ 2480** | 8.5 / −25.3 Ω |
| U | 1.6 mm / 0.20 mm | 2646 MHz | −14.37 dB | −2.31 dB | −2.54 dB | −2.58 dB | **−2.29 dB @ 2409** | 5.5 / −9.6 Ω |

**Good / bad evidence:**

- **Rev W 1.2 mm is the best configuration**, but the conclusion depends on mesh resolution: coarse 0.20 mm gives −11.12 dB worst BLE (passes the −10 dB screening line), while fine 0.16 mm gives **−9.12 dB at 2480 MHz** (misses by 0.88 dB) and moves the dip from 2448 to 2431 MHz. Thickness is strongly sensitive (1.0 mm −5.94 dB; 1.6 mm −2.98 dB), consistent with a resonant printed IFA.
- **Rev U fails decisively**: worst BLE reflection stays between **−2.29 and −2.91 dB** at all three thicknesses with the 35 Ω reference — far from a match. Real part at 2440 MHz is only 5.5–16.7 Ω with negative reactance.
- **Reproducibility rerun (`W1.2hood-check`)** completed fresh end-to-end: 2448 MHz dip, −26.76 dB depth, worst BLE **−11.121 dB vs −11.123 dB** original; max |ΔS11| over 1–3.9 GHz = **0.0124 dB** (mean 0.0011 dB). Simulation is deterministic.
- **Caveats (also in `FullEM/results.md`):** the −10 dB line is a screening target, not radiated efficiency or regulatory compliance. Only W 1.0 and 1.2 mm coarse runs reached the −50 dB energy criterion; five other runs stopped at 52,000 steps (fine W stopped at −30.75 dB, with up to 0.423 dB worst-BLE sensitivity to dropping the last 20% of port traces and 0.907 Ω impedance change). Unused copper primitive warnings (13 for U, 20–30 for W), ideal components, simplified dielectric/hood, and no feed-network/ground-return uncertainty remain. See `FullEM/stability.csv`.

### 3.2 Antenna-only screening

![Antenna-only EM](plots/em_antenna_only.png)

| Case (same 12-rectangle radiator + shell) | Resonance | Worst BLE | Peak depth |
|---|---:|---:|---:|
| Original in shell | 2302 MHz | −2.97 dB | −31.38 dB |
| 0.80 mm trim | 2451 MHz | −12.32 dB | −43.97 dB |
| Final dense | 2430 MHz | −12.06 dB | −44.91 dB |
| Final ultra | 2434 MHz | −12.74 dB | −49.87 dB |
| Dk 4.0 | 2468 MHz | −10.09 dB | −40.67 dB |
| Dk 4.6 | 2372 MHz | −6.26 dB | −27.93 dB |

This supports the 0.69 mm open-end trim and flags dielectric sensitivity (Dk 4.6 fails). It is **not** a full-board or gain/efficiency result; source-data table is `reports/em-antenna-summary.csv`.

---

## 4. Board visualizations and layout

### 4.1 KiCad 3D renders

| Rev U · top | Rev U · bottom |
|---|---|
| ![Rev U top](plots/3d/RevU_top.png) | ![Rev U bottom](plots/3d/RevU_bottom.png) |
| **Rev W · top** | **Rev W · bottom** |
| ![Rev W top](plots/3d/RevW_top.png) | ![Rev W bottom](plots/3d/RevW_bottom.png) |

### 4.2 Copper layer maps and printed IFA detail

![Board maps](plots/board_maps.png)

![Antenna zoom](plots/antenna_zoom.png)

- Both boards share the same 12-rectangle front-copper printed inverted-F antenna and bottom-side copper keepout; the feed/ground via is AE1 pad 2 at (117.90, 105.35) mm, and the open end is shortened 0.69 mm vs Rev T.
- Rev W simplifies the RF path to `L2 = 0R` with C13/C14 unpopulated; Rev U carries the populated matching network (`L1 22nH`, `L2 2.4nH`, C7/C8 15 pF, C13/C14 1.5 pF).
- Rev W removes the large wide 3V3 trunk on the front seen on Rev U (Rev U 3V3 105.1 mm / 16 vias vs Rev W 57.9 mm / 6 vias), reducing path resistance from 276 mΩ to 78 mΩ.

### 4.3 Board statistics and critical-net copper

| Property | Rev U | Rev W |
|---|---:|---:|
| Outline / thickness / layers | 36.8 × 41.0 mm / 1.2 mm / 2 | same |
| Vias / SMD pads / TH pads | 89 / 139 / 19 | 75 / 115 / 19 |
| Minimum clearance / track width | 0.1562 mm / 0.15 mm | 0.1614 mm / 0.16 mm |
| Via drill / mounting holes / slots | 0.25 mm / 4 × 3 mm NPTH / 4 × 0.6×1.2 mm | same |
| Plot drill records | 108 PTH + 4 NPTH | 94 PTH + 4 NPTH |
| Footprints / schematic symbols | 53 / 49 | 43 / 39 |

| Net | Rev U · length / vias / R | Rev W · length / vias / R |
|---|---|---|
| 3V3 | **105.14 mm / 16 / 276.4 mΩ** | **57.90 mm / 6 / 77.5 mΩ** |
| GND | 13.53 mm / 54 / 113.4 mΩ | 14.63 mm / 55 / 117.6 mΩ |
| ANT | 31.71 mm / 1 / 32.2 mΩ | 31.71 mm / 1 / 32.2 mΩ |
| RF | 2.15 mm / 0 / 4.1 mΩ | 2.23 mm / 0 / 5.0 mΩ |
| SDA | 18.91 mm / 0 / 58.3 mΩ | 19.40 mm / 2 / 62.8 mΩ |
| SCL | 24.91 mm / 0 / 76.7 mΩ | 19.62 mm / 0 / 60.5 mΩ |
| TX | 8.16 mm / 0 / 25.2 mΩ | 11.13 mm / 0 / 34.3 mΩ |
| RX | 8.43 mm / 0 / 26.0 mΩ | 10.81 mm / 0 / 33.3 mΩ |
| KEY | 50.56 mm / 4 / 161.8 mΩ | 47.58 mm / 0 / 146.6 mΩ |
| VBUS | 44.38 mm / 6 / 68.9 mΩ | 44.38 mm / 6 / 68.9 mΩ |
| XT / XN | 3.22 / 4.70 mm | 5.51 / 4.87 mm |

(All lengths/via counts/series resistance: `si/U-copper.csv`, `si/W-copper.csv`. W also has RST 8.98 mm, VINTA 1.76 mm and VDC 11.42 mm.)

---

## 5. SI and power integrity

![SI and DC drop](plots/si_margins.png)

Data: `si/U-*.csv`, `si/W-*.csv`, `si/dc-drop.json`, summary `reports/si-summary.json`. 294 ngspice transient cases per board plus a 25 µm-cell DC copper sheet solve.

| Metric (worst corner) | Rev U | Rev W | Assessment |
|---|---|---|---|
| I²C 30–70% rise, 10 kΩ, 65 pF external | 622.1 ns | 623.1 ns | **Exceeds 400 kHz 300 ns limit**; passes 100 kHz 1000 ns limit |
| I²C 30–70% rise, 10 kΩ, 100 pF / 150 pF | 918.7 / 1342.3 ns | 919.7 / 1343.3 ns | 100 kHz OK to ≈100 pF; fails at 150 pF |
| I²C 30–70% rise, 3.2 kΩ, 65 pF | 199.0 ns | 199.4 ns | Meets 400 kHz, but pull-ups are fixed 10 kΩ in BOM |
| UART unclamped peak, 0.5 ns edge (all corners) | **4.39 V** | **4.62 V** | Exceeds 3.6 V screen; trough −1.07 / −1.30 V |
| UART unclamped peak, 2.0 ns / 6.0 ns edge | 3.50 / 3.36 V | 3.61 / 3.39 V | 2 ns borderline; 6 ns under screen |
| Rail lowest voltage @ 50 / 120 / 250 / 350 mA | 3.255 / 3.192 / 3.076 / **2.986 V** | 3.264 / 3.214 / 3.121 / **3.049 V** | U dips below 3.0 V screen at 350 mA; W stays ≥3.05 V |
| DC copper drop at MCU 3V3 pin (300 mA total) | **35.64 mV** | **9.94 mV** | W **3.6× better** |
| DC copper drop at OLED connector J1 (50 mA) | 13.18 mV | 2.80 mV | W 4.7× better |

**Interpretation:**

- **I²C:** Both boards are essentially identical electrically. With the fixed 10 kΩ pull-ups, 100 kHz operation is comfortable up to roughly 100 pF external load; 400 kHz needs much lower capacitance (~25 pF or less) unless pull-ups are lowered. Rev W's README already says to start at 100 kHz and measure pull-ups/rise time; this is consistent with the model. Rev W's SCL is 5.3 mm shorter, SDA about equal.
- **UART:** Unclamped line simulations show fast-driver overshoot above the 3.6 V screen (W slightly worse due to 2.7–3.0 mm longer TX/RX traces). The model excludes IC ESD/clamp diodes, so this is a **bench-verification flag, not a proven failure**. At a 6 ns edge the response is safely inside the screen; confirm actual slew/drive and probe TX/RX with the real firmware.
- **Power:** Rev W's shorter/less-via'd 3V3 copper and single-pin MCU feed give a large DC-drop improvement and keep the rail above 3.0 V under the 350 mA stress assumption. Rev U's 3V3 path is weak. These stress assumptions (load step, source impedance, decoupling) require measurement with the real firmware/battery.

---

## 6. Integrity, fabrication data and open-source checks

**Result: 30/30 automated checks pass; 0 warnings.** Full log: `reports/audit-UW.txt` (machine-readable `reports/audit-UW.json`).

### What passed

- **Fresh KiCad DRC/ERC** for both boards: 0 DRC violations, 0 unconnected pads, 0 footprint errors, 0 ERC errors/warnings (`reports/drc-RevU.txt`, `drc-RevW.txt`, `erc-RevU.txt`, `erc-RevW.txt`).
  - KiCad still **ignored** checks: footprints without courtyard, track endpoints not centered on vias, tuning-profile track geometries, footprint/symbol filter mismatches, component-type/pad mismatches, single global labels and four-way junction warnings. Clean DRC/ERC is therefore not proof of schematic intent; the audit below covers those gaps.
- **Mechanical anchors:** all 10 placements (J1, J2, J3, H1–H4, SW1, BT1, JP1) match `Validation/mechanical-anchors.json`.
- **Pin order / connectivity:** connector, regulator, crystal and protection pin orders verified for J1, J3, BT1, SW1, Y1, D2, U2. U4 pin map verified: 21 connected pads on Rev U ESP32-H2FH4S (3V3 on 1,2,9,18,19,20,27,30,31; RF 32; XT/XN 29/28 via L1 etc.), 16 connected pads on Rev W CH592F (3V3 5; VDC 3,4,22; RX/TX 6/7; XT/XN 19/18; RF 21; KEY/SDA/SCL 23/24/25; RST 16; BOOT 17; VINTA 20).
- **Placement CSV:** every row matches PCB value, package, position, rotation and side; AOI/mechanical-only AE1 + H1–H4 are intentionally excluded. 48 entries for U, 38 for W.
- **Schematic ↔ PCB:** all 49 U and 39 W schematic symbols match PCB values and footprints; PCB-only items are only the four mechanical holes. C13/C14 DNP and L2 0R are consistent across schematic, PCB and placement.
- **BOM:** U = 26 rows / 49 populated refs; W = 24 rows / 37 populated + 2 DNP refs. Known intentional exclusions: AE1, J3, TP1–TP4 (plus non-PCB `case` and `plate`). All 10 kΩ parts are 0805; R1 is 10 kΩ 1%; R3/R4 are 5.1 kΩ 1% 0603; Rev W Y1 is consistently `YSX321SL 32MHz 12pF` in README, BOM, schematic and PCB.
- **Via-in/under-pad containment:** exactly 5 drilled via hits on each board — AE1 pad 2 plus four under the U4 exposed pad.
- **Gerber ZIPs:** all 10 members byte-identical to the `Gerbers-Rev*` folders; drill record counts U 108 PTH + 4 NPTH, W 94 PTH + 4 NPTH. Fresh KiCad export from the PCB matches archived Gerbers and drill files modulo creation timestamps.
- **Rev W stencil:** ZIP matches `Stencil-RevW/`; `B_Paste` equals a fresh KiCad export with **exactly the four C13/C14 thermal-pad flashes removed** (confirmed against a fresh export). This matches README/BOM/placement DNP intent.
- **Root project identity:** root `Keychain.kicad_pcb`, `Keychain.kicad_sch`, `RevW-BOM.csv`, `RevW-placement.csv`, stencil ZIP are byte-identical to Rev W; root Gerber ZIP differs only in KiCad creation timestamps. Root project is Rev W, not Rev T.

### Root README resolved

The root `README.md` previously carried **Rev T** text (32 MHz 10 pF crystal, `RevT-Full-BOM.csv`, 20 × 20 × 5 mm cell). It now documents **Rev W** consistently with `RevW/README.md`, `RevW-BOM.csv`, schematic, PCB, placement and stencil (YSX321SL 32 MHz 12 pF crystal, `RevW-BOM.csv`, APL502030 20 × 30 × 5 mm cell). The audit's documentation check now passes.

---

## 7. Findings and required actions

### Blocking / high-priority

1. **Rev U — RF matching failure (BLOCKER for production).** Fixed-BOM board cannot reach the 35 Ω chip-side target; worst BLE reflection −2.29…−2.91 dB across thicknesses. Keep on HOLD. Do not build a batch; if pursued, it needs a new layout/matching iteration (outside this fixed-BOM review).
2. **Rev W — RF evidence borderline and thickness-sensitive (HIGH).** Coarse mesh (−11.12 dB worst) crosses −10 dB but fine mesh (−9.12 dB at 2480 MHz) does not; only 1.0/1.2 mm coarse runs reached the −50 dB energy criterion and truncation sensitivity is up to 0.423 dB. Build/measure a **1.2 mm physical prototype** with the real protected cell, OLED, shell and key ring; measure input impedance/return loss and BLE packet performance before any production release.
### Verification items (not proven failures)

3. **UART overshoot (MEDIUM).** Unclamped 0.5 ns-edge peaks reach 4.62 V (W) / 4.39 V (U), exceeding the 3.6 V screen; IC clamps are excluded. Probe TX/RX on the real board and confirm firmware drive strength/edge rate.
4. **Power margins (MEDIUM).** Rev U's 3V3 DC drop (35.6 mV at 300 mA) and 2.986 V rail stress at 350 mA are weak; Rev W (9.9 mV, 3.049 V) is clearly better. Confirm actual peak TX/charge currents and battery-source impedance on hardware.
5. **I²C at 400 kHz (LOW/known).** Fixed 10 kΩ pull-ups give ~0.62 µs rise at 65 pF (limit 300 ns), so 400 kHz is not achievable with typical display capacitance; 100 kHz is fine to ~100 pF. Follow Rev W README: start at 100 kHz, measure rise time and pull-ups; do not assume 400 kHz.
6. **EM model limits (KNOWN).** Ideal components, simplified FR-4/hood, unused-copper warnings, finite stop times and no radiation efficiency/regulatory prediction. The archived `FullEM/results.md` already holds production sign-off.

### Clear positives

- Rev W fabrication package is clean, complete and reproducible from source with open-source tools; the custom DNP stencil omission is exact.
- Rev W power delivery is substantially stronger than Rev U (3.6× lower MCU-pin drop; 3.6× lower 3V3 path resistance; better rail stress margin).
- Schematic, BOM, placement, PCB and stencil are consistent for Rev W; Rev U is also internally consistent for fabrication (12/12 checks).
- Antenna geometry/keepout and feed location are shared and verified; Rev W's 1.2 mm coarse/fine results bracket the −10 dB target and are reproducible (0.012 dB rerun delta), giving a well-defined bench experiment rather than an unmodeled guess.

---

## 8. Reproducibility and deliverables

All scripts are in `FinalReview/`; outputs are in `FinalReview/plots/` and `FinalReview/reports/`. Source design files were not modified.

| Script | Purpose |
|---|---|
| `si_sweep.py` | ngspice I²C/UART/rail sweeps for U/W (`si/*.csv`, `.cir`) |
| `dc_drop.py` | 3V3 DC copper sheet solve (`si/dc-drop.json`) |
| `si_plots.py` | SI/DC figure and `reports/si-summary.json` |
| `em_plots.py` | Full-board and antenna-only EM figures + CSV summaries |
| `map.py` | Board layer maps, antenna zoom, Gerber radiator extraction |
| `audit_uw.py` | 29-check integrity/fabrication/BOM/stencil/root audit |

Key command lines:

```bash
# from repository root; openEMS Python is /Users/varungambhir/Documents/KiCad/openEMS/env/bin/python
python FinalReview/si_sweep.py U W
python FinalReview/dc_drop.py U W
python FinalReview/si_plots.py
python FinalReview/em_plots.py
python FinalReview/map.py
python FinalReview/audit_uw.py
# full-board openEMS reproducibility run (from FullEM/):
sh run.sh W1.2hood-check
```

Artifacts:

- `plots/em_fullboard.png`, `plots/em_antenna_only.png`
- `plots/board_maps.png`, `plots/antenna_zoom.png`
- `plots/3d/Rev{U,W}_{top,bottom}.png`
- `plots/si_margins.png`
- `reports/em-fullboard-summary.csv`, `reports/em-antenna-summary.csv`, `reports/si-summary.json`
- `reports/drc-Rev{U,W}.txt`, `reports/erc-Rev{U,W}.txt`, `reports/stats-Rev{U,W}.json`
- `reports/audit-UW.txt`, `reports/audit-UW.json`
- `Report.md`, `Report.html` (self-contained)
