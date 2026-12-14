Byte lane 0 of the memory bus between the FPGA U3 (a 484-ball package with 1.0 mm pitch) and the memory socket J9 (a 260-contact SO-DIMM socket for a plug-in LPDDR4 module). J9 is the anchor: it is placed and locked. The layout places U3. Every net of the lane has two pads, one on U3 and one on J9. There are no termination parts.

The nets of the lane, with their pads on U3 and on J9:

- data: `DQ00_A` (U3.L1, J9.203), `DQ01_A` (U3.K2, J9.205), `DQ02_A` (U3.K1, J9.207), `DQ03_A` (U3.K3, J9.209), `DQ04_A` (U3.R1, J9.187), `DQ05_A` (U3.P2, J9.189), `DQ06_A` (U3.P1, J9.191), `DQ07_A` (U3.N2, J9.193)
- mask: `DMI_0A` (U3.M3, J9.197)
- strobe pair: `DQ_S0_P` (U3.M2, J9.201) and `DQ_S0_N` (U3.M1, J9.199)

These eleven nets are the nets in scope. All other pads of U3 and J9 have no net. The lane's eleven balls on U3 lie in the three outer rows of one side of its ball field. The lane's pads on J9 are in one row, 0.5 mm apart, at the lower edge of J9's pad field (y = 79.72 mm). The board gives no lengths inside the FPGA's package or the socket, so the lengths compared are those on the board.

**Planes.** The board has eight copper layers: F.Cu, In1.GND, In2.Cu, In3.GND, In4.VCC, In5.Cu, In6.VCC, B.Cu. The starting board has planes on all six inner layers:

- In1.GND and In3.GND: `GND` over the whole board.
- In2.Cu: `GND` over the whole board, except a window without copper from x = 156.6 to 171.0 mm and y = 71.4 to 88.4 mm (an area that the board keeps to hold fill out; it is not a void that the layout made).
- In4.VCC: three parts. `1V8_SYS` lies under a stepped upper edge: y = 78.2 mm from x = 115.0 to 147.8 mm (with a tab up to y = 66.1 mm at x = 129.4 to 134.8 mm), y = 98.75 mm as far as x = 164.6 mm, y = 90.6 mm as far as x = 172.0 mm, then y = 85.75 mm as far as x = 181.8 mm. Its lower edge is at y = 109.0 mm. Above that edge, from x = 141.6 to 181.9 mm and up to y = 57.4 mm, the layer has no copper. `GND` fills the rest of the layer, around both.
- In5.Cu: `3V3_SYS` over the whole board.
- In6.VCC: `GND`, with four areas without copper: from x = 127.4 to 172.7 mm between y = 84.4 and 100.65 mm; from x = 133.7 to 148.3 mm between y = 100.1 and 114.9 mm; a column at the board's left side, mostly from x = 108.3 to 122.3 mm, between y = 53.4 and 129.4 mm; and the board's lower right corner, right of x = 186.4 mm and below y = 98.1 mm.
- F.Cu and B.Cu have no plane.

Where these lie. The lane's pads on J9 are at x = 165.5 to 171.0 mm, and the published layout puts U3 straight below them (its body from x = 156.5 to 181.6 mm and y = 83.5 to 108.5 mm, the lane's balls at y = 85.5 to 87.5 mm). Between J9's lane pads and that place: In1.GND and In3.GND are filled; In2.Cu has its window; In4.VCC has no copper; In5.Cu is filled; In6.VCC has `GND` down to y = 84.4 mm and no copper from there to y = 100.65 mm, except right of x = 172.7 mm.

The plane beside each layer a lane can use: F.Cu has `GND` on In1.GND, everywhere. B.Cu has `GND` on In6.VCC, but only where In6.VCC has copper. A track on In2.Cu inside the window lies between the `GND` planes on In1.GND and In3.GND. A track on In4.VCC inside its area without copper lies between `GND` on In3.GND and `3V3_SYS` on In5.Cu.

These areas without copper are the starting board's, and R6 does not fault the planes for them. R6 judges where the lane's tracks run, against the planes as they are: a track that leaves the copper of the plane beside it at the edge of such an area, with no plane copper on its other adjacent layer, does not have its plane from one end to the other.

**Stackup.** The board file gives 35 µm copper on every layer and 0.186 mm of dielectric with εr 4.5 between every two layers. That is KiCad's default fill-in, not the fabricator's stackup; the real one is not in the file. Worked out from the file's figures, a 50 Ω line on an outer layer would be about 0.32 mm wide. The published layout uses 0.182 mm tracks for the data lines and the strobe (0.15 mm for the mask line), which comes to about 65 Ω on the file's stackup: it was drawn for another stackup, and a 0.32 mm track would not pass between the balls or the socket pads. So this is a board where impedance is not graded as a number. No gate judges track width; the note "Width and spacing" reports it.

**Figures the gates use.** R1 and R2 use rules of thumb (1.27 mm and 0.508 mm), not figures from this board. For the notes: in the published layout the eleven nets run on F.Cu without vias and are 8.83 to 8.88 mm long, the two strobe legs 8.85 and 8.83 mm; U3's first ball row is 5.5 mm from the end of J9's pads; the turns of the meanders are 0.31 to 0.37 mm apart, centre to centre.

**High current.** None. The lane carries signals only. The High current gate is NA.

**NA gates.** None.
