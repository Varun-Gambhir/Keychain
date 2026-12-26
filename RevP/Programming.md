# Rev P · One-time programming over UART0

J2 takes 5 V over USB-C for charging and power. J3 is a row of four 1.00 mm plated holes on 2.54 mm centres. Use temporary wires or spring probes before closing the shell. Leave J3 empty after programming. The display and battery leave limited room for permanent pins.

Looking at the battery side with USB-C at the bottom, the holes read **B9 · RX · TX · G** from left to right. The square pad on the right is pin 1.

| J3 | Keychain function | Standalone 3.3 V UART adapter | ESP32-DevKitC V4 donor header |
|---|---|---|---|
| 1 G | Ground | GND | GND |
| 2 TX | GPIO21 output | RXD | TX (GPIO1) |
| 3 RX | GPIO20 input | TXD | RX (GPIO3) |
| 4 B9 | GPIO9, also OLED SCL | Temporarily jumper to pin 1 | Temporarily jumper to pin 1 |

## Donor setup

Use a board with a separate USB-to-UART bridge such as a CP2102 or CH340 and verified 3.3 V logic. On the ESP32-DevKitC V4, connect the donor EN to donor GND throughout programming to hold its ESP32 in reset. Its header names describe the donor MCU. The donor TX pin therefore goes to the bridge receiver, and the donor RX pin is driven by the bridge transmitter. Verify the schematic for other donors. A native-USB C3 Super Mini without a bridge cannot be used this way.

Power each board from its own USB port. Connect grounds. Do not link 5 V or 3V3 rails or connect the two EN pins. Avoid 5 V UART levels. Use short wires and avoid driving an unpowered board. The donor needs no firmware.

## Flash sequence

1. With both boards off, wire J3 and jumper B9 to G. Fit the target JP1 RUN shunt. GPIO8 must stay high at reset. R9 pulls it up. If needed, flash before attaching the OLED.
2. Power the target, then plug the donor into the computer. If the target already has battery power, momentarily short target TP1 (EN) to ground while holding B9 low. Release target EN first, then remove the B9 jumper. Leave donor EN grounded.
3. Select the donor serial port, ESP32-C3 target, 4 MB flash and 115200 baud, 8N1, no hardware flow control. In Arduino IDE select ESP32C3 Dev Module with USB CDC On Boot disabled for UART logging. Use a current ESP32 core. For FH4X use ESP-IDF 5.2 or newer. The target has no USB data or automatic reset from J3.
4. With esptool v5, test the connection before writing. Substitute the actual donor port. For an ESP-IDF project run the second command from its build directory using its generated flash_args file. For Arduino use Upload from the IDE instead.

```sh
esptool --chip esp32c3 --port /dev/cu.YOUR_PORT --baud 115200 --before no-reset --after no-reset flash-id
esptool --chip esp32c3 --port /dev/cu.YOUR_PORT --baud 115200 --before no-reset --after no-reset write-flash @flash_args
```

5. After verification, with B9 released, pulse target TP1 to GND or cycle target power. Confirm the application starts, then disconnect the donor and temporary leads with power off. B9 must be free for the OLED. SW1 is the GPIO3 wake button, not BOOT.

## References

[ESP32-C3 UART0 wiring](https://docs.espressif.com/projects/esp-techpedia/en/latest/esp-friends/get-started/try-firmware/try-firmware-hardware/esp32c3.html) · [Donor header](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html) · [Download straps](https://docs.espressif.com/projects/esptool/en/latest/esp32c3/advanced-topics/boot-mode-selection.html) · [Manual reset](https://docs.espressif.com/projects/esptool/en/latest/esp32c3/esptool/advanced-options.html)
