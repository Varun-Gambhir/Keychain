# Rev L • antenna verification

AE1 uses a 1.35 mm feed-to-short center spacing, reduced from 2.10 mm. The short leg and its ground via moved 0.75 mm toward the feed. The open leg is 0.36 mm shorter, increasing nominal clearance to the ground edge to 0.42 mm. All dimensions are in the exported copper. Keep the Rev L drill data paired with its Gerbers.

![Input reflection](comparison.png)

The shaded span covers 2400–2483.5 MHz. Lower S11 means less reflected power at the modeled antenna port. The final column is the least favorable value in the band. Values use 1 MHz sweep samples with interpolation at half MHz.

| Revision and mesh | Grid | Minimum MHz | Minimum dB | 2442 MHz dB | Worst in band dB |
|---|---|---:|---:|---:|---:|
| K · fine | 147x91x29 | 2231 | -8.8 | -2.4 | -1.8 |
| L · medium | 101x71x27 | 2424 | -25.4 | -18.0 | -9.0 |
| L · fine | 142x91x29 | 2442 | -27.8 | -27.8 | -11.7 |
| L · finest | 172x106x31 | 2450 | -28.9 | -24.3 | -10.2 |

## Interpretation

The two finest Rev L meshes meet the −10 dB design goal across the band. The finest has only about 0.17 dB of margin at 2400 MHz. The medium mesh misses the upper edge. The minimum shifts from 2424 to 2442 to 2450 MHz, so the band limits remain uncertain. The trend supports prototyping Rev L. It does not establish production performance.

## Model limits

Native arm64 openEMS, 3D FDTD, 50 Ω lumped port at AE1. Input geometry uses 12 rectangles from the corresponding front Gerber. The model approximates ground pours as stepped sheets and selected shorts. K uses a 35.41 mm ground edge for the local tip relief and L uses 35.50 mm. Both use 1.11 mm FR4 with assumed dielectric constant 4.3, loss tangent 0.02 at 2.45 GHz and simplified conducting USB, battery and OLED shapes. The complete RF feed, matching parts, enclosure, cable, user and other routing are excluded. No radiation pattern, range, efficiency or gain is claimed. The solver reported a small time step on fine meshes and reached the energy stopping threshold in every reported run.

## Reproduction

From this RF folder use the installed arm64 openEMS Python environment. Run the following on a working copy. The tip adjustment is zero because L.gtl already includes the trim. The 0.75 setting aligns the via and mesh to the shifted short. The script reads the dimensions of the copper directly from L.gtl.

```sh
python simulation.py dense
python check.py final-fine 0 0.75
python check.py final-dense 0 0.75
python check.py final-ultra 0 0.75
```

## Prototype checks

Use a calibrated VNA at the antenna reference plane with the radio isolated. Measure both with and without the assembled case, then repeat with the battery, key ring and USB cable in their use positions. Check matching at the radio separately and tune C13/L2/C14 on hardware. Verify Wi-Fi and BLE performance on the assembled unit before ordering in quantity.
