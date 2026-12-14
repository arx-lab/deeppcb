The circuit is the power path of a battery management board: the battery current passes two banks of MOSFETs on its way to the pack terminal and comes back through a shunt. The board carries 15 parts.

- P1 (`/BAT+`) and P2 (`/BAT-`) are the battery terminals, P3 (`/PACK+`) and P4 (`/PACK-`) the pack terminals: M5 screw terminals, each one round pad of 10 mm on F.Cu. P1 is the anchor.
- Q2–Q5 are the charge bank and Q6–Q9 the discharge bank, four MOSFETs (IPT012N08N5) in parallel each. Pad 2 is the source (8.0 × 2.8 mm), pad 3 the drain, pad 1 the gate. The sources of Q2–Q5 are on `/BAT+`, the sources of Q6–Q9 on `/PACK+`, and all eight drains on the common node `/CHG+`.
- R45 is the 300 µΩ shunt in the return: pad 4 on `/PACK-`, pad 1 on `/BAT-` (5.6 × 8.8 mm each).
- C39 is the input bulk capacitor (47 µF electrolytic) across the battery terminals: pad 1 on `/BAT+`, pad 2 on `/BAT-`.
- P5 is a solder pad (5 × 6 mm) on `/CHG+`.

The nets in scope are `/BAT+`, `/CHG+`, `/PACK+`, `/PACK-` and `/BAT-`. Pads without a net: the gate pad 1 of each MOSFET, and the two sense pads 2 and 3 of R45, which lie in notches of its current pads.

The thermal pads, for R5: the drain pad 3 of each MOSFET is its thermal pad, 10.1 × 8.0 mm on F.Cu with a like pad on B.Cu. The footprint has 42 plated holes in it (0.30 mm drill, 0.60 mm pad) through all four layers. These are the thermal vias. They are pads of the footprint, so a fill joins them solidly or through spokes as the fill's pad connection is set.

Planes on the starting board: `GND` on all four copper layers. On F.Cu, In2.Cu and B.Cu it is cut to where it lay on the published board. The published layout has the 15 parts within x 82.5 to 185.0, y 52.0 to 106.0 (y grows downward).

- In1.Cu: the whole board.
- In2.Cu: the whole board but for two areas. One lies within x 138.3 to 142.8, y 77.5 to 91.0, at the left edge of the place where the published layout has C39. The other is x 154.7 to 163.4, y 88.9 to 97.9, where the published layout has no part.
- F.Cu: the board right of x = 126 (right of x = 110 below y = 108.5). The edge x = 126 crosses the left end of the anchor P1 and of the places where the published layout has Q2 and Q6. The published layout has P4, R45, P2 and C39 right of it and the other eight parts left of it, where F.Cu has no plane. Between x = 126 and x = 195 the plane has no fill in an irregular area within x 145.5 to 163.6, y 84.9 to 98.1 (below and to the right of the place of C39), in one within x 149.5 to 163.7, y 100.0 to 104.9, and in two strips: x 179.6 to 185.4 from y 67.6 to 99.6, and x 187.3 to 193.1 from y 65.4 to 101.6.
- B.Cu: a band below y = 103 across the board and, above it, the area right of a stepped edge from (145.5, 103) by way of (145.5, 95.3), (155.0, 90), (155.0, 84.5) and (160.3, 84.5) to (179.5, 65.5); above y = 65.5 only right of x = 188.5. In that area it has no fill in a patch within x 154.5 to 163.3, y 88.7 to 98.1, and in two strips: x 178.1 to 186.4 from y 67.5 to 99.5, and x 187.0 to 195.5 from y 65.5 to 101.5. No pad of the published layout lies over B.Cu `GND`.

No pad of the 15 parts is on `GND`. The starting board has no fill on any of the five nets in scope: every pour on them is the layout's work.

The stackup in the board file: four copper layers, each 0.07 mm thick (about 2 oz). F.Cu to In1.Cu is 0.14 mm of prepreg, In1.Cu to In2.Cu 1.0 mm, In2.Cu to B.Cu 0.14 mm of core; 1.58 mm in all. The board's minimum clearance, track width, via diameter and hole are all 0.20 mm.

High current, for the general High current gate and for R1 to R3. The published project rates this board for 70 A to 100 A of continuous pack current, depending on the MOSFETs and the heat sink. The circuit shows the scale: four 1.2 mΩ MOSFETs in parallel in each bank, a 300 µΩ shunt, M5 terminals. Grade at 70 A, the low end of the rating, on copper 0.07 mm thick, and give the result at 100 A in a note. The stretches of the path:

- `/BAT+`: from P1 pad 1 to source pad 2 of each of Q2–Q5. 70 A leaves P1; with equal sharing 17.5 A enters each source.
- `/CHG+`: from drain pad 3 of each of Q2–Q5 to the drain pads 3 of Q6–Q9. 17.5 A per MOSFET, 70 A between the banks.
- `/PACK+`: from source pad 2 of each of Q6–Q9 to P3 pad 1. 17.5 A from each source; 70 A enters P3.
- `/PACK-`: from P4 pad 1 to R45 pad 4, 70 A.
- `/BAT-`: from R45 pad 1 to P2 pad 1, 70 A.

Not on the path: both pads of C39 (a capacitor passes no direct current) and P5 (no current is stated for it).

Figures the gates use, all measured pad edge to pad edge on the published layout:

- P1, positive path, a published figure: 28.19 mm, with a band of a half: a sum up to 42.29 mm passes. For each MOSFET add two gaps: from its source pad 2 to the pad of the terminal on the same net (P1 for Q2–Q5, P3 for Q6–Q9), and from its drain pad 3 to the nearest drain pad 3 of the other bank. In the published layout the largest sum is 27.49 mm + 0.70 mm, at the MOSFET farthest from its terminal; the smallest is 3.35 mm + 0.70 mm. Every MOSFET's sum is judged against 28.19 mm. The band is wider than the quarter because the MOSFET farthest from its terminal is far by the other three MOSFETs of its bank, which stand between with the same claim; a half (14.10 mm) lets the terminal stand about one MOSFET pitch (12.0 mm between MOSFET centres) farther along its bank than in the published layout.
- P1, return path, a published figure: 6.60 mm. Add the gap from P4 pad 1 to R45 pad 4 and the gap from R45 pad 1 to P2 pad 1. In the published layout each is 3.30 mm.
- P2, published figures: 11.89 mm for the smaller gap and 35.85 mm for the larger. The two gaps are from C39 pad 1 to P1 pad 1 and from C39 pad 2 to P2 pad 1. In the published layout the capacitor stands 11.89 mm from P1 and 35.85 mm from P2.

R4 is NA where neither pad of C39 reaches its net through vias, that is, where both are joined to their terminals' copper on the capacitor's own layer. No other gate of the skill is NA on this board.
