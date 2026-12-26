# Rev U · ESP32-H2FH4S UART0

The six-contact USB-C receptacle supplies power only. USB data lines must never connect to J3. Use a USB-to-UART adapter with 3.3 V logic and a common ground. Leave its power pin disconnected. Fit the JP1 shunt and power the target independently. Avoid driving the board when it is off.

| J3 hole | Target | Connection |
|---|---|---|
| 1 square | GND | Adapter ground |
| 2 | GPIO24 / U0TXD | Adapter RX |
| 3 | GPIO23 / U0RXD | Adapter TX |
| 4 | GPIO9 / BOOT | Temporarily connect to pin 1 for download |

1. Start with short wires and low slew rate. On a donor board, isolate the donor MCU from its USB-UART bridge. A native USB-only donor cannot act as this bridge without suitable firmware.
2. Hold GPIO9 low. R6 pulls GPIO8 high. Momentarily connect TP1 (EN) to ground and release it, then release GPIO9 once the ROM has started.
3. Select ESP32-H2 and 4 MB flash in the firmware project. Start at 115200 baud. In a configured ESP-IDF environment run `idf.py -p PORT -b 115200 flash` using the actual serial port.
4. With BOOT released, pulse EN again and verify normal boot. This header has no automatic reset circuit. Disconnect the adapter before closing the case.

The UART is direct because the 499 Ω part is unavailable. A slow baud rate alone does not slow the output driver edge. Verify both RX and TX on the actual adapter. Use low drive on configurable pins. Set SDA to GPIO0, SCL to GPIO1 and the active-low wake input to GPIO12. Release the button before re-entering sleep.

[Espressif boot mode guide](https://docs.espressif.com/projects/esptool/en/latest/esp32h2/advanced-topics/boot-mode-selection.html) · [ESP32-H2 pin reference](https://documentation.espressif.com/esp32-h2_datasheet_en.pdf)
