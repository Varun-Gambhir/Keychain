# Kitty enclosure versions

Each folder is self-contained: STEP + STL for Front Shell, Back Cover, JP1 Plug, the combined Kitty_Enclosure.step, and the CadQuery script that generates them.

## v3.1-RevJ (current) — two parts, dark-orange
- Overall size: 47.0 (W) x 59.3 (H, ear tip to chin) x 20.1 (D) mm. Body without ears ~49 mm tall.
- Whiskers: three engraved grooves each side under the display (0.75 wide, 0.45 deep), clear of the H4 key-ring bore.
- JP1 access port and plug removed (two printed parts: Front_Shell, Back_Cover).
- Back dome now curves all the way to the crown (no flat cap).
- Colour: dark orange (RGB 204,107,36) in STEP/renders/Onshape.
- Checks: no interference with Rev J Keychain-assembly.step, 1 mm cell-swelling room, min dome wall 1.87 mm, fault analyzer clean.

## v3-RevJ — for Keychain Rev J (36.8 x 41 mm, 4 holes, PCB antenna bottom-right)
- Head stretched to the 41 mm board; slim 20 x 20 x 5 mm cell -> back ~2 mm thinner (outer Z -12.7 .. +7.7).
- Key ring now runs straight through mounting hole H4 (bottom-left as seen from the display), through case + OLED + carrier, chamfered both sides. H1-H3 keep M2 screws (use a NYLON screw at H3 - it sits next to the PCB antenna).
- Deepest ear bowls yet (up to 4.3 mm, 0.9 mm rim), longer, slightly pointier ears widened toward the centre, thick at the face, tapering to the tip.
- Touch foil slot under the back skin of the display-left ear (E1 side), dimple marks the spot. Display-right ear is empty (no metal near the bottom-right antenna either).
- USB-C (USB4105, flush at Y -41, Z -1.74): full plug-overmold opening 12.6 x 6.8.
- Four printed posts support the insulating plate (underside Z -2.655) outside the cell; corner locators retain the cell; 1 mm swelling room under the cell.
- Checks: no interference with Keychain-assembly.step (Rev J), 1 mm cell-bulge clearance, min dome wall 1.9 mm, all solids pass the OCC fault analyzer.

## v2-RevF — domed back, tapered fluffy ears, rim-to-rim ear bowls, foil slot, corner key-ring hole (Rev F board). In Onshape "Kitty Keychain Enclosure (Rev F)".
## v1-RevF — first draft: flat back, lanyard tab between ears, whiskers.
