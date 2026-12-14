One port of a logic-level interface, with its ESD protection. The port's connector J2 is a 2×10 pin header (2.54 mm, through-hole) at the top edge of the board. J2 is the anchor: it is placed and locked. The layout places every other part.

J2 carries eight I/O lines on its odd pins 3 to 17, a sense input on pin 1 and the port's supply `/IO_Banks/VIOA` on pin 2. Its even pins 4 to 18 are `GND`; pins 19 and 20 have no net.

The ten protected lines, from connector pad to protected circuit (net names are short for `/IO_Banks/IO_Buffer_A/...`):

- `Z0`: J2.3 → D22 pads 4 and 11 → RN9.8; then RN9.1 → `Y0` → U4.4
- `Z1`: J2.5 → D22 pads 3 and 12 → RN9.7; then RN9.2 → `Y1` → U11.4
- `Z2`: J2.7 → D22 pads 2 and 13 → RN9.6; then RN9.3 → `Y2` → U6.4
- `Z3`: J2.9 → D22 pads 1 and 14 → RN9.5; then RN9.4 → `Y3` → U16.4
- `Z4`: J2.11 → D23 pads 4 and 11 → RN10.8; then RN10.1 → `Y4` → U9.4
- `Z5`: J2.13 → D23 pads 3 and 12 → RN10.7; then RN10.2 → `Y5` → U17.4
- `Z6`: J2.15 → D23 pads 2 and 13 → RN10.6; then RN10.3 → `Y6` → U10.4
- `Z7`: J2.17 → D23 pads 1 and 14 → RN10.5; then RN10.4 → `Y7` → U18.4
- `VSENSE`: J2.1 → D17.1 → R60.2; then R60.1 → `Net-(C91-Pad2)` → C91.2 and U21.8
- `/IO_Banks/VIOA` (the port's supply rail): J2.2 → D22 pads 6 and 9, and 7 and 8 → pin 6 of each of the eight translators

The parts:

- D22 and D23 (SP3012-06UTG, a 14-pad flow-through array) are the TVS arrays. Each line has two pads, facing each other across the part, and the board's copper joins them. Pads 1 to 7 are not bonded inside the part; the clamp pins are pads 8, 9 and 11 to 14. So for the data lines the clamp pins are pads 11 to 14, and for the supply line pads 8 and 9 of D22. Pads 5 and 10 of each array are `GND`. D23 pads 6 to 9 have no net.
- D17 (CDSOD323-T36S, SOD-323) is the TVS diode of the sense input. Pad 1 is its clamp pin, pad 2 is `GND`.
- RN9 and RN10 are arrays of four 33 Ω series resistors. R60 (470 Ω, 0402) is the series resistor of the sense line, and C91 (1 nF, 0402) its filter capacitor to `GND`.
- U4, U6, U9, U10, U11, U16, U17 and U18 (SN74LVC1T45, SC-70-6) are the level translators the data lines lead to. Pin 4 is the line, pin 6 is `/IO_Banks/VIOA`, pin 1 is `+3V3`, pin 2 is `GND`; pins 3 and 5 have no net.
- U21 (INA233, VSSOP-10) reads the sense input on pin 8. Pins 1, 2 and 7 are `GND`, pin 6 is `+3V3`; its other pins have no net.

Nine of the ten are signal lines, and R1 judges these nine: the eight data lines `Z0` to `Z7` and the sense line `VSENSE`. For R1, the protected circuit of a data line is its series resistor pad and the translator behind it; of the sense line, R60 and what lies behind it. `/IO_Banks/VIOA` is a supply rail: it feeds pin 6 of the eight translators, and D22's clamp pins 8 and 9 are one more load on it. R1 does not judge it; the note "Supply rail" reports how it runs. P1 judges all ten lines.

Nets in scope: `Z0` to `Z7`, `Y0` to `Y7`, `VSENSE`, `Net-(C91-Pad2)`, `/IO_Banks/VIOA`, `+3V3` and `GND`.

**Planes.** The board has four copper layers. The starting board has `GND` on In1.Cu and `+3V3` on In2.Cu. F.Cu and B.Cu have no plane. Both planes are filled under J2 and under the whole place where the published layout puts the parts (x = 87 to 127 mm, y = 71 to 96 mm), with one exception: In2.Cu has no copper in a 9 mm square at each corner of the board, and the square at the top right (x = 121 to 130 mm, y = 71 to 80 mm) begins at J2's right end. The other places without copper are away from J2 and from the place of the parts: on both layers a notch at the board's left edge (x = 50.0 to 57.0 mm, y = 90.5 to 100.5 mm), on In1.Cu a notch at the bottom edge (x = 71.7 to 77.7 mm, below y = 118.2 mm), and on In2.Cu an area at x = 78.3 to 85.4 mm, y = 93.8 to 99.3 mm, 9 mm to the left of the nearest part of the published layout. The ground plane for R2 is In1.Cu.

**Stackup.** The board file gives 35 µm copper on each layer and 0.48 mm of dielectric with εr 4.5 between every two layers, KiCad's default fill-in. No gate uses a figure from it.

**Figures the gates use.**

- P1 (published layout): 8.9 mm. The gap between each connector pad and the clamp pin of its line, measured on the published layout: 4.1 to 6.8 mm for the eight data lines, 3.9 mm for the sense line, and 8.9 mm for the supply line (J2.2 to D22.8, the nearer of its two clamp pins). P1 uses the largest.
- R2 (published layout): 1.2 mm. In the published layout each array has one via between its two ground pads, 0.58 mm from each pad's centre, and D17's ground pad has a via at the end of 1.21 mm of track. R2 uses the longest.
- For the note on lengths: in the published layout the entries of the data lines are 5.8 to 10.4 mm long, the sense line's 5.8 mm and the supply line's 32.1 mm. Behind the clamp pin the data lines have 2.6 to 3.3 mm to the series resistor and 2.5 to 14.1 mm from it to the translator.

**High current.** None. The supply line feeds one side of eight single-gate level translators, and no part on this board sets a larger current. The High current gate is NA.

**NA gates.** None.
