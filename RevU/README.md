# Keychain Rev U · ESP32-H2FH4S

**Engineering prototype · production sign-off held.** Open this folder’s Keychain.kicad_pro in KiCad 10. The parent project is an earlier board. Use only the matching revision for the stencil, drill files, Gerbers, BOM, STEP and firmware. See [programming](Programming.md) and the validation report in the combined package.

## Assembly

- Two layers, 36.8 × 41 mm outline, 1.2 mm finished thickness, 35 µm copper. Maintain the RF keepout on both sides. Confirm the board house can reproduce 0.15 mm spacing and traces, 0.25 mm via drills, and filled, copper-capped exposed-pad vias. Ask for its actual dielectric stack. Check whether these features are included in the quote.
- RevU-BOM.csv lists the population. The placement CSV also includes test, DNP and through-hole coordinates. Use the back paste layer from Stencil-RevU for reflow. Check pin 1 and orientation before applying heat. The exposed pads require solder below the package. Install the screen, battery and plastic hardware after reflow.
- Every 10 kΩ part uses 0805. Reserve the 1% parts for R1. R3 and R4 are 5.1 kΩ 0603. The switch is the BZCN TSC017A07026A with the plunger facing right from the display side.
- J1 pins 1–4 are GND, 3V3, SCL, SDA. Check the actual 1.3 inch OLED. Begin at 100 kHz and measure pull-ups, rise time and supply voltage before trying 400 kHz.
- J2 is USB-C power only. BT1 pad 1 is battery positive and pad 2 is ground. Use a protected 1S cell rated for 4.2 V charging. The 20 × 20 × 5 mm model specifies size only. Confirm cell and protection circuit current ratings, polarity, charge termination and temperature using a battery simulator before installing a cell.
- U2 is AP2111H-3.3TRG1. Pin 1 is ground, 2 and the tab are REG, and 3 is SYS. JP1 links REG to 3V3. Removing the shunt leaves the upstream regulator and charger connected. The regulator can fall out of regulation near the bottom of discharge. Measure the actual cutoff and sleep current.
- U1 is TP4056, R1 is 10 kΩ. Verify the exact charger variant and programmed current. D2 is PESD5V0S1BB in SOD-523 across VBUS. Confirm switchover on USB insertion and removal.
- Use the new RevU-with-button.step with both aligned hood STLs. Keep the 0.30 mm insulating plate independently supported. Allow for cell expansion, insulation, wiring, solder tails and button return. Keep metal and wires clear of the lower PCB antenna. Print four spacers. Dry-fit before powering the assembly.

## Controller and RF

U4 uses a 4 × 4 mm QFN32, 0.4 mm pitch and 2.8 mm exposed land. The STEP uses the closest available KiCad 4 × 4 mm QFN32 envelope with a 2.9 mm exposed pad. Use the PCB copper and stencil for actual assembly. Pins 1 and 2, 9, 18–20, 27, 30 and 31 are on 3V3. Pin 18 VBAT is a regulated supply input. Never connect the LiPo directly to it.

C7 and C8 are your 15 pF C0G 0603 parts. Their nominal series load is 7.5 pF before stray capacitance. Check crystal offset against the ±10 ppm target and verify cold starts and wake cycles. L1 is TDK MHQ1005P22NGT000, 22 nH in 0402. L2 is Murata LQG15HS2N4S02D, 2.4 nH in 0402. C13 and C14 are 1.5 pF C0G 0402. These values and 0402 matching parts deviate from the reference starting layout and need measurements. The UART uses no series resistor.

[Espressif hardware guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32h2/schematic-checklist.html)

The common PCB antenna has its open end shortened by 0.69 mm for the modeled plastic shell. Verify on the real assembly. A high return loss in the antenna-only model does not establish radiated efficiency or compliance. Check harmonics, matching and BLE packet loss with the actual cell, OLED and key ring.

## References

[AP2111](https://datasheet.octopart.com/AP2111H-3.3TRG1-Diodes-Inc.-datasheet-182385052.pdf) · [YXC 32 MHz crystal](https://xonstorage.z8.web.core.windows.net/pdf/yangxing_xl7el89cki111ylc32m_apr22_xonlink.pdf) · [KiCad library attribution](https://www.kicad.org/libraries/license/) · [Pocket Case 4](https://github.com/gabbarX/Pocket_Keychain_Case_4)
