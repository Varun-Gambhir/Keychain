# Keychain · rotated MCU engineering samples

**Hold fabrication.** Both layouts clear the crystal and pass KiCad checks. Both miss the project's −10 dB BLE matching target in openEMS. Keep the original Rev W as the stronger RF baseline. Retune each variant separately before selecting a layout for hardware.

[RF layout](RF-overlay.png) · [Comparison graph](FullEM/comparison.png) · [Data](FullEM/comparison.csv) · [Time sensitivity](FullEM/stability.csv)

Open RevU/Keychain.kicad_pro or RevW/Keychain.kicad_pro in KiCad 10. These are independent project copies. Each contains the original schematic, local library, revised board, placement.csv, drc.txt, compare.svg and rear.png. Rear renders hide the display, insulator and battery to expose components. The bottom view mirrors the board frame.

## Placement

KiCad X and Y in mm. Both MCUs remain on the rear. U4 rotates +90° relative to each original. Matching components, crystal and local passives rotate with it.

| Item | U | W |
|---|---|---|
| MCU center and orientation | 108.85, 91.35 at 0° | 108.65, 91.35 at −90° |
| Crystal center | 110.80, 96.86 | 111.35, 96.85 |
| Projected front-feed edge clearance to crystal nets and Y1 pads | 1.260 mm | 1.863 mm |
| L2 center | 107.45, 95.73 | 107.45, 95.73 |
| Feed via | 107.45, 97.80 | 107.45, 97.80 |
| IFA feed | 107.45, 105.35 | 107.45, 105.35 |

The 0.56 mm front feed is 7.55 mm with no bends. These lengths exclude the via and rear matching network. The ground pour on B.Cu covers the feed centerline from Y 98.2005 through 105.35 after the via clearance. The distances above use projected copper geometry with rectangular pad approximations. They do not measure coupling. The orange overlay combines the front feed and rear RF network over rear copper, with the antenna radiator omitted.

J2 stays at X 128.60, Y 108.60, on the right in board coordinates. This retains the 18.60 mm shift from the original housing. J3 is now vertical at X 101.15, pin 1 at Y 94.50, with other pins toward decreasing Y. Update programming fixtures, port openings, antenna clearance and assembly drawings. Confirm access and battery fit with a physical mock-up. Older panels, drill files, stencils and production exports must not be reused.

## Simulation summary

Worst reflection in dB across 2402–2480 MHz. More negative is better. Original and prior straight-feed sweeps are archived comparisons. Rotated sweeps were run on the exact board hashes in FullEM/inputs.sha256.

| Board | Original 29.25 mm | Straight 17.60 mm | Rotated 7.55 mm | Rotated impedance at 2440 MHz |
|---|---:|---:|---:|---|
| U · 35 Ω | −2.32 | −0.60 | −2.64 | 17.78 − j31.40 Ω |
| W · 50 Ω | −11.12 | −4.57 | −1.29 | 76.28 + j189.90 Ω |

Neither rotated sample reaches −10 dB at any of the 79 points. The strongest W dip in the wider raw sweep occurs at 2177 MHz, outside the graph's 2200–2700 MHz display range. U's 35 Ω minimum in the displayed range occurs at 2220 MHz. The layouts change several variables together. These results cannot attribute the shift to trace length alone.

## Model and limitations

- 1.2 mm board, 1.11 mm plane spacing, FR4 relative permittivity 4.3, nominal loss tangent 0.02 at 2.45 GHz, 0.20 mm in-plane sampling, six Mur boundaries. No finer mesh solve. The W 0.16 mm audit is geometry only.
- Copper is rasterized from the two KiCad layers. The via and antenna short appear in the same sampled front conductor. The rotated port points along Y from exposed ground toward the RF pad. U uses ideal 1.5 pF, 2.4 nH and 1.5 pF matching components. W uses an ideal conducting link. Raw port S11 is 50 Ω. The comparison computes 20 log10 |(Z−R)/(Z+R)| using the project's board-specific references.
- Both runs stopped at 52,000 steps before the −50 dB energy target. Last reported energies were −42.51 and −41.30 dB for U and W. Discarding the last fifth of the time traces changed BLE reflection by at most 0.010 and 0.024 dB. There were 12 and 22 unused copper primitive warnings respectively. Trace truncation sensitivity does not test mesh convergence.
- The enclosure profile is an approximation shifted to the new antenna. Conducting envelopes represent the USB shell, OLED, switch and APL502030 cell. The inherited U KiCad 3D view still references LP502020. Use the modeled APL502030 dimensions when comparing hardware. Actual openings, passives, mask, wiring, hands, key ring and detailed material losses are not resolved. No mechanical fit, interference immunity, efficiency, range or compliance is established.
- Next validate the stack and mesh, recheck the network and antenna together, then measure assembled prototypes with a calibrated fixture before release.

## Reproduce on this Mac

Use a copy if preserving the raw results. From FullEM run the following.

```sh
P="$HOME/Documents/KiCad/openEMS/env/bin/python"
shasum -a 256 -c inputs.sha256
"$P" audit.py > audit.txt
sh run.sh U1.2hood > U1.2hood.log 2>&1
sh run.sh W1.2hood > W1.2hood.log 2>&1
"$P" stability.py
MPLCONFIGDIR="$TMPDIR" "$P" report.py
```
