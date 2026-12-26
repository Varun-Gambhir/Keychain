from pathlib import Path
import csv
em=list(csv.DictReader(open('em-summary.csv')))
def chip(v):
 data=list(csv.DictReader(open(v+'-feed.csv')))
 vals=[float(q['worst_dB']) for q in data]
 return f"{max(float(l.split(',')[1]) for l in open(v+'-chip.csv') if not l.startswith('#')):.2f}",f"{min(vals):.2f} to {max(vals):.2f}"
h2,hr=chip('U');wch,wr=chip('V')
def row(z):return '| '+' | '.join(list(z.values())[:3])+' |'
text=f"""# Keychain U and V • prototype review

**Disposition — HOLD production release.** Both layout packages pass configured KiCad 10.0.8 checks. Neither board has been built or bench-qualified. Use one assembly per design for bring-up before populating the rest. This review covers the exact fixed-parts population. No new passive values are required.

| Check | ESP32-H2FH4S • U | CH592F • V |
|---|---|---|
| ERC, DRC, opens and schematic parity | 0 reported | 0 reported |
| U2 clearance to insulating plate | 0.57 mm nominal | 0.57 mm nominal |
| I²C rise, 100 pF external with 10 kΩ | 919 ns | 920 ns |
| I²C rise, 150 pF external with 10 kΩ | 1342 ns | 1343 ns |
| Worst idealized UART peak at 0.5 ns | 4.39 V | 4.62 V |
| Worst UART peak with 6 ns edges | 3.36 V | 3.39 V |
| Worst rail, 250 mA test | 3.076 V | 3.121 V |
| Worst rail, 350 mA stress | 2.986 V | 3.049 V |
| DC copper loss, 350 mA split load | 35.6 mV | 9.9 mV |
| Nominal feed and matching estimate, worst in band | {h2} dB | {wch} dB |
| Corner range of worst in-band reflection | {hr} dB | {wr} dB |

## RF screening

![Antenna and feed comparison](RF.png)

| openEMS case | Resonance MHz | Worst reflection dB, 2402–2480 MHz |
|---|---:|---:|
{chr(10).join(map(row,em))}

The design target is at or below −10 dB over the BLE channels. The shared antenna has 12 copper rectangles, verified against both fabrication exports. The final open end is 0.69 mm shorter than Rev T. Each revision has a separate feed circuit calculation. A common openEMS model represents their identical printed radiator, ground envelope, board outline, battery, OLED and connector loading. A cross-section through x = 26 mm of the two aligned case meshes was sampled every 0.5 mm and extruded over the antenna region. Plastic dielectric constant 2.8 and FR-4 dielectric constant 4.3 are assumptions. The nearby metal and ground model is simplified. The 50 Ω port is at the radiator. This excludes the routed feed, the actual RF IC, material dispersion, fasteners, wires, hand and key ring. The simulation does not measure gain, radiated efficiency or range.

The comparisons include different meshes and dielectric corners. The 4.0 and 4.6 runs use a coarser mesh, so their shifts include discretization effects. Use the actual fabrication stack and plastic when correlating. The free-board response is not a substitute for closed-case measurements.

The uniform 0.56 mm feed section with 0.15 mm adjacent ground clearance calculated to about 50.5 Ω in a 2D electrostatic solve. Front ground occupies 100% and 99.26% of the sampled parallel curves 0.5 mm either side of the feed. Opposite-layer ground coverage is incomplete. This is not a continuous backed transmission line. See cop.txt and return.txt. The estimate cannot rule out coupling or discontinuities near the layer transition, MCU or digital lines.

The reduced-order sweep cascades the openEMS load through the routed lengths, assumed effective permittivity 2.7–3.5, 47–54 Ω lines and 0.45–1.35 nH transition. U adds ideal 1.5 pF / 2.4 nH / 1.5 pF matching with exploratory perturbations. V uses the 0 Ω link and empty shunt positions. U has 729 cases and V has 27. Reference impedances are 35 Ω for U and an assumed 50 Ω for V. No vendor S-parameters, land parasitics or active radio output model were available.

**Harmonic performance is unresolved.** The isolated ideal H2 CLC network gave S21 about −7.55 dB at 4.8 GHz and −20.21 dB at 7.2 GHz. This does not demonstrate the [Espressif −35 dB tuning target](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32h2/schematic-checklist.html). The ideal calculation does not include distributed stubs or part self-resonance. These are filter calculations, not emissions measurements. Validate actual matching and harmonics before release.

## Signal and power integrity

![Electrical margins](SI.png)

Ngspice 47 ran 294 cases per board with total trace lengths and via counts extracted from the PCB. The CSV files give every result. Times are seconds and voltages are volts. The .cir files illustrate the final iteration of each sweep. sweep.py reproduces all cases. These are sensitivity models with ideal grounds and assumed drivers. No IC clamp model, IBIS, real adapter cable, full 3D coupling or calibrated regulator model is included.

- **Display.** Keep both 10 kΩ pull-ups. Start at 100 kHz. Measured 30–70% rise should be within 1000 ns for Standard-mode or 300 ns for Fast-mode per the [I²C specification](https://www.nxp.com/docs/en/user-guide/UM10204.pdf). The 100 pF case passed Standard-mode, the 150 pF case missed. The 35 pF case already missed Fast-mode at 10 kΩ. Lower effective resistances in the sweep model parallel pull-ups on some OLED modules. They are not additions to the BOM.
- **Programming.** No 150 Ω or 499 Ω part is fitted. Test with a 3.3 V logic adapter, very short leads and slow edge settings if available. Start at 115200 baud. Baud alone does not determine slew rate. The 4-section line model sweeps 0.5/2/6 ns rise time, 15/40/80 Ω drivers, 5/25/75 pF loads and 50/80/110 Ω lines. The fastest ideal edges ring above the rail and below ground. Check actual pin limits, overshoot and undershoot with a short probe ground before repeated use.
- **Power.** The 35 µm sheet solve uses a 25 µm grid on 3V3, 1.5 mΩ vias and ideal pad contacts. It applies 300 mA divided among MCU supply pads and 50 mA at J1, referenced to JP1. The separate transient screening deliberately puts total branched trace impedance in series with a source of 0.1/0.3/0.6 Ω. It uses 35/70/100% nominal capacitance, 20/250 ns edges and a 20 µs pulse. Two H2 stress cases dipped below 3.0 V with 350 mA, 0.6 Ω source and 35% effective capacitance. The two models should not be added together. Test actual minimum battery voltage, burst loads, USB removal, dropout, regulator stability, temperatures and deep-sleep current.
- **Clocks.** Confirm oscillator startup on cold boot and wake, and measure frequency offset. H2 uses two 15 pF caps, giving 7.5 pF before board and pin capacitance, and your 22 nH part in place of the reference 24 nH. The CH592F uses internal load adjustment. The YXC 8 pF crystal's startup margin, drive and accuracy cannot be established by these SI simulations.

## Assembly and release gates

1. Get the board house’s actual 1.2 mm stack, laminate Dk and confirmation of filled and capped U4 vias. Four 0.25 mm drills are under the exposed pad on each board. The fifth via-in-copper is an antenna grounding via with no soldered part. There are no passive-pad drill overlaps. Check stencil orientation, paste coverage, and pin 1 before assembly.
2. The hood mesh check found no positive-volume intersections at rest in the tested STEP envelopes. Battery details and the USB model include same-component solids that intersect. The full assembly needs a physical dry fit. Verify the plate, USB insertion, switch travel, battery tolerance, expansion space and strain relief. The H2 STEP uses a similar package body. The PCB uses the correct 2.8 mm exposed land.
3. Inspect the first QFN assemblies and power them from a current-limited supply with the cell disconnected. Confirm the exact cell’s charge rating against the actual TP4056 current, termination, polarity and thermals before connecting a battery. Check USB switchover. The protected cell's dimensions do not establish its capacity or current limit.
4. Flash, verify cold boot and deep-sleep wake, scope the critical nodes and test with the actual OLED. Measure the antenna at a defined, calibrated reference plane in the assembled shell, check BLE packet loss and range, and verify conducted or radiated emissions and harmonics. Record measured evidence before production sign-off.

KiCad uses project severities and no explicit DRC exclusions. Ignored classes include missing courtyards and track endpoint centering. The schematic library uses passive pin types, so ERC alone cannot prove electrical correctness. The audit checks pin mappings, mechanical anchors, fitted values, drill positions, ZIP integrity and file identity. See each project README and Programming.md for connections and assembly.
"""
Path('Review.md').write_text(text)
