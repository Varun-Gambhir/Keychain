# Rev V programming

Use WCHISPTool with CH592 selected and UART1 serial download. Use 3.3 V logic, a common ground and independent board power. Leave adapter VCC disconnected. Avoid driving an unpowered target. USB-C supplies power only.

| J3 plated hole | Target | UART adapter |
|---|---|---|
| 1 square | GND | GND |
| 2 TX | PA9 | RXD |
| 3 RX | PA8 | TXD |
| 4 B22 | PB22 | Ground temporarily |

1. With the target fully off, ground PB22 to J3 pin 1. Fit JP1 and power up with PB22 held low.
2. Select the adapter port and the CH592 firmware image, then download and verify. Keep the internal DCDC disabled in the application.
3. Disconnect power, release PB22 and restart. Remove temporary leads before closing the shell. TP1 is PB23 reset, TP2 and TP4 ground, TP3 display SCL.

See [CH592EVT manual, section 4](https://285624.selcdn.ru/syms1/iblock/591/591288c3430c93b371d21d1e3e3fdcf3/CH592EVT-Evaluation-Board-Manual.pdf).
