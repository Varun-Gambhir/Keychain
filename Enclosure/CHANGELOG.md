# Kitty enclosure versions

Each folder is self-contained: STEP + STL for Front Shell, Back Cover, JP1 Plug, the combined Kitty_Enclosure.step, and the CadQuery script that generates them.

## v3.5-RevJ (current) - solid, seamless shells
- Back cover is solid everywhere outside the board footprint (only the board/battery space and the foil slot stay hollow): no free-standing dome wall or lip fins, no voids behind the ears.
- Ears fuse straight into the head in both shells (no trim seam / hairline disconnect at the ear roots).
- Front shell side: straight wall to Z 2.2 then a true quarter-ellipse into the face (removes the S-curve near the shell joint).
- 47.0 x 59.4 x 20.0 mm. Checks: one solid per part, no interference with Rev J STEP, 1 mm cell-swelling room, min dome wall 1.87 mm, fault analyzer clean.

## v3.4-RevJ - FDM-friendly ears and cleaner internals
- Ear bowls softened for FDM: bowl leaves the surface tangentially (rolled lip, no knife edge), rims 0.8 mm (inner/base), 1.0 mm (outer), 1.1 mm (tip); max depth 3.6 mm. Ear tips rounder and sturdier.
- Ear shape now a smooth analytic taper (no loft overshoot): ears stay within the body width and never stand proud of the face or back; anything protruding where the ear meets the head is trimmed so the joint is flush.
- Alignment lip on the back cover no longer free-standing: the wall is filled solid from the outside in to the lip (Z -3.6 .. -1).
- Foil slot: inside the head it is now a straight duct into the cavity (no slivers/odd ridges near the H1 post).
- 47.0 x 59.4 x 20.0 mm. Checks: one solid per part, no interference with Rev J STEP, 1 mm cell-swelling room, min dome wall 1.87 mm, fault analyzer clean.

## v3.3-RevJ
- Inner-ear bowls rebuilt to follow each ear's own outline: rim 0.35 mm on the inner edge, tip and base (where the ear meets the head), widening to 0.55 mm along the outer edge. The bowl curves from the rim straight down to a 4.6 mm-deep floor.
- Everything else as v3.2 (key ring through H2 top-right, whiskers, smooth domed back, dark orange). 47.0 x 59.3 x 20.1 mm.
- Checks: no interference with Rev J STEP, 1 mm cell-swelling room, min dome wall 1.87 mm, fault analyzer clean.

## v3.2-RevJ
- Key ring moved to mounting hole H2 (top-right as seen from the display): the keychain now hangs display-up, away from the touch ear and the bottom-right antenna. Bore 2.4 mm, chamfered 0.6/0.7 mm. M2 screws go in H1, H3 (nylon - next to the antenna) and H4.
- Touch dimple on the back of the display-left ear removed (the foil senses anywhere on that ear's back).
- Ear bowls now ramp in above the head line instead of starting at the junction (depth up to 4.0 mm).
- Same size: 47.0 x 59.3 x 20.1 mm. Checks: no interference with Rev J STEP, 1 mm cell-swelling room, min dome wall 1.87 mm, fault analyzer clean.

## v3.1-RevJ — two parts, dark-orange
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
