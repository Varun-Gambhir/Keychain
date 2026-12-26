# Keychain U and W · straight-feed engineering variants

Open each Keychain.kicad_pro in KiCad 10. See compare.svg for front copper and rear.png for the component side. The rear view reverses left and right. Coordinates in mm are in the KiCad board frame.

| Item | Original | Revised |
|---|---|---|
| J2 USB-C center | 110, 108.6 | 128.6, 108.6 |
| AE1 feed | 119.25, 105.35 | 104.05, 105.35 |
| RF via | 103.525, 87.75 | 104.05, 87.75 |
| Front /ANT length | 29.254 | 17.600 |
| Back /ANT to L2 excluding C14 tap | 2.115 | 1.590 |

The front feed is a single 0.56 mm segment. The chip-side network remains on the back with one RF layer transition. The original antenna shape, board outline, mounting holes, stack thickness and component values remain unchanged. Both ground pours have been recut around the relocated antenna. Ground stitching, CC resistors, ESD diode and VBUS routing have been updated. J2 is power-only.

## Hold for validation

- KiCad 10 zones refilled and schematic parity checked. See drc.txt for results and inherited ignored checks. No new rules or exclusions added. DRC does not validate RF impedance.
- Back ground directly under the feed is interrupted near the crystal and power routing on U, especially before Y 92.63. W has interruptions around Y 90.05–91.55 and 93.80–95.40. Review coupling and ground return in a full-board EM model. Do not reuse prior RF results. The old Rev U matching concern remains open.
- Validate matching and radiated performance with the battery, display, hardware and enclosure fitted. Check with USB disconnected and connected. No EM or bench results for these variants yet.
- Move the enclosure port opening 18.6 mm toward increasing board X. Verify plug and screw clearance and keep metal clear of AE1. Old hoods, panels, placement files, stencils and Gerbers are incompatible. No fabrication release or enclosure changes included.
