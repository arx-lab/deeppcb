A 10/100 Mb/s Ethernet port. The PHY U4 (LAN8710A, a 32-pad QFN with an exposed ground pad) drives the transmit pair and reads the receive pair of the jack LAN_CON1, an RJ45 jack for Power over Ethernet with the isolation transformers inside it. So the pairs end at the jack's pads, and the board has no separate transformer. LAN_CON1 is the anchor: it is placed and locked. The layout places every other part.

The four routes, from PHY pad to jack pad, and the other pads on each net:

- Transmit +, `/TD+`: U4.29 → LAN_CON1.1; also R13.2, TVS1.3, TVS2.2
- Transmit −, `/TD-`: U4.28 → LAN_CON1.2; also R12.2, TVS1.4, TVS2.1
- Receive +, `/RD+`: U4.31 → LAN_CON1.3; also R11.2, TVS1.1, TVS3.1
- Receive −, `/RD-`: U4.30 → LAN_CON1.6; also R10.2, TVS1.5, TVS3.2

The parts:

- R10 to R13 (49.9 Ω, 0402) are the pull-up terminations of P1. Pad 2 of each is on its line; pad 1 is on the filtered rail.
- TVS1 (ESDS314, SOT-23-5) is an ESD protection array with one pad on each of the four lines and pad 2 on `GND`. TVS2 lies across the transmit pair and TVS3 across the receive pair (0402 suppressors; the schematic marks them as not fitted, but their footprints are placed and routed).
- L1 (ferrite bead, 0805) feeds the filtered rail `Net-(LAN_CON1-RCT)` from `+3.3VLAN`. The filtered rail supplies U4 pins 1 and 27 (the PHY's two analog supply pins), pad 1 of the four pull-ups and the jack's two centre taps (LAN_CON1 pads 4 and 5). `+3.3VLAN` joins only L1.1 and U4.12.
- C11, C15 and C16 (100 nF, 0402) and C13 (22 µF, 0603) stand between the filtered rail and `GND`. For P2 the supply pins are U4.1 and U4.27, and the bypass capacitors are the three 100 nF parts. The schematic draws C15 at pin 27, C16 at pin 1 and C11 at the centre taps, but the three are on one net: P2 takes whichever of them is within the distance. C13 is the rail's bulk capacitor and does not count for P2. U4.12 has no capacitor on this board and is not judged.
- R26 (12.1 kΩ, 0402) is the bias resistor: from U4.32, the bias pin, `Net-(U4-RBIAS)`, to `GND`.
- C2 (1 nF, 2 kV, 1206) bridges the shield net to `GND`. The shield net `Net-(LAN_CON1-Shield)` has the jack's two shell tabs (both numbered 0) and C2 pad 2, and nothing else.

LAN_CON1's signal pads are plated through-hole pins in two staggered rows (y = 155.81 and 158.35 mm). Pads 7 and 8 are `GND`. Pads 9 and 10 and the two large mounting pads have no net. On U4, pads 24, 25 and the exposed pad 33 are `GND`; its other pads have no net.

Nets in scope: `/TD+`, `/TD-`, `/RD+`, `/RD-`, `Net-(LAN_CON1-RCT)`, `+3.3VLAN`, `Net-(U4-RBIAS)`, `Net-(LAN_CON1-Shield)` and `GND`.

**Planes.** The board has four copper layers. The starting board has a plane on each: `GND` on F.Cu, `GND` on In1.Cu, `+3.3V` on In2.Cu and `GND` on B.Cu. No pad on this board is on `+3.3V`; it is a plane only.

No plane lies under the jack. On all four layers the planes end above the jack's pad rows, at y = 154.3 mm, and at the jack's left side, at x = 99.06 mm (99.89 mm below y = 164.7 mm). From those two lines to the board's right and bottom edges there is no plane copper on any layer. The planes keep at least 0.67 mm from the jack's two shield pads. Left of the jack all four planes run on to the board's bottom edge.

Above the jack, where the published layout puts the PHY and its parts (x = 99 to 114 mm, y = 146 to 154 mm), all four planes are filled across the board's width, apart from a notch on F.Cu (x = 100.2 to 102.1 mm, above y = 146.9 mm) and the small area on B.Cu named below. Farther from the jack `GND` has gaps on two layers. On In1.Cu an area without copper begins at y = 145.2 mm, between x = 94.7 and 113.0 mm, and runs up the board to y = 113 mm. On F.Cu a band without copper lies between x = 92.2 and 113.0 mm, from y = 144.9 mm up to between y = 135 and 143 mm. `+3.3V` on In2.Cu is filled over all of that. `GND` on B.Cu has only the small areas named below and two gaps farther up the board (at y = 130.9 to 137.8 mm and y = 114.8 to 120.4 mm).

The board keeps these areas, which hold the fill of every zone out (tracks and vias may be drawn in them):

- around the jack's signal pads: from x = 100.33 to 117.73 mm, and from y = 154.43 to 160.27 mm on F.Cu, In1.Cu and In2.Cu, or from y = 154.31 to 163.45 mm on B.Cu;
- a strip 0.6 to 1.1 mm wide along the planes' edge at the jack's left side, from y = 154.31 to 169.93 mm, on all four layers;
- five small areas: one on B.Cu beside the place of the parts (x = 91.8 to 95.5 mm, y = 150.2 to 153.8 mm), three more on B.Cu of 1.3 mm² or less (at y = 136 to 144 mm), and one on all layers far from the jack (x = 113.8 to 115.1, y = 92.0 to 97.0 mm).

Behind the pad rows (y = 160.3 to 170.2 mm, right of the strip) nothing holds fill out on F.Cu, In1.Cu and In2.Cu: the planes do not reach there, and a zone that the layout draws there fills.

For R7: under the jack (right of x = 99.06 mm and below y = 154.3 mm) the board has no plane between a track on the front and a track on the back. A crossing there is not judged. Above the jack `GND` on In1.Cu lies between the two outer layers as far up as y = 145.2 mm, unless the layout cut it. Beyond that line, where In1.Cu has no copper, only `+3.3V` on In2.Cu lies between them, and that is not ground.

For R8: C2's pads are the bridge and are not judged. The starting board has no plane or zone copper under the jack, so copper of another net that the reviewed board has there was put there by the layout.

**Stackup.** The board file gives 35 µm copper on each layer and 0.48 mm of dielectric with εr 4.5 between every two layers. That is KiCad's default fill-in, not the fabricator's stackup; the real one is not in the file. Worked out from the file's figures with a two-dimensional field solver, 100 Ω differential on an outer layer needs tracks about 0.40 mm wide at a gap of 0.15 mm. The published layout uses 0.152 mm tracks at a 0.152 mm gap, which comes to about 130 Ω on the file's stackup: it was drawn for another stackup. So this is a board where impedance is not graded as a number. R2 grades width and gap; the note "Width, gap and impedance" reports them against the figures above.

**Figures the gates use.**

- R5 (published layout): 1.2 mm. Measured on the published layout along the track centre lines: a branch is the copper from the PHY pad to the part's pad, plus the copper from the part's pad to the jack pad, less the route, halved. The four pull-up resistors hang on branches of 0.76, 0.82, 1.15 and 1.19 mm, each through one via to the other side of the board; TVS2's two pads on branches of 0.63 and 0.73 mm. The route passes through the pads of TVS1 and TVS3. R5 uses the longest. With the gate's band of a half, a branch up to 1.8 mm passes.
- P1 (10 mm), P2 (7 mm), R1 (50.8 mm), R3 (6 mm), R6 (0.762 mm) and R8 (0.508 mm) are rules of thumb, not figures from this board.
- For the note on pair measurements: in the published layout the transmit routes are 23.07 and 23.10 mm with two vias each, and the receive routes 11.97 and 11.94 mm with none.

**High current.** None. The filtered rail supplies a 10/100 PHY's analog pins, four 49.9 Ω pull-ups and the transformer centre taps, of the order of 0.1 A. The 2 A in L1's value is the bead's own rating, not a load, and the jack's power contacts have no net on this board. The High current gate is NA.

**NA gates.** None.
