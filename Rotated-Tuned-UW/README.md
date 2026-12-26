# Rotated U and W · antenna tuning candidates

**Prototype investigation only. Hold fabrication.** Open RevU/Keychain.kicad_pro or RevW/Keychain.kicad_pro in KiCad 10. Both retain the rotated controller, crystal separation and 7.55 mm feed. The only revised board features are the printed antenna, W shorting via and U local ground-pour clearance under L2.

[Geometry changes](FullEM/antennas.png) · [Sweep comparison](FullEM/comparison.png) · [Numbers](FullEM/comparison.csv) · [Run diagnostics](FullEM/stability.csv) · [Method](FullEM/documentation.md)

| Worst BLE reflection | Old rotated at 0.20 mm | Tuned at 0.20 mm | Tuned at 0.16 mm |
|---|---:|---:|---:|
| U, 35 Ω reference | −2.64 dB | −11.44 dB | −0.60 dB |
| W, 50 Ω reference | −1.30 dB | −10.47 dB | −6.83 dB |

On the original mesh the designs improve at all 79 samples. The finer results do not confirm a −10 dB match. The old rotated boards have no equivalent fine sweep here, so comparisons of the change itself are limited to the 0.20 mm mesh.

**U** is especially uncertain. The dip moves from 2449 to 2184 MHz. The fine solve reached 110,000 steps before the −50 dB energy criterion. A ground sliver between the inductor pads overlapped the initial fine-grid component model. A copper-pour clearance removed it, but the disagreement persisted. A separate experiment with an altered 3.3 V path and extra stitching was also unsuccessful and is excluded from the selected project. Before tuning components, validate the port, matching-element contacts and local ground connections on a geometry-aligned mesh and compare with measurements.

**W** is the better candidate for a physical tuning sample. Both solves reached the energy criterion. The dip moves from 2431 to 2375 MHz. The fine model misses the upper band. Verify assembled impedance before choosing a production trim. No efficiency or range measurement has been made.
