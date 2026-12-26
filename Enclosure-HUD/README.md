# HUD keychain enclosure: v1.0 for Rev P

A tech-styled case for the Rev P board: a glowing visor frame around the OLED, a tick scale on a raised brow, angled chin vents with a light bar, and guards on either side of the wake button. It has no ears.

Assembled size: **51.0 × 50.9 × 18.9 mm** (X × Y × Z), including the button cap.

## Files (`v1.0-RevP/`)

| File | Print in | Orientation | Notes |
|---|---|---|---|
| HUD_Front_Shell | graphite / black | face up, as modelled | tree supports inside the cavity only |
| HUD_Back_Cover | graphite / black | flat back down, as modelled | no supports |
| HUD_Light_Frame | translucent blue PETG (or glow PETG) | flat side down | press-fit or glue into the pocket around the window |
| HUD_Light_Bar | same as the frame | flat side down | press-fit or glue into the chin slot |
| Button-N cap | same as the frame | see main README | **unchanged** `Print/Button-N-print.stl` from the Rev P build |

`HUD_Enclosure.step` holds all four parts in assembly position, in the same coordinates as `RevP-with-button.step`. `hud_v1.0.py` is the CadQuery source.

## Hardware

- 4 × M2 × 14 pan-head screws, driven from the back into the bosses on the front shell. Use **nylon at H3** (bottom right), next to the PCB antenna.
- A small steel cable loop or lanyard through the top-left eyelet (2.7 mm bore through the whole case), plus a split ring.

## Fit (checked in CAD against RevP-with-button.step)

- No overlap with any Rev P part. The cell has 1.0 mm of swell room under it.
- The wake button uses the existing Button-N cap. The cap pocket and slot are split at Z −1 like the Pocket Case 4 shell. The flange stop face is at X 40.25, and the stem leaves the case at X 42.7.
- The cap has a clear path through the full 0.55 mm of travel. At rest it doesn't touch the shells. If it floats outward, the flange stops against the wall.
- Thinnest wall: 1.6 mm (the front face over the display).
- The touch IC and foil are gone in Rev P, so there is no foil slot.

Tick scale and back text: they're engraved 0.45 mm deep. Fill them with blue paint or a paint pen if you want them to read like the render.

## Blender (`blender/`)

`HUD_Keychain_v1.0.blend` has three cameras (HeroCam, BackCam, ButtonCam), Cycles on Metal and AgX colour. The OLED shows a packed HUD face image. Renders are in `renders/`.
