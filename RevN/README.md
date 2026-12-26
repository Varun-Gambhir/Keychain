# Keychain Rev N • bottom-edge PCB antenna

Open Keychain.kicad_pro in KiCad 10. Use only the Rev N files in this build. This is a routed engineering prototype. The antenna, charging, thermal behavior and mechanical tolerances require physical testing.

![Display side](Keychain-board.png)

## Right-side wake button

Use the [Pocket Case 4](https://github.com/gabbarX/Pocket_Keychain_Case_4) shell at commit 7e8535d. The two shell halves are unchanged. The Print folder replaces the original decorative button. Print four spacers. Follow Original-case-notes.md for the other parts and screws.

Print Button-N-print.stl face down as supplied with supports under the flange. Remove supports and smooth the sliding surfaces. Install the wider internal stop toward the OLED and the offset pad toward the rear switch. Do not glue the cap. Dry-fit before closing. Confirm release, electrical continuity and click with a meter. If the cap binds, preloads the switch or hits the stop before the click, adjust the printed part before use.

SW1 is the [BZCN TSC017A07026A](https://datasheet.lcsc.com/datasheet/pdf/d51b4e46762609f1a495a97f9206d4b9.pdf), installed on the rear with its plunger facing right as seen from the OLED. Pins 1 and 3 go to ground and pin 2 to KEY. R11 pulls GPIO3 high. Pressing connects KEY to GND. Configure active-low GPIO3 deep-sleep wake and wait for release before sleeping. The touch IC and foil connection are removed. This button cannot restore power with JP1 open.

Relative to the board center, X points right from the display, Y up and Z towards the OLED from the rear PCB surface. Switch tip (20.85, 5.05, −2.335) mm. The internal pad is offset toward the rear to match this axis. The exterior remains centered at Y 5.05 and Z −1. The nominal gap is 0.18 mm. Switch travel is 0.20 ± 0.10 mm. Total nominal travel to click is 0.38 mm. The PCB stop is at 0.55 mm, leaving only 0.07 mm at maximum specified travel before other tolerances. The 7 mm switch dimension can vary by ±0.30 mm under the drawing’s general tolerance. Measure the sample and adjust the pad thickness before production. Check release and avoid forcing the switch into the stop. The cap may float outward.

JP1 moved 1.75 mm inward. The STEP model shows 0.33 mm switch to shunt clearance, 0.43 mm shunt to insulator and 1.28 mm lead to OLED clearance before solder. Keep solder joints low. Use only the revised insulating plate and Button-N cap. No changes to the shell halves.

RevN-with-button.step includes the button and electronics. Import Hood-Front-STEP-position.stl and Hood-Back-STEP-position.stl without recentering for fit review. The cap generator uses Python with NumPy and manifold3d and reads the original Enclosure2 STLs. The switch model is a simplified envelope from the BZCN drawing. Rev L antenna geometry is retained. RF performance has not been tested in this case.

- AE1 is a copper meandered inverted-F antenna on the display side to the right of USB-C. It uses a mirrored adaptation of [TI AN043](https://www.ti.com/lit/an/swra117d/swra117d.pdf). The grounded short leg is intentional. No purchased antenna, coax or additional matching capacitor C19 is used. Preserve the copper-free area beneath the radiator on all other layers. Keep metal, wiring and foil away from the bottom right.
- Prototype only. Verify the feed and USB impedances against the production stackup. The ground plane, feed, USB shell and housing differ from the antenna reference design. Check return loss and tune C13/L2/C14 on hardware. Test Wi-Fi, BLE and button wake with the case closed and the cable both inserted and removed.

## Mechanical reference

- Rounded PCB 36.8 × 41 mm. STEP X −0.7 to 36.1, Y −41 to 0, Z −7.755 to 5.835 mm. All four 3 mm nonplated holes match the display. USB-C is flush at X 10.7, Y −41. The modeled battery ends 7.47 mm before the connector along Y.
- BATTERY: protected one-cell 4.2 V charge LiPo with a nominal 20 × 20 × 5 mm envelope including protection. Capacity and lead exit are unconfirmed. The modeled bounds are X 6.5 to 26.5, Y −25.75 to −5.75, Z −7.755 to −2.755. Verify charge and discharge ratings and cell polarity before connection. Do not assume the previous 400 mAh rating. Check the TP4056 charge current before fitting R1. The original 10k value targets about 130 mA.
- Independently support the smooth corner-trimmed 26 × 21.6 × 0.30 mm insulating plate, Z −2.655 to −2.355. Use models/Insulator-N.step with the new 6 × 1.25 mm JP1 relief with 1.6 mm chamfers at all four corners. Leave room for expansion, wire routing and strain relief without compressing the cell. The corner guides alone do not capture it in depth. Verify printed fit, rear retention, OLED height, plastic wall thickness, switch clearances and case closure on a non-powered mock-up. The STEP does not include actual foil, wires, mounting hardware or adhesives.

## Parts and assembly

- U4 is the [Robu ESP32-C3FH4](https://robu.in/product/espressif-esp32-c3fh4-ic/) with 4 MB flash in the package. Do not substitute the unsuffixed ESP32-C3. SPI flash pins are reserved. Use a 5 × 5 mm QFN32 package with exposed ground pad. Review the stencil and use filled, capped vias at the exposed pad to avoid solder loss. Use reflow assembly and inspect the center pad.
- The 40 MHz crystal uses a 3225 four-pad footprint. Select 10 pF load and ±10 ppm accuracy. C7/C8 and L1 are initial values. Verify oscillator frequency and startup. C13, L2 and C14 form the 0201 RF matching network. Values require tuning on the assembled board.
- The two copper layers carry signals and ground pours. Front copper also distributes 3.3 V. Require 1.2 mm finished thickness. The job file assumes 35 µm copper on both sides and 1.11 mm FR4. Check the 0.25 mm via drill, 0.15 mm clearance, USB slots and exposed-pad via treatment with the fabricator.
- Impedance estimates use ideal uniform cross sections with continuous coplanar ground at 0.15 mm spacing and a solid opposite plane. The 0.56 mm front antenna feed estimates 50.5 Ω. The straight USB pair between the jack and ESD fanout uses 0.31 mm tracks and a 0.19 mm gap, estimated at 92.1 Ω differential. The model assumes FR4 dielectric constant 4.3 and 10 µm mask with dielectric constant 3.5. Run impedance.py with NumPy and SciPy to reproduce these estimates.
- Ground interruptions, the feed via, pad transitions, bends and narrow USB segments are outside this model. Review return paths under the ESP32, crystal and RF line against [Espressif layout guidance](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/pcb-layout-design.html). Confirm the actual stack and impedance with the fabricator. Bench-test USB enumeration, power under radio load and antenna matching before ordering a batch.
- Select X5R or X7R ceramics for bulk and bypass positions with sufficient effective capacitance at operating voltage. R1 programs the TP4056 for approximately 130 mA. Verify exposed pad dimensions against the chosen TP4056 supplier. No cell temperature monitoring or onboard cell protection. Use a protected 1S 20 × 20 × 5 mm LiPo rated for 4.2 V charging and the programmed current. BT1 pin 1 is positive. Confirm polarity before connection.
- D1 and Q1 provide USB and battery source selection ahead of the AP2112K. JP1 now links the LDO output to the system rail. Fit a 2.54 mm low-profile shunt for normal running and USB flashing. Removing JP1 isolates the main rail but does not disconnect the charger. Before connecting a real cell, bench-test the rails, reset, reverse current and switchover with current-limited supplies. Verify charge termination, heat and low-battery radio brownouts.
- J2 is a GCT USB4105 USB-C port with 5.1k CC resistors, ESD protection and 22 ohm data resistors. GPIO18 is D− and GPIO19 is D+. Use a data cable. For forced ROM download, hold TP3 (BOOT) low to TP4 (GND), momentarily ground TP1 (EN) to TP2 (GND), then release BOOT. GPIO9 is also OLED SCL. GPIO8 must be high during download. Test with the OLED connected.
- J1 from the display side is GND, 3V3, SCL (9), SDA (8). SW1 is the physical wake switch. GPIO3 remains active low. Firmware must configure low-level deep sleep wake. The schematic uses passive pin types. Check voltage and pin functions independently.
- RevN-BOM.csv lists PCB references. TP1–4 are copper test points. Add the JP1 shunt, display pins, mounting hardware and insulation separately. RevN-placement.csv is a KiCad export. Verify rotation, side and origin with the assembler. The stencil export is separate from the fabrication ZIP.


## References

- [Espressif datasheet](https://documentation.espressif.com/esp32-c3_datasheet_en.pdf)
- [Hardware design checklist](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html)
- [Power path reference AN1149](https://ww1.microchip.com/downloads/en/AppNotes/01149a.pdf)
- [KiCad library models and footprints](https://www.kicad.org/libraries/license/). Local pad geometry uses KiCad libraries and project footprints. OLED, jumper, insulating plate and cell are approximate fit models inherited from Rev F.
