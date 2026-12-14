# gate-drive: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (layout guides and application notes about the technique):

3. Texas Instruments, "Best Practices for Board Layout of Motor Drivers", application note SLVA959B. https://www.ti.com/lit/pdf/SLVA959
4. onsemi, "Design and Application Guide of Bootstrap Circuit for High-Voltage Gate-Drive IC", application note AN-6076/D. https://www.onsemi.com/pub/collateral/an-6076.pdf
6. Texas Instruments, "Fundamentals of MOSFET and IGBT Gate Driver Circuits", application report SLUA618A (March 2017, revised October 2018). A general text on gate drive, not about one chip. https://www.ti.com/lit/pdf/slua618
7. Texas Instruments, "Bootstrap Circuitry Selection for Half-Bridge Configurations", application note SLUA887A (August 2018, revised September 2023). https://www.ti.com/lit/pdf/slua887

Datasheets (a second voice only; no gate rests on one alone, and no number of a gate comes from one):

1. Texas Instruments, "UCC27211 120V, 3.7A/4.5A Half-Bridge Driver with 8V UVLO", datasheet SLUSAT7H. https://www.ti.com/lit/pdf/SLUSAT7
2. Texas Instruments, "DRV832x 6 to 60-V Three-Phase Smart Gate Driver", datasheet SLVSDJ3D. https://www.ti.com/lit/pdf/SLVSDJ3
5. Texas Instruments, "LM5107 100V / 1.4-A Peak Half Bridge Gate Driver", datasheet SNVS333F, section 10 "Layout", page 17. The driver on the `gate-drive` task's board. https://www.ti.com/lit/ds/symlink/lm5107.pdf

## Gates

### P1. Driver close to both gates

- Source: [6], section 3.2 "Bipolar Totem-Pole Driver", page 18. About separate driver stages in general.
- Quote: "Of course, they can be and should be placed right next to the power MOSFET they are driving."
- Quote: "That way the high current transients of driving the gate are localized in a very small loop area, reducing the value of parasitic inductances."
- Source: [1], section 7.4.1 "Layout Guidelines", page 21 (second voice)
- Quote: "Locate the driver as close as possible to the MOSFETs."
- Source: [5], section 10.1 "Layout Guidelines", item 4, page 17 (second voice)
- Quote: "The MOSFETs should be placed as close as possible to the gate driver."
- v3 (2026-12-06): reworded. The idea is general. The v2 test, "a move or rotation would shorten a connection", cannot be decided on an empty board. The test is now the gap from each output pin to its gate pad against the published layout's larger gap (a figure of kind 4).

### P2. Bootstrap parts at the driver

- Source: [7], section 4 "Layout Considerations for Bootstrap Components", page 7
- Quote: "This high current path includes the bootstrap capacitor, the bootstrap diode, the ground-referenced VDD bypass capacitor of the driver, and the low-side power switch. It is therefore important to reduce that path and keep that loop as small as possible."
- Quote: "The bootstrap capacitor and bypass capacitor should be placed as closed as possible to the gate driver supply pins."
- Source: [6], section 5.2.2.5 "Grounding Considerations", page 35
- Quote: "The second high current path includes the bootstrap capacitor, the bootstrap diode, the local ground referenced bypass capacitor of the driver, and the rectifier diode or transistor of the power stage."
- Quote: "Minimizing this loop area on the printed circuit board is equally important to ensure reliable operation."
- Source: [3], section 5.2 "Charge Pump Capacitor", page 19
- Quote: "Place these capacitors as close to the motor drive device as possible."
- Source: [4], "General Guidelines", "Printed Circuit Board Layout", page 12
- Quote: "The bootstrap diode as close as possible to bootstrap capacitor"
- Source: [5], section 5 "Pin Configuration and Functions", pin 8, page 3 (second voice)
- Quote: "The bootstrap capacitor should be placed as close to IC as possible."
- Source: [6], section 3.1.1 "Sizing the Bypass Capacitor", page 16, on the driver's bypass capacitor
- Quote: "This capacitor is the same as the PWM controller’s bypass capacitor in direct gate drive application because that is the capacitor that provides the gate drive current at turn-on."
- Source: [3], section 5.3.1 "Near Power Supply", page 20
- Quote: "The closer the bypass capacitor, the better (less than 0.5 cm, 0.2 in)"
- v4 (2026-12-11): reworded. The published sum of four gaps (4.67 mm) is dropped; the bootstrap capacitor is read as the high side's supply bypass ([6], [7]) and held as P3 holds the driver's: its supply connection (through the part in series) and its return connection each against the 5 mm rule of thumb of [3], and the diode's gap against the same 5 mm. That reading is our inference; no source gives the bootstrap capacitor a distance of its own.
- v3 (2026-12-06): reworded, and it takes in v2's P5 (the external bootstrap diode). Both are general: the bootstrap capacitor, the part in series with it and the diode form one loop at the driver, which [6] and [7] ask to keep small. The v2 tests ("room closer", "an avoidable gap") cannot be decided on an empty board. The test is now one sum of gaps around that loop, with the diode's cathode counted to the nearest pad of its net, against the published layout's sum (kind 4).

### P3. Supply bypass at the driver

- Source: [3], section 5.3.1 "Near Power Supply", page 20
- Quote: "recommends placing capacitors as close as possible to the power input pins of the device and ground pins."
- Quote: "The closer the bypass capacitor, the better (less than 0.5 cm, 0.2 in)"
- Source: [6], section 3.1 "PWM Direct Drive", page 16
- Quote: "this capacitor must be placed close, preferably directly across the bias and ground connection of the driver."
- Source: [4], "Printed Circuit Board Layout", page 12
- Quote: "Placement and routing for decoupling capacitor and gate resistors as close as possible to gate drive IC"
- Source: [5], section 5, pin 1, page 3 (second voice)
- Quote: "Locally decouple to VSS using low ESR/ESL capacitor located as close to IC as possible."
- v3 (2026-12-06): reworded. The 5 mm is a rule of thumb from a general guide ([3]), a figure of kind 3 with the band of general-preferences. It now holds for both pads, the supply pad to the supply pin and the ground pad to the ground pin, as [3] and [6] name both connections. The two v2 clauses that asked whether "an open place would shorten" a gap and whether the orientation "needlessly lengthens" the ground connection are gone: they cannot be decided on an empty board.

### P4. Bridge bypass at the switches

- Source: [3], section 5.3.3 "Near Switch Current Source", page 21
- Quote: "Ideally, place the capacitors as close as possible to the source of the switching currents, in this case, the motor and MOSFETs."
- Quote: "Any additional parasitic inductance between the capacitance and the source of the switching current decreases their effect."
- Source: [5], section 10.1, item 2, page 17 (second voice)
- Quote: "a low ESR electrolytic capacitor must be connected between MOSFET drain and ground (VSS)."
- v3 (2026-12-06): reworded. The idea is general: the bypass across the rails closes the power loop at the two switches. The v2 tests ("an open position would shorten either connection", "when an open position gives it a connection on one layer") cannot be decided on an empty board. The test is now the sum of the nearest ceramic capacitor's two gaps against the published layout's sum (kind 4). How its negative pad reaches the low-side source, and where the other capacitors stand, is a note.

### P5. Switches close together

- Source: [4], "Printed Circuit Board Layout", page 12
- Quote: "Consider co-locating both power switches to reduce track length"
- Source: [3], section 6.3.2 "High-Current Loop Paths", page 28
- Quote: "Use correct placement to minimize the distance between components. Decreasing the trace length decreases parasitic inductance."
- v4 (2026-12-11): the clause that no pad of another part lies between the two bodies is kept, but the pads of the capacitors across the bridge rails, of the snubber, and of each MOSFET's series gate resistor and turn-off diode are now allowed there. Those parts close the power loop that P4's source asks to keep short ([3], section 5.3.3, quoted under P4); the gap between the bodies stays hard.
- v3 (2026-12-07): the test is now the gap between the two MOSFET bodies, less than the width of one body (from the footprint, hard), with no pad of another part between them. The published figure for the gap between the source pad and the drain pad (3.18 mm) could be met only with the lead rows facing each other and interleaved. Two MOSFETs side by side, the ordinary way to give both tabs one heat sink, are co-located as [4] asks and could never meet it. The power loop stays held by P4 and R3. The pad gap is now a note. The published arrangement is the electrically tighter one; this was accepted on 2026-12-07.
- v3 (2026-12-06): was P6, reworded. General for every half bridge. The v2 test, "an open placement or turn of either switch would shorten that gap", is replaced by the gap between the high-side source pad and the low-side drain pad against the published layout's gap (kind 4).

### R1. Short gate loops

- Source: [3], section 4 "General Routing Techniques", page 16
- Quote: "Make gate drive traces wide and as short in length as possible."
- Source: [6], section 5.2.2.5, page 35
- Quote: "The first focus is to confine the high peak currents of the gate in a minimal physical area."
- Quote: "All three loops carrying the gate drive currents have to be minimized on the printed circuit board."
- Source: [2], section 11.1 "Layout Guidelines", page 75 (second voice). It names the same two loops the gate measures.
- Quote: "Minimize the loop length for the high-side and low-side gate drivers."
- Source: [6], section 2.8 "Effects of Parasitic Components", page 14
- Quote: "Fortunately, the otherwise very high Q resonance between CISS and LS is damped or can be damped by the series resistive components of the loop, which include the driver output impedance, the external gate resistor, and the internal gate mesh resistor."
- v4 (2026-12-11): the published loop lengths stay (29.41 mm and 35.44 mm), and the gate now has its own band of a half in place of the quarter, so a loop passes up to 44.12 mm and 53.16 mm. No source gives a length, and [6] says the loop's resistance damps the ringing; the band is our own. The How to grade sentence on the band now lets a gate set a band of its own or call its limit hard.
- v3 (2026-12-06): reworded. The idea is general. The v2 test, "a detour when a shorter route between its pads was open", is replaced by the routed length of each whole loop, out through the gate resistor and back from the source to the driver's return pin, against the published layout's length for that loop (kind 4).

### R2. Gate beside its own return

- Source: [3], section 4, page 16
- Quote: "Route the signal trace of the high-side gate and the switch node trace as close as possible to minimize inductance, loop area, and the possibility of noise caused by dv/dt switching."
- Source: [6], section 3.1, page 16
- Quote: "This distance introduces a parasitic inductance due to the loop formed by the gate drive and ground return traces, which can slow down the switching speed and can cause ringing in the gate drive waveform."
- v3 (2026-12-06): reworded. The idea is general: a gate lead and its return are routed as a pair, or the gate runs over its return plane. The v2 test, "the paths separate for a stretch where they could run together", cannot be decided. The test is now a distance at every point of the outgoing leg to the nearest copper of the return net on any layer, against a figure of the board itself (kind 2): the distance between the centres of the MOSFET's gate pad and source pad. The two legs end on those pads, so a layout need never spread them wider. No general source gives a number for "as close as possible", and this one is lenient.

### R3. Direct switch-node connection

- Source: [4], "Printed Circuit Board Layout", page 12
- Quote: "Direct tracks between switches with no loops or deviation"
- Source: [3], section 6.3.2, page 27
- Quote: "Best practice is to minimize the length and maximize the width of the copper plane connection and using MOSFET packages with minimum parasitic inductance."
- v3 (2026-12-06): was R4, reworded. General. The v2 test, "a loop or detour when a shorter way was open", is replaced by a comparison: the shortest passage through switch-node copper between the two pads, against the straight distance between them, with a band of a quarter.

### R4. No via between bypass and driver

- Source: [3], section 5.3.1, page 20
- Quote: "Do not place a via between the bypass capacitor pin and the IC supply or ground pin."
- v3 (2026-12-06): was R5, kept. General practice for any bypass capacitor, and its test is an order that can be read from the board.

### R5. Short bootstrap return

- Source: [3], section 5.3.1 "Near Power Supply", page 20
- Quote: "The closer the bypass capacitor, the better (less than 0.5 cm, 0.2 in)"
- Source: [7], section 4 "Layout Considerations for Bootstrap Components", page 7
- Quote: "The bootstrap capacitor and bypass capacitor should be placed as closed as possible to the gate driver supply pins."
- v4 (2026-12-11): new. P2 measures gaps and cannot see a track, so the routed length of the bootstrap capacitor's return connection is judged here, against the 5 mm of [3] for a bypass capacitor with this gate's own band of a half (7.5 mm). Holding a routed length against that figure, and the band, are our own choice; no source gives a routed length.

## Notes

- Driver returns. The one source that asks for a return of its own is a datasheet ([1], section 7.4.1, page 21). Another datasheet ([2], section 11.1, page 75) returns the low side to the power-ground pin, and the general text ([6], section 5.2.2.5, page 35) refers the low side of the driver to power ground. See "Dropped in v3" below.
  - Quote: "The GND trace from the driver goes directly to the source of the MOSFET but should not be in the high current path of the MOSFET(S) drain or source current."
  - Quote: "then follows the low-side MOSFET source back to the PGND pin"
  - Quote: "the low side portion of the IC should be referenced to power ground"
- Turn-off branches. No source gives a test; they are reported so that a long branch is seen.
- Gate widths and layer changes. [3], section 4, page 16; [6], section 3.1, page 16; [2], section 11.1, page 75. The figures differ and one is a datasheet's, so nothing is graded.
  - Quote: "Start with a trace width of 20 mils for at least a 1 oz copper, more if required by high currents."
  - Quote: "To reduce the inductance linked to the gate drive connection, a wider PCB trace is desirable."
  - Quote: "layer changes and vias should be avoided"
- Other capacitors across the rails. [3], section 5.3.3, page 21 (quoted under P4). Only the nearest ceramic capacitor is graded.
- Snubber. No saved source gives a rule for its place.

## Dropped in v3, and why

- Driver returns at the sources (v2's R3). It asked that each driver return reach its source pad on copper of its own, apart from the switched current. Its only source is the UCC27211 datasheet ([1]). The DRV832x datasheet ([2]) returns the low side to the power-ground pin, the general text [6] refers the low side of the driver to power ground, and no general guide asks for a return of its own. The board's own driver, the LM5107, has one VSS pin that is both the supply ground and the low-side return. A designer would not be held to it untold. Now a note. The length of each return still counts in R1, and its place beside the gate in R2.
- External bootstrap diode at the capacitor (v2's P5). Not lost: folded into P2.
- Gate widths, layer changes and driver inputs: as in v2, not gates. On this board the driver's inputs have no net.
