# high-current: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (layout guides):

1. Texas Instruments, "Best Practices for Board Layout of Motor Drivers", application note SLVA959B. https://www.ti.com/lit/pdf/slva959
2. Texas Instruments, "AN-1149 Layout Guidelines for Switching Power Supplies", application note SNVA021C. https://www.ti.com/lit/pdf/snva021
3. Sierra Circuits, "Role of PCB Trace Current Capacity in Design". https://www.protoexpress.com/blog/trace-current-capacity-pcb-design/

Datasheets of the parts on the board (no gate uses them; neither gives a layout number):

4. Infineon, IPT012N08N5 datasheet, Rev. 2.1, the MOSFETs Q2–Q9.
5. Vishay, WSLP3921/WSLP5931 Power Metal Strip resistors datasheet, document 30176, the shunt R45.

## Gates

### P1. Short path between power pads

- Source: [1], section 6.3.2 "High-Current Loop Paths", page 28 (research rule R2)
- Quote: "Use correct placement to minimize the distance between components. Decreasing the trace length decreases parasitic inductance."
- Source: [3], "1. Keep high-current traces short"
- Quote: "it is critical to keep traces carrying large currents as short as possible."
- v4 (2026-12-11): a figure of This board may now carry its own band. The positive path's 28.19 mm has a band of a half (a sum up to 42.29 mm passes), because the MOSFET farthest from its terminal is far by the other three MOSFETs of its bank; the return path keeps 6.60 mm with the quarter band.
- v3 (2026-12-06): reworded. v2 failed a layout when "moving or turning a part would shorten the distance"; on an empty board a part can always move closer. No source gives a distance, so the test is the published layout's own figures: the gaps between successive pads of the path as its designers set them (This board). The MOSFET figure is a sum of two gaps, so that a layout is not held to the 0.70 mm at which the published board packs its two banks.

### P2. Bulk capacitor near the supply

- Source: [1], section 5.1 "Bulk Capacitor Placement", page 19 (research rule R13)
- Quote: "Place all bulk capacitors near the power supply module or power entry point of the board."
- v3 (2026-12-06): reworded. "Well away from its supply when there is room beside it" is replaced by the published layout's figures for the capacitor's two gaps to the supply terminals. The figures are for the smaller and the larger gap, not for a named pad, so a layout that puts the capacitor at the other terminal is judged alike.

### R1. Direct route

- Source: [2], section 5 "Traces and Ground Plane", page 2 (research rule R2)
- Quote: "Make all of the power (high current) traces as short, direct, and thick as possible."
- v3 (2026-12-06): reworded. "A shorter passage was open" is replaced by a comparison on the reviewed board alone: the copper passage against the straight gap between the same two pads, with the quarter band of general-preferences. How far apart the pads are is P1's matter; thickness is the general High current gate's.

### R2. No needless layer change

- Source: [1], section 6.3.2 "High-Current Loop Paths", page 28 (research rule R9)
- Quote: "Minimize the number of layer jumps in the high current path and use correct via sizing and numbers when jumping layers with a high current trace."
- v3 (2026-12-06): reworded; was "Few layer changes". "A change that a direct route could omit" needed a second route to compare with. The test is now an order: where both end pads of a stretch are on one layer, copper on that layer joins them. Copper on other layers, joined by vias, still adds to the path.

### R3. Via capacity at a layer change

- Source: [1], section 3.1 "Via Current Capacity", page 12, Table 3-1 (research rule R6)
- Quote: "In motor driver PCB design, multi-vias are often used for high current connections between layers. Giving proper via dimensions and quantity to achieve low resistance and longtime reliability is important."
- Quote: "Table 3-1 lists the current capacity for different via diameters for 10°C rise for a 1-oz PCB as per IPC-2152 standard."
- Table 3-1 gives 6 mil at 0.2 A, 8 mil at 0.55 A, 10 mil at 0.81 A, 12 mil at 0.84 A and 16 mil at 1.1 A.
- Also in: [1], section 6.3.2, page 28: "use correct via sizing and numbers when jumping layers with a high current trace."
- Source: [2], section 5, page 2: the stricter figure, not used
- Quote: "It is good practice to use one standard via per 200 mA of current if the trace will need to conduct a significant amount of current from one plane to the other."
- v3 (2026-12-07): the gate now judges a stretch only where the layout has a track or fill of its net on another layer. Before, a layout with too little copper on one layer and no vias failed High current and then R3 as well, for vias that no layer change called for: one fault counted twice. No layout that failed before passes now, because such a layout still fails High current.
- v3 (2026-12-06): kept. The number is a rule of thumb from general guidance, and of the two the sources give, the table is the more lenient, as general-preferences asks. Three things are now said outright: how much current crosses (the stretch's current less what the pads' own layer carries at the band of the High current gate), which vias count at an end (those nearer to that end pad), and that stretches sharing an end pad share its vias.

### R4. Several vias at a bulk capacitor pad

- Source: [1], section 5.1 "Bulk Capacitor Placement", page 19 (research rule R13)
- Quote: "TI recommends that each bulk capacitor have multiple vias connecting the pad to the respective power plane."
- v3 (2026-12-06): kept; was v2 R5. It is a count that general guidance gives ("multiple": at least two), and it applies only where a pad reaches its plane through vias.

### R5. Solid bonds at thermal vias

- Source: [1], section 2.4 "Thermal Via Connections", pages 9–10 (research rule R11)
- Quote: "Thermal relief connections should not be used for thermal vias because the path for heat to flow from the top plane through the via to the bottom plane is constricted."
- Quote: "However, power applications, such as motor drivers, require that these vias be directly bonded to the plane for optimal thermal performance between layers."
- v4 (2026-12-11): was R6, unchanged in its words. It moved up when R5, "Via rows leave the planes open", was removed: on this board no pad is on `GND`, so the slots that gate failed carry no return current, and a fill narrowed by vias is judged by the High current gate.
- v3 (2026-12-06): kept; was v2 R7. An order test: copper all round, not spokes. This board names the thermal pads and their vias.

## Notes

- Path lengths: [1], section 6.3.2, page 28, and [2], section 5, page 2 (quoted under P1 and R1).
- Copper carrying the current: [3], "Highlights" (research rule R10). Tracks and pours are both in the guideline.
- Quote: "High-current board designs use wider traces, heavier copper weights, polygon pours, and copper bus bars to support increased current demands."
- Via counts and sizes: [1] Table 3-1 and [2] (both quoted under R3).
- Where the vias stand: [1], section 3.1, page 12 (research rule R8). v2 gate R4, a note since v3.
- Quote: "In the case of using a copper plane as a trace, multiple vias should be located close to where current enters or exits the component pins."
- Copper around the thermal pads: [1], section 2.2, page 8, and section 2.6, page 11 (research rule R12). v2 gate R8, a note since v3.
- Quote: "A best practice is to include a wide exit path from the copper fill underneath the driver into a wide, high surface area plane."

## Dropped in v3, and why

- v2 R4, "Plane vias close to the power pads". The source says "close" and gives no figure. What goes wrong when the vias stand far from the pad is that the copper between pad and vias must carry the whole current, and the general High current gate already measures that copper. A published figure for "close" would need a rule for which vias are "needed", which two reviewers would not apply alike. It is a note now.
- v2 R8, "Wide exit from a thermal pad". The source writes it for heat leaving a driver IC's thermal pad into a ground plane. On this board the thermal pads are on the current path, where the High current gate judges the copper that leaves them, and no general figure says what "wide" is for heat. It is a note now.

## Left out, and why

- Width per ampere, the temperature-rise formula and its constants, the narrowest copper on each stretch (research rules R1, R3, R4, R5): the general High current gate of `general-preferences.md`. This verifier does not repeat them. This board names the stretches, the current to grade at and the copper thickness.
- Equal sharing between MOSFETs in parallel: no saved general source states a layout rule for it.
- The datasheets of the MOSFETs [4] and the shunt [5] give no layout number, and a number that only a part's datasheet gives is never a gate's number.
