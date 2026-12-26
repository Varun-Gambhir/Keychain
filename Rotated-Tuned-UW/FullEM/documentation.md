# Rotated U and W · antenna tuning

The two KiCad projects remain independent. Each has its own BottomIFA footprint in Keychain.pretty. Do not share that footprint between revisions. The openEMS input is the saved KiCad board including ground fill. KiCad 10 DRC with schematic parity is in each drc.txt.

## What changed

- U shortens the open tip by 1.00 mm. The footprint-local start Y of the last 0.5 mm wide copper rectangle moves from 1.26 to 2.26 mm. Retain C13 and C14 at 1.5 pF, L2 at 2.4 nH.
- W removes the 2.89 mm upturned extension above the final horizontal run. The shorting strip, pad and ground via move 0.20 mm toward the feed, reducing center spacing from 1.35 to 1.15 mm. Keep C13 and C14 unpopulated and L2 at 0 Ω.
- Rev U includes a 0.8 × 0.38 mm rear copper-pour exclusion between the L2 pads to keep a ground sliver out of the lumped inductor path. Its 0.20 mm model XML was checked byte-for-byte against the solved version. No change to the rotated ICs, crystal circuits, header, USB-C placement, 7.55 mm front feeds, board outlines or schematics. The 20 × 30 × 5 mm conducting battery envelope is included on both. U retains its inherited smaller battery representation in KiCad 3D. Use the larger cell for fit checks.
- The plot in antennas.png shows the changed copper. The matching network was held fixed throughout the openEMS sweeps. No new component purchases are assumed.

## Screening sequence

| Run suffix | U change from original rotated board | W change from original rotated board |
|---|---|---|
| pilot16 | 1.60 mm trim | 1.60 mm trim |
| pilotB | 1.40 mm trim | 2.80 mm trim |
| pilotC | 1.00 mm trim | Flatten tip, horizontal end X 11.90 mm |
| pilotD | No run | Flatten tip, end X 11.70 mm and move short 0.20 mm |
| No suffix | Selected U | Selected W, end X 12.04 mm |
| fine | Selected U on 0.16 mm grid | Selected W on 0.16 mm grid |

Pilot runs truncate at 26,000 steps. Use them for screening only. The reference is the prior extended run on the unchanged rotated board using the 0.20 mm mesh. Screening CSVs are in screening. All plots report impedance-based reflection at the IC, using the prior 35 Ω reference for U and 50 Ω for W. Individual raw s11.csv files use 50 Ω on both. Worst means least negative among 79 samples at 1 MHz intervals including 2402 and 2480 MHz. Dip search covers 2000–2799 MHz.

## Model limitations

Both grids sample the same board, but individual copper edges, component endpoints and the port snap to grid nodes. Inspect audit.txt for the RF path, feed via, short contact and port gap. The grid guard preserves isolation around the feed and allows contact at the relocated short. Ideal matching elements, lossless metal, a simplified hood, shielding envelopes, rectangular FR4 and omitted small details limit absolute accuracy. Unused copper warnings remain. A time convergence test does not establish spatial convergence.

No antenna simulation here establishes radiation efficiency, interference immunity or compliance. Before a production run verify stackup and build tolerances, measure input reflection with a calibrated fixture on the assembled prototype, and check BLE performance with the OLED, battery, housing and key ring fitted. Do not reuse the previous Gerbers or stencils.

## Reproduce from FullEM on the simulation Mac

Run on a copy to retain the saved sweeps. sh run.sh U1.2hood and sh run.sh W1.2hood read the boards from the sibling RevU and RevW directories. Append fine to each case for 0.16 mm sampling. Redirect stdout and stderr to the matching case name plus .log. Use the KiCad/openEMS environment's Python for audit.py, antenna.py, stability.py and report.py. The baseline CSVs are archived inputs.
