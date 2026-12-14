The three TMDS data pairs and the clock pair of an HDMI output run from the module socket J15 (a 260-pin SO-DIMM socket; the HDMI source is the module that plugs into it) to the micro-HDMI receptacle J1. Both connectors are placed and locked on the starting board: J1, the anchor, and J15 as well. On this task the two ends of the lines are given, and the layout places the other 17 parts. What the general rules say of the anchor holds for J15 too: a moved J15 fails the DRC gate.

From J15, each conductor passes through a 100 nF series capacitor (C73 to C80, 0402) and then a 5.6 Ω series resistor (R1 to R4 and R7 to R10, 0402). The net between capacitor and resistor also holds one pad of the ESD protection array IC18 (TPD8S009, eight channels). The eight routes, from source pad to connector pad:

- Data 2+: J15.65 → C73 → IC18.1 → R1 → J1.3
- Data 2−: J15.63 → C74 → IC18.3 → R2 → J1.5
- Data 1+: J15.71 → C75 → IC18.4 → R3 → J1.6
- Data 1−: J15.69 → C77 → IC18.6 → R4 → J1.8
- Data 0+: J15.77 → C76 → IC18.7 → R7 → J1.9
- Data 0−: J15.75 → C79 → IC18.9 → R8 → J1.11
- Clock+: J15.83 → C78 → IC18.10 → R9 → J1.12
- Clock−: J15.81 → C80 → IC18.12 → R10 → J1.14

Each route has three runs: J15 to the capacitor, capacitor to resistor past the IC18 pad, and resistor to J1. IC18 pads 2, 5, 8 and 11 are `GND`; the footprint puts each of them between the two pads of one pair. J1's signal pads stand in two rows: data 2 and data 0 on the row nearer the board's inside, data 1 and clock on the row behind it. IC18 pads 13 to 15 and all other pads of J1 and J15 have no net.

Nets in scope: the 24 TMDS nets (for each conductor one from J15 to the capacitor, one from the capacitor past IC18 to the resistor, one from the resistor to J1) and `GND`.

**Planes.** The board has eight copper layers: F.Cu, In1_5V0_SYS_VIN.Cu, In2_SINGAL.Cu, In3_SIGNAL.Cu, In4_GND.Cu, In5_3V3_SYS_SIGNAL.Cu, In6_GND.Cu, B.Cu. The starting board has four planes:

- In1: `VIN` in a strip along the top edge (down to about y = 79.4 mm) and along the right edge (right of about x = 169 mm); `5V0_SYS` over the rest. The split between the two is not of one width. Measured straight across the gap on the fill as saved, it is 0.130 to 0.165 mm wide beside J15's TMDS pads (x = 141.5 to 146.5 mm), widening from west to east; elsewhere along the top strip it is wider, 0.27 mm at x = 160 mm and 0.42 mm at x = 90 mm.
- In4 and In6: `GND` over the whole board. Both have an opening at J1, from x = 100.85 to 114.0 mm and from y = 121.13 mm (In4) or 121.78 mm (In6) to the board edge. Inside this opening B.Cu, In5 and In3 have no plane beside them whatever the layout does. R5 does not judge a stretch of track inside the opening. In1's `5V0_SYS` plane is whole there.
- F.Cu, In2, In3, In5 and B.Cu have no plane.

The plane beside each layer: F.Cu and In2 have In1 (supply). In3 has In4 (ground). In5 has In4 and In6 (ground). B.Cu has In6 (ground). For R10, a layer change between In3 and B.Cu goes from one ground plane to another and is judged. A change between In3 and In5 keeps In4 and is not judged. A change to or from F.Cu or In2 has a supply plane at one end and is not judged.

**Stackup.** The board file gives 35 µm copper on every layer and 0.186 mm of dielectric with εr 4.5 between every two layers. That is KiCad's default fill-in, not the fabricator's stackup; the real one is not in the file. Worked out from the file's figures with a two-dimensional field solver, 100 Ω differential needs tracks about 0.20 mm wide at a gap of 0.125 to 0.15 mm on an outer layer, and about 0.08 to 0.10 mm wide at that gap on In3 (plane 0.186 mm below, next plane 0.41 mm above). The published layout uses 0.18 mm tracks at a 0.125 mm gap on both layers. On the file's stackup that comes to about 102 to 108 Ω on F.Cu and about 77 Ω on In3: it was drawn for another stackup. So this is a board where impedance is not graded as a number. R1 grades width and gap; the note "Width, gap and impedance" reports them against the figures above.

**Figures the gates use.**

- P1 (published layout): 14.7 mm. Measured on the published layout along the track centre lines from each J1 pad centre to the IC18 pad centre; the resistor between adds nothing. It is 8.2 to 8.9 mm for the four conductors on J1's first pad row and 14.1 to 14.7 mm for the four on the second row, which are reached from behind through the bottom layer. P1 uses the longest.
- P2 (footprint): 0.59 mm, the length of a 0402 pad along the part.
- R7 (published layout): 1.0 mm. In the published layout each of IC18's four ground pads has its own via, 0.98 mm from pad centre to via centre: the via stands at the end of the 1.45 mm long pad.
- For the note on lengths: the published layout's longest route is 88.0 mm.

**High current.** None. The TMDS lines carry signal current only, and the task has no supply path. The High current gate is NA.

**NA gates.** None.
