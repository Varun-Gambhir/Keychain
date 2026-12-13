# Keychain Rev F • rounded rectangular prototype

Use Keychain.kicad_pro in this directory. The PCB has a 35.4 × 33.5 mm OLED on the front, carrier PCB in the middle, SuperMini on its rear and battery behind the SuperMini. All dimensions are in mm. Renderings show a proposed stack. No enclosure, screws, wires or adhesive are included in the STEP model.

![Keychain assembly](Keychain-stack.png)

[KiCad project](Keychain.kicad_pro) · [Schematic](Keychain-schematic.pdf) · [STEP assembly](Keychain-assembly.step) · [Gerbers and drills](Keychain-RevF-Gerbers.zip)

**Prototype hardware.** Check the SuperMini pinout and power rails before fabrication. Remove JP1 before connecting USB.

## Slim build

Order Keychain-RevF-Gerbers.zip as 1.2 mm FR4, two layers. The board measures 36.8 × 35 mm. The keyring attaches to the outer case. The slim assembly relies on these physical changes in addition to PCB thickness.

- A1 uses 0.60 mm square cut pins on 2.54 mm pitch and a 0.50 mm insulating spacer. Modeled pin length 3.65 mm including 1.60 mm from the carrier rear toward the display and 2.05 mm toward the module. Fit and trim before fitting the cell. Verify the module underside clears the carrier, its solder joints and the USB plug.
- J1 uses 5.55 mm long 0.64 mm square pins. Maintain 2.00 mm between boards using insulated supports. Measure your OLED rear components before ordering spacers.
- JP1 uses 0.64 mm square posts at 2.54 mm pitch. The model assumes 4.05 mm projection rearward, 1.60 mm toward the display and a removable 4.45 mm tall shunt sitting 0.25 mm above the board. Verify actual shunt height, retention and engagement. Leave access for removing it before USB. See https://suddendocs.samtec.com/catalog_english/snm.pdf for low-profile options.
- The rear cell spans X 4–29 and Y 7–27 in the front-view coordinates below. Its wire end points toward BT1. Allow strain relief and keep leads away from JP1. The 26 × 21.6 × 0.30 insulating plate must be rigid and supported by the enclosure independently of the USB shell, buttons and components. Plate Z −4.455 to −4.155. Check the gap to the rear switches. Increase depth for actual tolerances, cell expansion and connector clearance. Never clamp the pouch or let it load the buttons. The battery overlaps the antenna and charging circuitry in projection. Verify wireless range and charging temperatures in the case before use.
- Attach an insulated copper foil electrode inside the case. Solder a short insulated lead from the foil to the single TOUCH hole E1. Keep the lead away from USB, power and I2C traces. Test sensitivity in the assembled enclosure. Reserve a separate access opening for the RUN jumper. The actual OLED underside must clear all solder joints at 2 mm spacing. Check the display module, antenna, USB plug, battery protection board, switches and leads in a physical mockup. Increase spacers where necessary.
- Custom short pins, shunt and insulating sheet are dimensional models. No automatic power switching was added. Use Rev F fabrication files for the external electrode.

## Case reference

View from the display side with USB down. The STEP origin is the top-left of the nominal 35.4 × 35 body, excluding side margins. Table X goes right, Y goes down. Negate Y for CAD coordinates in Keychain-assembly.step.

| Feature | X | Y | Hole diameter |
|---|---:|---:|---:|
| H1 upper left | 2.50 | 3.25 | 3 |
| H2 upper right | 32.90 | 3.25 | 3 |
| H3 lower right | 32.90 | 31.75 | 3 |
| OLED PCB center | 17.70 | 17.50 | |
| Active pixel area center | 17.70 | 15.45 | |
| E1 TOUCH hole, projected from front | 10.20 | 4.40 | 1 |

- Board extents X −0.70 to 36.10 and Y 0 to 35. USB projects to Y 36.54. Assembly Z −11.555 to 5.835. Add printing tolerance and plug clearance. Total modeled height is 17.39 excluding the case.
- Use three insulated supports with small M2 hardware as a starting point. Align to the three 3 mm through holes. The fourth OLED hole is unused because it overlaps A1. Keep bosses clear of solder and use insulating washers. Allow 2.0 mm from carrier front to display PCB underside in this model. Avoid clamping the cell. Check screw head clearance and ring movement with a mockup.
- J1 runs left to right at Y 2.75, X 13.89, 16.43, 18.97, 21.51. GND, 3V3, SCL GPIO9, SDA GPIO8. Use short 2.54 mm pitch pins suitable for this gap. Assumes OLED pull-ups. Check boot operation. Active area 29.42 × 14.70. The module PCB is centered on the main body, excluding ears. The glass and active area have different centers.
- The battery envelope is 20 × 25 × 7. Check the actual protection board, leads, solder tails and rear OLED components. Allow extra room for insulation and expansion. Increase the spacer and pin lengths if needed. Do not put a pouch against sharp pins. Test antenna range and touch sensitivity with the complete stack.

## Electrical checks before fabrication

- A1 follows the original wiring guide. With the component side of the SuperMini facing you and its USB at the top, 5V must be upper left, GND below and 3V3 next. Other variants differ. Confirm the actual pin labels, USB VBUS on 5V and reverse-current behavior of the module regulator under external 3V3. Do not assemble if incompatible.
- U3 TTP223-BA6 is momentary active low on GPIO3. E1 connects directly to U3 pin 3. The radio antenna remains on A1.
- BT1 positive is marked +. Use a protected single-cell 4.2 V LiPo rated for the charging current. No onboard battery protection or cell temperature sensing. JP1 must be removed before attaching USB for charging or programming. Disconnect USB before fitting JP1 for battery operation.
- U1 TP4056 ESOP8 with grounded exposed pad. Match package drawing to footprint. R1 10k 1% sets approximately 130 mA. C1–C4 and C6 are 10 µF 10 V X5R or X7R, C5 is 100 nF. All passives are 0805. U2 AP2112K-3.3 SOT23-5 may drop out as the battery discharges. Check for brownouts during radio bursts.
- ERC and DRC check connectivity and geometry only. Custom symbols use passive pins. Validate voltage rails and charge termination on the bench before enclosing.

## Model sources

- SuperMini.stp by Ulf Hille via https://github.com/mrtnvgr/KiCad_ESP32-C3-SuperMini and https://grabcad.com/library/esp32c3-supermini-1 . Mechanical reference only. Check rights before redistribution.
- Passive and IC package models from the installed KiCad 10 3D library. https://www.kicad.org/libraries/license/ . The U1 model represents a similar HSOP-8 package. Check the actual exposed pad.
- OLED-Front.step was modeled from the supplied RAM Electronics drawing in models/OLED-reference.jpg. Glass thickness, rear hardware and pin lengths are estimates. LP702025.step is a dimensional model from the supplied approximate cell measurements. Neither is vendor-verified.
