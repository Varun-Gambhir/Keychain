# Rev N right-side button fit

Checked the KiCad assembly STEP and print-oriented Button-N STL against Enclosure2/STL/Hood_Front and Hood_Back. All dimensions are nominal millimetres. Origin at PCB centre on the back of the FR4, X right from the display, Y up and Z towards the OLED.

| Feature | X | Y | Z |
|---|---:|---:|---:|
| Plunger face centre | 20.850 | 5.050 | −2.335 |
| Printed contact pad centre | 21.030 | 5.050 | −2.335 |
| Outer shell button axis | — | 5.050 | −1.000 |

The pad offsets the outer axis by 1.335 towards the rear. A 2.5 square pad covers the 2.4 diameter tip with only 0.05 per edge when centred. Minor lateral play can cause partial contact. The unmodified decorative button leaves a 0.50 gap.

| Inward displacement | Minimum front gap | Minimum rear gap | PCB stop gap |
|---|---:|---:|---:|
| 0 | 0.150 | 0.150 | 0.550 |
| 0.18 first contact | 0.150 | 0.150 | 0.370 |
| 0.38 nominal click | 0.150 | 0.150 | 0.170 |
| 0.48 upper travel at nominal height | 0.150 | 0.150 | 0.070 |
| 0.55 stop | 0.150 | 0.150 | 0 |

Switch to front shell 3.257, to rear shell 2.118. The cap can float approximately 0.248 outward before the flange contacts the shell. The stop is a geometric limit. Switch overtravel to the stop has not been qualified.

## Prototype acceptance

The TSC017 drawing gives 0.20 ± 0.10 travel. Applying the general ±0.30 tolerance to H = 7 gives a possible 0.48 gap for a short part, requiring up to 0.78 inward travel from the modeled position. A long part may push the cap out by 0.12. These estimates exclude placement and print error.

Dry-fit the actual switch with the board secured and both halves closed. Verify free movement, open circuit at rest, closure before the stop and release after repeated presses. Adjust the printed pad to the measured sample if needed. Do not rely on the nominal clearance for batch production.

The 97 modeled solids showed no intersections with either hood half at nominal placement. PCB to rear shell minimum 0.100, PCB to front 0.354, OLED module to front 0.155, cell to rear 0.645. This excludes wires, solder fillets, screws and print distortions.
