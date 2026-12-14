The circuit is the pack-current measurement of a battery management board: a shunt, an input filter and the battery monitor that reads the shunt's voltage. The board carries six parts.

- R45 is the shunt, 300 µΩ, in a four-terminal footprint. Pads 1 and 4 are the current pads (5.60 × 8.80 mm). Pads 2 and 3 are the sense pads (1.40 × 0.40 mm). Each sense pad lies in a notch of a current pad, 0.20 mm from it, and points toward the middle of the shunt. The two sense pads are 6.60 mm apart centre to centre, and 5.20 mm apart at their inner ends.
- U4 is the battery monitor (BQ76952, TQFP-48), the amplifier of the criteria. It is the anchor, on the front. Its sense inputs are pin 18 (SRP) and pin 20 (SRN). Pin 19 lies between them and has no net.
- R19 and R20 (100 Ω each) are the series resistors of the filter. C27 (100 pF) and C28 (100 nF) are the capacitors between the lines.

The nets in scope are the four of the sense lines. The positive line is `/BQ76952/SHUNT_P` (R45 pad 2 to R19 pad 1) and then `/BQ76952/SRP` (R19 pad 2, C27 pad 1, C28 pad 1, U4 pin 18). The negative line is `/BQ76952/SHUNT_N` (R45 pad 3 to R20 pad 1) and then `/BQ76952/SRN` (R20 pad 2, C27 pad 2, C28 pad 2, U4 pin 20).

Pads without a net: the two current pads of R45, and the other 46 pins of U4. The pack current's path went to parts that are not on this board, so there is no load path here.

Planes on the starting board: `GND` on all four copper layers, each cut to where it lay on the published board. Left of x = 188 no layer has `GND` fill above y = 64 (y grows downward): that is the upper left of the board, where the published board had its battery pours. The published layout puts the shunt R45 there, at (163.5, 57.0), 22 mm above U4, so the shunt, and anything routed from it down to y = 65, has no plane on any layer. Below that line the layers differ. On F.Cu the fill begins at y = 65.0 to 65.5 there and lies around U4 and around the place where the published layout has the filter parts (y 66 to 72, above U4); it keeps 0.5 mm clear of other copper. On In1.Cu the fill begins at the same height and lies under U4 and under that place. On In2.Cu, left of x = 179.3, the fill begins at y = 82.9: of U4 only the row of pins at y = 83.16 stands over it. On B.Cu the fill near U4 lies below and to the right of a line from (160.3, 84.5) to (179.5, 65.5), which crosses U4, and reaches right as far as x = 178; the area above and to the left of U4 has no B.Cu fill. No pad of the six parts is on `GND`.

The stackup in the board file: four copper layers, each 0.07 mm thick. F.Cu to In1.Cu is 0.14 mm of prepreg, In1.Cu to In2.Cu 1.0 mm, In2.Cu to B.Cu 0.14 mm of core; εr 4.5; 1.58 mm in all. No gate of this skill needs more of it. The board's minimum clearance and minimum track width are both 0.20 mm.

Figures the gates use:

- P1, a published figure: 5.71 mm. In the published layout the filter pad farthest from its amplifier pin is R20 pad 2, 5.71 mm from U4 pin 20, pad edge to pad edge (R19 pad 2 to pin 18 is 5.57 mm; the capacitors are nearer). No filter part may be farther from its pin than this.
- R2, the pair gap, from the board: 0.80 mm, the gap between the two pads of C27 and of C28 (0603 footprints). The pair lands on these pads, so it need not be wider. With the band, tracks up to 1.00 mm apart count as side by side.
- R2, the length run alone, a published figure: 4.46 mm. In the published layout the positive line is 12.81 mm from R45 pad 2 to R19 pad 1, of which 8.35 mm runs side by side with the other line: 3.33 mm goes to bringing the line from its sense pad to the pair, and 1.13 mm to reaching the resistor's pad. The negative line has 4.25 mm alone of 12.60 mm. Lengths are along the track centrelines from pad centre to pad centre; the side-by-side length is what `measure.py coupled` reports for the two nets.
- R4: U4 pin 19, between pins 18 and 20, does not count as lying between the pair.
- R5, a published figure: 20.57 mm. In the published layout each sense line is 20.57 mm long from the shunt's sense pad to the amplifier's pin (positive: 12.81 mm to R19 and 7.76 mm from R19 to pin 18; negative: 12.60 mm to R20 and 7.97 mm from R20 to pin 20), pad centre to pad centre along the tracks.

For R1: the sense pads are R45 pads 2 and 3, and the current pads are R45 pads 1 and 4.

High current: no path on this board carries high current. The pack current flows through R45's current pads, and they have no net here. The sense lines carry only the monitor's input current. The High current gate is NA.

No gate of the skill is NA on this board.
