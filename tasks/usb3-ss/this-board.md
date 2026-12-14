A USB-C host port with SuperSpeed. The SuperSpeed transmit and receive pairs come from the module socket J15 (a 260-pin SO-DIMM socket; the USB host is the module that plugs into it), pass the orientation mux and port controller IC7 (HD3SS3220), and go on to the USB-C receptacle J11 as two sets of pairs, one for each way the plug can be inserted. J11 is the anchor: it is placed and locked. The layout places every other part.

The series parts are 0402: 0 Ω links R103 to R110 and 100 nF coupling capacitors C48, C50, C53 and C54 on the transmit pairs at the connector side. D6 and D7 are four-channel ESD protection arrays (TPD4E05U06); each line passes through two pads of an array, and pads 3 and 8 of each array are `GND`. J11's A-row contacts are surface pads on the front; its B-row contacts are plated through-hole pins.

The routes, from end pad to end pad (the two pads in brackets are the array pads on that line):

- Common TX: J15.168 → R103 → IC7.6, and J15.166 → R105 → IC7.7
- Common RX: J15.163 → R107 → IC7.9, and J15.161 → R108 → IC7.10
- TX1: IC7.17 → C50 → D6 (5, 6) → J11.A3, and IC7.16 → C48 → D6 (4, 7) → J11.A2
- RX1: IC7.15 → R106 → D6 (2, 9) → J11.B11, and IC7.14 → R104 → D6 (1, 10) → J11.B10
- TX2: IC7.21 → C54 → D7 (1, 10) → J11.B3, and IC7.20 → C53 → D7 (2, 9) → J11.B2
- RX2: IC7.19 → R110 → D7 (4, 7) → J11.A11, and IC7.18 → R109 → D7 (5, 6) → J11.A10

So a route runs from J15 to IC7 or from IC7 to J11, and each has two runs: to the series part, and from it. The polarity labels of TX1 and TX2 swap across their capacitors; follow the copper, not the names. The USB 2.0 pair does not pass IC7: `USB1_D_P` joins J15.117 to J11.A6 and B6, and `USB1_D_N` joins J15.115 to J11.A7 and B7. All other pads of IC7, J11 and J15 have no net, apart from `GND`.

Nets in scope: the 24 SuperSpeed nets, `USB1_D_P`, `USB1_D_N` and `GND`.

**Planes.** The board has eight copper layers: F.Cu, In1_5V0_SYS_VIN.Cu, In2_SINGAL.Cu, In3_SIGNAL.Cu, In4_GND.Cu, In5_3V3_SYS_SIGNAL.Cu, In6_GND.Cu, B.Cu. The starting board has four planes:

- In1: `VIN` in a strip along the top edge (down to about y = 79.3 mm) and along the right edge (right of about x = 169 mm); `5V0_SYS` over the rest. The split between the two is not of one width. Measured straight across the gap on the fill as saved, it narrows from 0.42 mm at x = 90 mm to 0.13 mm at about x = 141 mm and widens again to 0.27 mm at x = 160 mm; between x = 115.9 and 123.6 mm it is 0.262 to 0.219 mm, narrowing from west to east.
- In4 and In6: `GND` over the whole board. Both have one opening, from x = 100.85 to 114.0 mm and from y = 121.1 mm (In4) or 121.8 mm (In6) to the board edge, to the left of J11. Around J11 itself all three plane layers are whole, apart from the clearance holes of J11's own through-hole pins.
- F.Cu, In2, In3, In5 and B.Cu have no plane.

The plane beside each layer: F.Cu and In2 have In1 (supply). In3 has In4 (ground). In5 has In4 and In6 (ground). B.Cu has In6 (ground). For R5, a layer change between In3 and B.Cu goes from one ground plane to another and is judged. A change between In3 and In5 keeps In4 and is not judged. A change to or from F.Cu or In2 has a supply plane at one end and is not judged.

**Stackup.** The board file gives 35 µm copper on every layer and 0.186 mm of dielectric with εr 4.5 between every two layers. That is KiCad's default fill-in, not the fabricator's stackup; the real one is not in the file. Worked out from the file's figures with a two-dimensional field solver, 90 Ω differential needs tracks about 0.25 mm wide at a gap of 0.125 to 0.15 mm on an outer layer, and about 0.10 to 0.125 mm wide at that gap on In2 (plane 0.186 mm above, next plane 0.41 mm below). The published layout uses 0.182 mm tracks at a 0.15 mm gap on F.Cu and 0.16 mm tracks at a 0.125 mm gap on In2. On the file's stackup that comes to about 106 Ω on F.Cu and about 80 Ω on In2: it was drawn for another stackup. So this is a board where impedance is not graded as a number. R1 grades width and gap; the note "Width, gap and impedance" reports them against the figures above.

**Figures the gates use.**

- P1 (footprint): 0.59 mm, the length of a 0402 pad along the part.
- P2 (published layout): 3.95 mm. The gap between the facing copper edges of each J11 SuperSpeed pad and the nearer of the two array pads on its line, on the published layout: 1.18 mm for the four A-row pads and 3.49 to 3.95 mm for the four B-row pins. P2 uses the largest. With the gate's band of a half, a gap up to 5.93 mm passes.

**High current.** None. The nets in scope are signal lines and `GND`; the port's supply is not part of the task. The High current gate is NA.

**NA gates.** None.
