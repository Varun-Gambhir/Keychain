# Keychain Rev G • ESP32-C3FH4 prototype

Open Keychain.kicad_pro in KiCad 10. The SuperMini version is archived in [RevF](RevF/). Use only the Rev G project for the bare IC. The PCB is routed, but has not been fabricated, tuned or bench tested.

[Full shopping list](RevG-Full-BOM.csv) · [Schematic](Keychain-schematic.pdf) · [STEP](Keychain-assembly.step) · [Prototype fabrication files](Keychain-RevG-Gerbers.zip)

**Antenna required.** U4 pin 1 feeds C13, L2 and C14, then J3. One external antenna serves Wi-Fi and Bluetooth. The [Molex 206994 series](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/206/206994/2069940100_sd.pdf) is a sourcing example. Verify connector, lead length and RF performance before ordering in quantity. The antenna and cable have no reserved case cavity in this release.

![Rear component placement before installing the battery](components.png)

## Parts and assembly

- U4 is the [Robu ESP32-C3FH4](https://robu.in/product/espressif-esp32-c3fh4-ic/) with 4 MB flash in the package. Do not substitute the unsuffixed ESP32-C3. SPI flash pins are reserved. Use a 5 × 5 mm QFN32 package with exposed ground pad. Review the stencil and use filled, capped vias at the exposed pad to avoid solder loss. Use reflow assembly and inspect the center pad.
- The 40 MHz crystal uses a 3225 four-pad footprint. Select 10 pF load and ±10 ppm accuracy. C7/C8 and L1 are initial values. Verify oscillator frequency and startup. C13, L2 and C14 form the 0201 RF matching network. Values require tuning on the assembled board.
- Connect a 50 ohm 2.4 GHz antenna with a matching U.FL plug to J3 before using the radio. Place the radiating element clear of the pouch, display and metal. The cable and antenna are additional parts omitted from the STEP file. Verify plug, cable bend and housing clearance.
- The carrier uses four copper layers at nominal 1.2 mm overall. Front signals and ground, In1 3V3, In2 GND, rear components and signals. Confirm the factory stack and adjust rear RF routing for 50 ohms and USB for 90 ohms differential before release. DRC does not certify either impedance. Minimum design clearance 0.15 mm. Through vias 0.50/0.25 mm. Check the plated slots and 0.65 mm locating holes for USB4105.
- Select X5R or X7R ceramics for bulk and bypass positions with sufficient effective capacitance at operating voltage. R1 programs the TP4056 for approximately 130 mA. Verify exposed pad dimensions against the chosen TP4056 supplier. No cell temperature monitoring or onboard cell protection. Use a protected 1S 400 mAh LiPo rated for 4.2 V charging and the programmed current. BT1 pin 1 is positive. Confirm polarity before connection.
- D1 and Q1 provide USB and battery source selection ahead of the AP2112K. JP1 now links the LDO output to the system rail. Fit a 2.54 mm low-profile shunt for normal running and USB flashing. Removing JP1 isolates the main rail but does not disconnect the charger. Before connecting a real cell, bench-test the rails, reset, reverse current and switchover with current-limited supplies. Verify charge termination, heat and low-battery radio brownouts.
- J2 is a GCT USB4105 USB-C port with 5.1k CC resistors, ESD protection and 22 ohm data resistors. GPIO18 is D− and GPIO19 is D+. Use a data cable. For forced ROM download, hold TP3 (BOOT) low to TP4 (GND), momentarily ground TP1 (EN) to TP2 (GND), then release BOOT. GPIO9 is also OLED SCL. GPIO8 must be high during download. Test with the OLED connected.
- J1 from the display side is GND, 3V3, SCL (9), SDA (8). E1 is the external insulated touch electrode lead to U3. GPIO3 remains active low. Firmware must configure low-level deep sleep wake. The schematic uses passive pin types. Check voltage and pin functions independently.
- RevG-BOM.csv lists PCB references. TP1–4 are copper test points. Add the antenna, JP1 shunt, touch foil and lead, display pins, mounting hardware and insulation separately. RevG-placement.csv is a KiCad export. Verify rotation, side and origin with the assembler. The stencil export is separate from the fabrication ZIP.

## Slim battery placement

The cell and insulating plate moved 1.80 mm closer to the board. The copper, holes and mounting locations are unchanged. STEP coordinates in mm follow the display-side view with USB down.

- Cell X 4 to 29, Y −27 to −7, Z −9.755 to −2.755. Plate Z −2.655 to −2.355. Provide independent supports and room for expansion. The 0.10 mm nominal cell-to-plate gap is not a swelling allowance.
- Use the revised models/Insulator.step. The USB-facing edge has a 10.8 mm wide by 0.60 mm deep relief from X 5.3 to 16.1. Nominal clearance to the USB shell is 0.40 mm for the plate and 0.60 mm for the cell. Verify with actual parts and account for dimensional variation.
- Check the mated U.FL cable, wire routing, battery protection board and thermal behavior before fixing the case depth. The enclosure files are unchanged. Recheck locator engagement and rear retention to prevent the battery moving in the extra space.

## Case

PCB 36.8 × 35 mm. Modeled height 15.59 mm excluding the enclosure. Same three mounting holes and display position as Rev F. Use the new Keychain-assembly.step to adjust the housing. The USB-C mouth is flush with the board at Y −35 mm, centered at X 10.70 and approximately Z −1.74 in STEP coordinates. Rev F used Z −3.14 and projected 1.54 mm. Recess the case for plug insertion. No changes were made to the original enclosure files. Maintain insulation, strain relief and allowance for battery swelling. Verify the physical OLED underside and USB shield tabs clear the 2 mm display gap.

## References

- [Espressif datasheet](https://documentation.espressif.com/esp32-c3_datasheet_en.pdf)
- [Hardware design checklist](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c3/schematic-checklist.html)
- [Power path reference AN1149](https://ww1.microchip.com/downloads/en/AppNotes/01149a.pdf)
- [KiCad library models and footprints](https://www.kicad.org/libraries/license/). Local pad geometry uses KiCad libraries and project footprints. OLED, jumper, insulating plate and cell are approximate fit models inherited from Rev F.
