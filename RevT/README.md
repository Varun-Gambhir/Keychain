# Keychain Rev T · CH592F BLE prototype

Open Keychain.kicad_pro in KiCad 10. Rev S remains the separate ESP32 build. Use RevT-Full-BOM.csv for procurement. Firmware must be ported to the WCH SDK. No Wi-Fi.

## Board and bring-up

- Two layers, 36.8 × 41 mm, 1.2 mm finished thickness. Confirm the stackup, plated slots and filled, capped vias under the exposed pad with the fabricator. U4 is a custom QFN28 4 mm square footprint with 0.40 mm pitch and 2.7 mm exposed ground pad. Check the pin 1 dot and paste stencil before assembly.
- Use the internal LDO. **Disable DCDC in firmware**, including WCH example configuration. VSW, VDCID and VDCIA share VDC. Use the internal low speed clock and trim the built-in load capacitors for Y1, a 32 MHz 10 pF crystal. Check frequency and cold start on hardware.
- Use open-drain software I²C for the SH1106 on PA5 SDA and PA15 SCL. R9 and R10 are pull-ups. Configure SW1 as active-low PA4 wake. Test wake, display sleep and total standby current. The ESP32 firmware and esptool are incompatible.
- J2 is charge/power only. The six-contact USB4125-GF-A projects 1 mm. Keep JP1 closed for operation. Use the protected 20 × 20 × 5 mm single cell only after checking charge current, polarity, switchover and thermal behavior on the bench. The side switch uses the retained Button-N cap. Dry-fit before ordering a batch.
- [WCH CH592](https://www.wch-ic.com/products/CH592.html) and [CH592 datasheet, pinout and package](https://unirec.ru/upload/datasheets/CH592DS1.PDF). The MCU model is a simplified mechanical envelope.

## Antenna validation

The front printed inverted-F antenna retains the bottom keepout. The final horizontal section extends 0.19 mm further to the right. Fit a 0402 zero-ohm link at L2 and initially leave C13 and C14 empty. Measure and tune the populated board in the closed shell before production.



## Hand assembly

Use the matching rear stencil and a controlled reflow process. All passive sizes are imperial. Compact 0603 pads have 0.74 × 0.82 mm lands and 1.48 mm centre spacing. Compact 0402 RF pads have 0.50 × 0.54 mm lands and 0.96 mm centre spacing. Verify the exact component land recommendations. Preserve filled and capped vias under exposed pads. The QFN and charger still require bottom-pad soldering. Reflow the bare board before mounting the OLED, battery and printed parts. Check polarity and shorts before power-up.

Review the full BOM before ordering. The placement file lists physical positions including tuning pads. Use high-Q RF parts with suitable self-resonant frequency. Package parasitics have changed. Measure and retune on a prototype before building the remaining boards. The openEMS run in EM/final-board-ultra uses the printed radiator and simplified surrounding conductors, excluding the matching network and full feed.
