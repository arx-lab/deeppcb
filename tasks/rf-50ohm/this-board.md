**The circuit.** This is the receive input of a software radio, with its amplifier and its mixer bypassed: the line from the antenna jack to the receive pins of the transceiver chip. The board has 18 parts, all surface-mount. The anchor is P4, the 50 Ω edge-mount SMA jack, on the front at the left edge of the board. The signal passes these parts in this order:

- P4, the antenna jack. Pad 1 is the feed. Its other pads, all numbered 2, are the shell, on `GND`, and have plated holes.
- D1, a TVS diode from the feed to ground (D1.2 on the feed, D1.1 on `GND`).
- L13, a 10 µH bias choke. L13.2 is on the feed. L13.1 has no net on this board.
- C64, a 100 nF DC-blocking capacitor.
- U14 and U12, two SP3T RF switches (SKY13317) that bypass the amplifier, with the 100 nF capacitor C61 between them.
- C44, 100 nF, and U9, a third SKY13317 switch, which bypasses the mixer.
- C43, 22 pF, and U11, the receive switch (SKY13453).
- C48, 22 pF, and T3, a ceramic balun. T3.1 is its single-ended pad. T3.4 and T3.3 are its balanced pads.
- C99 and C102, 22 pF, one in each balanced leg, to pins 4 and 5 of U17, the transceiver (MAX2837). L6 (a footprint that is not fitted) and L7 (6.2 nH) lie across the pair, L6 between the balun and the capacitors, L7 between the capacitors and U17.

**The RF path.** The single-ended path has these hops, on these nets:

| from | to | net |
|---|---|---|
| P4.1 | C64.2, passing D1.2 and L13.2 on the way | `Net-(C64-Pad2)` |
| C64.1 | U14.1 | `Net-(C64-Pad1)` |
| U14.5 | C61.1 | `Net-(C61-Pad1)` |
| C61.2 | U12.5 | `Net-(C61-Pad2)` |
| U12.1 | C44.1 | `Net-(C44-Pad1)` |
| C44.2 | U9.1 | `Net-(C44-Pad2)` |
| U9.8 | C43.1 | `Net-(C43-Pad1)` |
| C43.2 | U11.2 | `Net-(C43-Pad2)` |
| U11.6 | C48.1 | `Net-(C48-Pad1)` |
| C48.2 | T3.1 | `RX_IF` |

On `Net-(C64-Pad2)` the hops are the stretches between its four pads, in the order the layout joins them.

The balanced pair has two legs. The positive leg runs from T3.4 to C99.2 on `Net-(C99-Pad2)`, and from C99.1 to U17.4 on `Net-(C99-Pad1)`. The negative leg runs from T3.3 to C102.2 on `Net-(C102-Pad2)`, and from C102.1 to U17.5 on `Net-(C102-Pad1)`. These are the legs of P2 and R7, and their track is RF track for R1, R3, R4, R5 and R6.

- The parts that hang on the line (P1): D1 by pad 2 and L13 by pad 2, both on `Net-(C64-Pad2)`; L6 by pad 1 on `Net-(C99-Pad2)` and by pad 2 on `Net-(C102-Pad2)`; L7 by pad 1 on `Net-(C99-Pad1)` and by pad 2 on `Net-(C102-Pad1)`.
- The ground pads of the parts on the RF path (R6): D1.1; the exposed pad (pad 0, drawn in several pieces) of U14, of U12 and of U9; U11.3; T3.2 and T3.5.
- The signal pads of the RF path (R1) are the pads on the nets above.

**The other nets in scope.** `AMP_BYPASS` (U14.6 to U12.6), `RX_AMP` (U14.7 to U12.3) and `TX_AMP` (U14.3 to U12.7) are the control lines of the two amplifier-bypass switches. They carry steady logic levels. Their tracks and vias are the layout's own, like everything else. `VAA` is the supply of U11 (pin 1) and of U17 (pins 1, 7, 13, 19, 21, 28, 39, 41 and 46). `GND` also has U17's exposed pad 0, which has nine plated holes of its own, and U17 pins 2, 22 and 26. Many pads of U9, U11, U12, U14, U17, and T3.6 and L13.1, have no net.

**The planes and the stackup.** The starting board has four copper layers, named C1F (front), C2, C3 and C4B (back). C2 is a `GND` plane over the whole board. C3 has a `VAA` plane under the left part of the board and a `VCC` plane under the rest. C1F and C4B have no zone. For a track on C1F the next copper layer inward is C2. For a track on C4B it is C3, which has no ground: an RF track on the back fails R1.

The planes have three openings that the starting board keeps free of copper on C2 and C3. These areas only hold the planes' fill out; they forbid no track, via or part. One is at P4's signal pad: x 61.02 to 65.22 mm, y 158.84 to 163.16 mm. This is the opening R1 does not count. The other two are at the right edge of the board (x 174.78 to 178.98 mm, y 142.84 to 147.16 mm and y 160.84 to 165.16 mm). No part of this board has to be there, and an RF track drawn across one of them has no ground under it.

The board file gives this stackup, from the front: solder mask 0.0127 mm, relative permittivity 3.8; C1F copper 0.035 mm; prepreg (7628) 0.2104 mm, relative permittivity 4.6; C2 copper 0.0152 mm; core 1.065 mm, relative permittivity 4.6; C3 copper 0.0152 mm; prepreg 0.2104 mm; C4B copper 0.035 mm; solder mask 0.0127 mm. The loss tangent is entered as 0. The file gives no impedance, no track width for the line and no frequency. The description of U17 in the board file gives its band as 2.3 GHz to 2.7 GHz. The starting board has no net class but KiCad's Default (0.127 mm track and clearance, the board's minimums) and no preset track width.

**Figures the gates use.**

- R2, the 50 Ω width (from the board itself, by IPC-2141). The line is a microstrip on C1F over the `GND` plane on C2. The formula of IPC-2141 for a surface microstrip, Z0 = 87 / √(εr + 1.41) × ln(5.98 h / (0.8 w + t)), with dielectric height h 0.2104 mm, relative permittivity εr 4.6 and copper t 0.035 mm, gives 50.0 Ω at a width of **0.34 mm**. That is the target. A width from 0.255 mm to 0.425 mm passes. Checks of the figure: Hammerstad and Jensen's formula with their correction for copper thickness (the formula in common calculators, KiCad's among them) gives 0.36 mm; a field solution of the same cross-section (finite differences, 5 µm grid) gives 49.7 Ω at 0.36 mm, and with the stackup's mask over the track 48.5 Ω at 0.36 mm and 50.0 Ω at 0.34 mm; the rule of thumb of a width twice the dielectric height gives 0.42 mm. All of these are inside the band.
- R2, with ground copper beside the track on C1F. Ground on the track's own layer lowers the impedance, so the 50 Ω width is smaller. IPC-2141's formula has no term for it. The field solution gives how much narrower the line must be, for ground on both sides at a gap g from the track's edge: g of 0.5 mm or more, under 0.01 mm; g 0.3 mm, 0.02 mm; g 0.2 mm, 0.05 mm; g 0.127 mm, the board's smallest clearance, 0.09 mm. Taken from the IPC-2141 width, the targets are: g of 0.5 mm or more, 0.34 mm; g 0.3 mm, **0.32 mm**; g 0.2 mm, **0.29 mm**; g 0.127 mm, **0.25 mm**. Take the row nearest to the gap the line run has over most of its length. Each is a target with a quarter either side.
- R2, the neck at a pin. The pads of U14, U12 and U9 on the path are 0.24 mm wide and 0.80 mm long, at a pitch of 0.40 mm. A neck at one of them may reach 0.80 mm from the pad's edge. The pads of U11 on the path are 0.23 mm to 0.30 mm wide and 0.65 mm to 0.81 mm long.
- P2, the single-ended path (the published layout's own figure). On the published layout the routed lengths of the ten hops in the table, from pad centre to pad centre, are 7.61, 1.37, 3.27, 1.31, 3.45, 2.56, 4.99, 58.58, 1.63 and 1.74 mm (`measure.py path`). Their sum is **86.5 mm**. P2 uses that figure: a sum up to 108.1 mm passes. One hop of the published layout is 58.58 mm long, so the figure is lenient.
- P2, a balanced leg (the published layout's own figure). On the published layout the positive leg is 2.28 mm + 3.49 mm = 5.77 mm and the negative leg 2.28 mm + 3.39 mm = 5.67 mm, from pad centre to pad centre, not counting the way through the capacitor. P2 uses **5.77 mm** for each leg: a leg up to 7.2 mm passes.
- R6, ground pad to via (the published layout's own figure). On the published layout every listed ground pad has a ground via joined to it by a track on C1F. From the centre of the pad to the centre of the via, along the copper: D1.1 0.94 mm, U14 1.41 mm, U12 1.55 mm, U9 1.60 mm, U11.3 0.84 mm, T3.5 0.95 mm, T3.2 1.15 mm. R6 uses the longest, **1.60 mm**: a connection up to 2.0 mm passes.
- R6, copper beside the track (from the board itself). Ground copper on the track's own layer counts as beside the RF track where it is within four times the dielectric height of the track's edge: 4 × 0.2104 mm = **0.84 mm**.
- R6, the via distance (a rule of thumb). A tenth of the wavelength on the line at the top of U17's band: at 2.7 GHz, with the effective permittivity 3.30 that Hammerstad and Jensen's formula gives for the 0.36 mm line, the wavelength is 61 mm, and a tenth of it is **6.1 mm**. With the band, 7.6 mm.

**High current.** No path on this board carries a high current. The parts are RF switches, capacitors, a balun and the supply pins of a transceiver, and the board states no current for any of them. The High current gate is NA.

**Gates that are NA.** None of the task's own gates is NA: the board has parts that hang on the line, ground pads on the path and a balanced pair. The second test of R6 has nothing to judge on a layout with no ground copper on the RF track's layer within 0.84 mm of the RF track; the gate is then decided by its first test.
