# Keychain Rev W · CH592F

**Engineering prototype · production sign-off held.** Open `Keychain.kicad_pro` in KiCad 10. The root design files are identical to `RevW/`. Use only the matching revision for the stencil, drill files, Gerbers, BOM, STEP and firmware. See [programming](Programming.md) and the [RF results](FullEM/results.md).

## Assembly

- Two layers, 36.8 × 41 mm outline, 1.2 mm finished thickness, 35 µm copper. Maintain the RF keepout on both sides. Confirm the board house can reproduce 0.15 mm spacing and traces, 0.25 mm via drills, and filled, copper-capped exposed-pad vias. Ask for its actual dielectric stack. Check whether these features are included in the quote.
- RevW-BOM.csv lists the population. The placement CSV also includes test, DNP and through-hole coordinates. Use the back paste layer from `Keychain-RevW-Stencil.zip` (also in `RevW/Stencil-RevW/`) for reflow. Check pin 1 and orientation before applying heat. The exposed pads require solder below the package. Install the screen, battery and plastic hardware after reflow.
- Every 10 kΩ part uses 0805. Reserve the 1% parts for R1. R3 and R4 are 5.1 kΩ 0603. The switch is the BZCN TSC017A07026A with the plunger facing right from the display side.
- J1 pins 1–4 are GND, 3V3, SCL, SDA. Check the actual 1.3 inch OLED. Begin at 100 kHz and measure pull-ups, rise time and supply voltage before trying 400 kHz.
- J2 is USB-C power only. BT1 pad 1 is battery positive and pad 2 is ground. Use a protected 1S cell rated for 4.2 V charging. The APL502030 model is a 20 × 30 × 5 mm rectangular envelope for the reported 450 mAh cell. Allow additional space for tabs, leads and protection hardware. Confirm cell and protection circuit current ratings, polarity, charge termination and temperature using a battery simulator before installing a cell.
- U2 is AP2111H-3.3TRG1. Pin 1 is ground, 2 and the tab are REG, and 3 is SYS. JP1 links REG to 3V3. Keep it closed during normal use. A soldered insulated wire can replace the modeled low header and shunt. Leave J3 empty after programming. Removing the shunt leaves the upstream regulator and charger connected. The regulator can fall out of regulation near the bottom of discharge. Measure the actual cutoff and sleep current.
- U1 is TP4056, R1 is 10 kΩ. Verify the exact charger variant and programmed current. D2 is PESD5V0S1BB in SOD-523 across VBUS. Confirm switchover on USB insertion and removal.
- Use the new RevW-with-button.step with both aligned hood STLs. Keep the 20.5 × 30.5 × 0.30 mm insulating plate independently supported. Allow for cell expansion, insulation, wiring, solder tails and button return. Keep metal and wires clear of the lower PCB antenna. Print four spacers. Dry-fit before powering the assembly.

## Controller and RF

U4 is a CH592F with a 4 × 4 mm QFN28, 0.4 mm pitch and 2.7 mm exposed pad. Its STEP body is an approximate envelope. Keep the internal DCDC disabled in firmware. Fit a 0402 zero-ohm jumper at L2. Leave C13 and C14 empty. The supplied Rev W stencil omits these four apertures. The PCB paste layers and placement file retain the tuning positions. Use `RevW/export.sh` and `RevW/stencil.py` when regenerating the prototype stencil. There are no fitted inductors.

Use PA5 for SDA, PA15 for SCL and PA4 for the active-low wake switch. Use open-drain I²C. Y1 uses a 32 MHz YSX321SL, 3225, CL 12 pF. Use the internal load bank. Trial settings of 20 and 22 pF per pin assume 1–2 pF total stray load. Measure startup and frequency error across voltage and temperature before committing a trim value.

[WCH clock library](https://github.com/openwch/ch592/blob/main/EVT/EXAM/SRC/StdPeriphDriver/inc/CH59x_clk.h) · [CH592F reference](https://285624.selcdn.ru/syms1/iblock/be3/be340ddc1d1bcbae9bfaa2c0766346d1/CH592F-Datasheet.pdf)

The common PCB antenna has its open end shortened by 0.69 mm for the modeled plastic shell. Verify on the real assembly. A high return loss in the antenna-only model does not establish radiated efficiency or compliance. Check harmonics, matching and BLE packet loss with the actual cell, OLED and key ring.

## References

[AP2111](https://datasheet.octopart.com/AP2111H-3.3TRG1-Diodes-Inc.-datasheet-182385052.pdf) · [YXC 32 MHz crystal](https://www.yangxing.hk/products-detail/ysx321sl) · [KiCad library attribution](https://www.kicad.org/licenses/) · [Pocket Case 4](https://github.com/gabbarX/Pocket_Keychain_Case_4)
