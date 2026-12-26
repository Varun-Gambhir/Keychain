# Keychain Rev R · CH592F BLE prototype

Open Keychain.kicad_pro in KiCad 10. Rev Q remains the separate ESP32 build. Use RevR-Full-BOM.csv for procurement. Firmware must be ported to the WCH SDK. No Wi-Fi.

## Board and bring-up

- Two layers, 36.8 × 41 mm, 1.2 mm finished thickness. Confirm the stackup, plated slots and filled, capped vias under the exposed pad with the fabricator. U4 is a custom QFN28 4 mm square footprint with 0.40 mm pitch and 2.7 mm exposed ground pad. Check the pin 1 dot and paste stencil before assembly.
- Use the internal LDO. **Disable DCDC in firmware**, including WCH example configuration. VSW, VDCID and VDCIA share VDC. Use the internal low speed clock and trim the built-in load capacitors for Y1, a 32 MHz 10 pF crystal. Check frequency and cold start on hardware.
- Use open-drain software I²C for the SH1106 on PA5 SDA and PA15 SCL. R9 and R10 are pull-ups. Configure SW1 as active-low PA4 wake. Test wake, display sleep and total standby current. The ESP32 firmware and esptool are incompatible.
- J2 is charge/power only. The six-contact USB4125-GF-A projects 1 mm. Keep JP1 closed for operation. Use the protected 20 × 20 × 5 mm single cell only after checking charge current, polarity, switchover and thermal behavior on the bench. The side switch uses the retained Button-N cap. Dry-fit before ordering a batch.
- [WCH CH592](https://www.wch-ic.com/products/CH592.html) and [CH592 datasheet, pinout and package](https://unirec.ru/upload/datasheets/CH592DS1.PDF). The MCU model is a simplified mechanical envelope.

## Antenna validation

The front printed inverted-F antenna retains the bottom keepout. The final horizontal section extends 0.19 mm further to the right. Fit a 0201 zero-ohm link at L2 and initially leave C13 and C14 empty. Measure and tune the populated board in the closed shell before production.

See EM/RevR-S11.png and EM/summary.csv. Native arm64 openEMS compared the original trace and extensions of 0.19 and 0.35 mm. The selected design's 0.16 and 0.12 mm local meshes gave S11 minima at 2440 and 2446 MHz. Worst S11 in the 2402–2480 MHz sweep was −12.58 and −11.57 dB respectively. The independent run from the exported Rev R top copper reproduced the selected curve. The 2D quasi-static feed estimate is 50.5 Ω for 0.56 mm width and 0.15 mm gap.

This is a 3D FDTD estimate at a 50 Ω port at the radiator. It uses the Gerber radiator rectangles, stepped effective ground planes, approximate metal blocks for the display, connector and battery, 1.11 mm FR4, relative permittivity 4.3 and loss tangent 0.02. The full feed, chip impedance, component parasitics, exact copper pours, casing, hand and key ring are excluded. Mesh sensitivity remains. S11 alone does not establish efficiency, range or compliance. Verify with a VNA and BLE tests.

From EM run bash run.sh final-board-ultra with the adjacent KiCad/openEMS installation. See final-board-ultra/s11.csv for the final sweep. The baseline antenna.gtl is from Rev Q. Input for the final run is input/Keychain-F_Cu.gtl.
