# RF results with APL502030

**Keep Rev W at 1.2 mm for a prototype. Hold the Rev U batch for matching verification.** The results are approximate full-board input reflection. PCB thickness alone did not get Rev U close to the 35 Ω chip-side target across BLE. Retain the purchased parts pending a physical tuning test.

| Finished PCB | W worst BLE | U worst BLE |
|---|---:|---:|
| 1.0 mm | −5.94 dB | −2.91 dB |
| 1.2 mm | −11.12 dB | −2.32 dB |
| 1.6 mm | −2.98 dB | −2.29 dB |

On the 0.20 mm grid the W low-frequency dip moves from 2509 to 2448 to 2357 MHz as thickness increases. On the 0.16 mm grid the 1.2 mm dip moves to 2431 MHz and worst BLE changes to −9.12 dB at 2480 MHz. This crosses the −10 dB screening threshold. A physical sample is needed. No production sign-off.

Only the W 1.0 and 1.2 mm standard runs met the −50 dB energy criterion. Five runs stopped at 52,000 steps. Removing the last 20% of the port traces changes worst pointwise BLE reflection by up to 0.423 dB across the seven tests. This checks time truncation only. The mesh, unused copper primitive warnings, ideal components and simplified surroundings remain sources of uncertainty. See stability.csv and README.md.

Use the actual fabrication stack and a calibrated fixture to verify matching. Fit the screen, battery and closed shell for the final check. For U, measure the matching network separately and check the chip-side impedance and harmonic rejection using [Espressif’s procedure](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32h2/schematic-checklist.html#rf-tuning) before committing a batch.
