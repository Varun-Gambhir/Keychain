# Pocket keychain case - print and assembly notes

Built around `Keychain-assembly.step` (PCB 36.8 x 41 mm, 1.3" OLED module, LP502020 cell, USB-C).
Assembled size: 52.7 x 53.2 x 22.5 mm (with ears, pocket and paws; the strap lug adds 8.5 mm on the left).
All STLs are in millimetres and already turned to their print orientation.

## Parts (FDM, 0.4 mm nozzle, 0.2 mm layers or finer)

| File | Qty | Colour | How it sits on the bed | Supports |
|---|---|---|---|---|
| Hood_Front.stl | 1 | brown | rim down, face up | yes, inside only |
| Hood_Back.stl | 1 | brown | flat back down | only under the two ear halves (optional) |
| Pocket_Front.stl | 1 | tan | lip edge down, use a brim | inside, under the closed end |
| Pocket_Back.stl | 1 | tan | lip edge down, use a brim | inside, under the closed end |
| Paw_L.stl, Paw_R.stl | 1 each | cream | flat back down | no |
| Visor.stl | 1 | black | front face down on a smooth plate | no |
| Button.stl | 1 | orange | flange down | no |
| Spacer_x4.stl | 4 | any | flat | no |

## Hardware

- 4 x M2 x 10 mm self-tapping (thread-forming) pan-head screws, head diameter 4 mm or less.
  Length matters: 8 mm will not reach the thread, 12 mm bottoms out.
- Cyanoacrylate or similar glue for the visor, pocket halves and paws.

## Assembly

1. Glue Visor into the recess on Hood_Front. Glue Pocket_Front onto the lower half of Hood_Front
   (push it up until it seats), then glue the paws into the two notches.
2. Glue Pocket_Back onto Hood_Back the same way; its two holes line up with the lower screw holes.
3. Slide a spacer between the main PCB and the OLED module at each corner hole
   (the two lower ones matter most; the header holds the top edge).
4. Lay Hood_Back flat. Lower the board in, battery side down, between the locating ribs onto the four posts.
5. Drop the orange Button into its half-slot on the right side.
6. Close Hood_Front over it, flip, and drive the four screws from the back. Stop when snug:
   each screw has about 2.5 mm of thread in plastic.

## Things to know

- The orange button is decorative. The STEP file has no switch at the board edge, only jumper JP1.
- The USB-C port sits 3.75 mm behind the bottom surface. The 14 x 8 mm opening accepts plugs with an
  overmould up to about 13 x 7 mm; bulkier cable ends will not seat.
- The visor is a black frame with an open window (30 x 15.3 mm) over the OLED active area.
  A 36 x 19.2 mm piece of 1 mm smoked acrylic with 5.6 mm corner radii can replace it.
- JP1 is only reachable with the case open.
- Fit was checked against the STEP geometry. Real parts vary (solder joints, battery leads,
  the exact OLED module), so dry-fit before gluing.

To change a dimension, edit the `P` table at the top of `pocket_case_build.py` and run it in Blender's
Scripting tab on an empty scene (it is also stored inside the .blend).
