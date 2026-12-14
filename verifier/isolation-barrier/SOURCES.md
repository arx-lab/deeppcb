# isolation-barrier: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (guides to laying out an isolation barrier, for any isolator):

1. Texas Instruments, "Digital Isolator Design Guide", application note SLLA284G. https://www.ti.com/lit/pdf/slla284
2. Texas Instruments, "Low-Emission Designs With ISOW7841 Integrated Signal and Power Isolator", application report SLLA368C. https://www.ti.com/lit/pdf/slla368 Written around one family of integrated converters; only its general sentences are used for gates.
3. Skyworks, "AN583: Safety Considerations and Layout Recommendations for Digital Isolators", Rev. 0.3. https://www.skyworksinc.com/-/media/Skyworks/SL/documents/public/application-notes/AN583.pdf
6. Texas Instruments, "Best Practices for Board Layout of Motor Drivers", application note SLVA959B. https://www.ti.com/lit/pdf/SLVA959 Only its general sentences on bulk and bypass capacitors are used. Added for v4.
7. Texas Instruments, "ESD Protection Layout Guide", application note SLVA680A, revised April 2022. https://www.ti.com/lit/pdf/slva680 Added for v4.

Datasheets. A second voice only; no gate rests on one alone, and none of their numbers is a gate's number:

4. Texas Instruments, "ISO7740, ISO7741, ISO7742" digital isolator datasheet SLLSEP4K. https://www.ti.com/lit/ds/symlink/iso7741.pdf Not a part on the task's board; its note on mounting pads is general.
5. Mornsun, "E_S-2WR2 & F_S-2WR2 series" DC/DC converter datasheet, 2024.09.09-A/9. The datasheet of the task's converter, DCDC1 (F0505S-2WR2). https://www.mornsun-power.com/public/uploads/pdf/F_S-2WR2.pdf It gives no clearance, creepage or layout distance for the board.

## Gates

### P1. Each part on its own side
- Source: [3], introduction, page 1 (research rule R2)
- Quote: "high voltage circuits (i.e., circuits with >30 VAC) must be physically separated from the safety extra-low voltage circuits (SELV is a circuit with <30 VAC) by a certain distance (creepage/clearance)."
- Source: [2], section 4 "Interlayer Side 1-to-Side 2 Capacitor", page 6
- Quote: "Because of system isolation, PCB layers are separated into two groups: side 1 layers (forming signal1, GND1, and VCC1) and side 2 layers (forming signal2, GND2, and VCC2)."
- v3 (2026-12-06): new. In v2 the parts stood near their places already, so no gate asked which side a part goes on. On the empty board the layout decides it, and it is the first thing a designer settles at a barrier: each circuit's parts on its own side, and only the isolating parts across. The test is an order: no pad beyond the gap on the side that is not its net's.

### P2. Bypass capacitors at the converter
- Source: [3], section 3.1.3 "Use these Routing Guidelines", page 8
- Quote: "The capacitors should be placed as close as possible to the package."
- Quote: "Place bulk capacitors (10 µF) close to power components."
- Source: [1], section 4.6 "Routing", page 15
- Quote: "Place bulk capacitors, (i.e., 10 μF), close to power sources, such as voltage regulators or where the power is supplied to the PCB."
- Source: [1], section 4.8 "Decoupling Capacitors", page 18
- Quote: "Therefore, to provide sufficient low impedance at low frequencies, place 1-μF to 10-μF tantalum capacitors at the output of voltage regulators and at the point where power is supplied to the PCB. For the higher frequency range, place several 0.1-μF or 0.01-μF ceramic capacitors next to every high-speed switching IC."
- Source: [6], section 5.1 "Bulk Capacitor Placement", page 19
- Quote: "Place all bulk capacitors near the power supply module or power entry point of the board."
- Source: [6], section 5.3.1 "Near Power Supply", page 20
- Quote: "Connect larger-value capacitors after the smaller ones because as the value of the capacitor increases the inductance becomes more negligible."
- Source: [7], section 2.1 "Optimizing Impedance for Dissipating ESD", page 4, on where the TVS diode goes. For the note on the order at the input.
- Quote: "This is accomplished by placing the TVS as near to the ESD Source as the PCB design rules allow while placing the Protected IC far away from the TVS, for example near the middle of the PCB."
- v4 (2026-12-11): reworded. C19 keeps the published 3.56 mm, and so does the bulk capacitor C26 unless another part on the same net stands between it and the pin; then its yardstick is 15.28 mm, our own figure (the published 3.56 mm plus the footprint lengths of D11 and of a capacitor across the barrier), since [1] and [6] place bulk capacitors for low-frequency duty and the small ceramic capacitors next to the chip. Which part stands first at the input is a note, not graded: [7] puts the TVS diode toward where the supply comes in, and the task's board has no supply on it.
- v3 (2026-12-06): reworded; it was P1 in v2. The v2 test, "farther than an open site would put it", cannot be decided on an empty board. The guides say "close" and give no distance, so the yardstick is the published layout's own: its input capacitor C26 is 3.56 mm from the converter's input pin, and that figure serves both capacitors (the output capacitor is nearer in the published layout). The v2 quotes from the ISO7741 datasheet and the ISOW7841 report were about those chips; the two general guides above replace them.

### R1. Clear space under the bridging parts
- Source: [1], section 4.3 "Creepage Distance", page 11, and Figure 4-1, page 10 (research rule R1)
- Quote: "Also, on all layers keep the space under the isolator free from traces, vias, and pads to maintain maximum creepage distance (see Figure 4-1)."
- Quote: "Keep this space free from planes, traces, pads, and vias"
- v3 (2026-12-06): kept. It now names every bridging part, the capacitors across the barrier as well as the converter, because the reason the guide gives (keep the creepage that the part itself gives) holds for each of them. The exception for a deliberate plane overlap went with the stitching-capacitor gates. An allowance of 0.05 mm was added, since the board's own rule areas let a zone fill reach 0.03 mm into the strip. The words about copper that was on the board before are gone: the starting board has none but the planes.

### R2. The two sides keep their distance
- Source: [3], introduction, page 1 (research rule R2)
- Quote: "If a component, such as a digital isolator, straddles this isolation barrier, it must meet those creepage/clearance requirements"
- Source: [3], section 2 "Selecting Adequate Creepage and Clearance for a Given Specification", page 4
- Quote: "A component whose package provides less is not adequate for the design."
- Source: [3], section 1, page 3, above Table 1.2. Why the figure is not a standard's number: the guide sends the reader to the standard.
- Quote: "See the specific standard for your design, as creepage requirements will vary from one standard to another. The numbers listed below provide a good rule of thumb for most standards."
- Also in: [4], section 5.6 (insulation specifications), note 1, page 10, an isolator's datasheet, as a second voice. "Care should be taken to maintain the creepage and clearance distance of a board design to ensure that the mounting pads of the isolator on the printed-circuit board do not reduce this distance."
- v3 (2026-12-06): reworded; it replaces v2 R2 (clearance through air) and v2 R3 (creepage along the board). Both compared the copper with a number from a safety standard: first the guide's 3.2 mm rule of thumb made a hard limit, then 2.5 mm from the guide's table for a 250 V system. The guide itself sends the reader to the end product's standard at its working voltage, and the board states neither, so a designer cannot know that number untold. What a designer does untold is not to make the board worse than the parts that bridge it: the figure is now the gap between those parts' own pads, read from the footprints (3.556 mm on the task's board), with the ordinary band. One gate serves for air and for surface, because without a slot the two paths are the same line; and it is measured over all layers in plan view, which the guides' "on all layers" asks for.

## Notes

- Closest approach. The measurement behind R2, given for every layer.
- What a standard would ask. [3], section 1, page 3, Table 1.2 (basic 3.2 mm, reinforced or double 6.4 mm), and section 2, page 4. Reported for the reader; the sentence quoted last under R2 is why it is not graded.
  - Quote: "The amount of creepage distance required for a given system depends on the end system’s certification standard."
- Capacitors across the barrier. v2 gate P3, a note since v3 (see below).
  - Source: [2], section 4, page 5, and section 1, page 2
  - Quote: "One way of minimizing the current loop is to include a high-voltage capacitor from side 1 to side 2 and place it as close to the IC as possible as shown in Figure 7."
  - Quote: "In discrete implementations with on-board transformers, radiated emissions are lower because of the use of high-inductance magnetic-core transformers and much lower switching frequencies."
- Capacitor distances. The measurement behind P2.
- Order at the input. [7], section 2.1, page 4 (quoted under P2). Added in v4: on the task's board the order of the bulk capacitor and the TVS diode is reported, not graded.

## Dropped in v3, and why

- v2 P2, "Smallest capacitor nearest". A general rule, but the task's board has one capacitor in each bank, so it could only be NA. A rule that no board of this skill can be judged by is not kept.
- v2 P3, "Barrier capacitor at the isolator". Its one source writes it for an integrated converter with chip-scale transformers that switches at tens of megahertz, and sets modules like the task's apart (quotes under Notes). The module's own datasheet [5] asks for no such capacitor on a 5 V model. A designer would place it close only if told. Reported as a note.
- v2 R3, "Creepage along the board". Merged into R2: it used the same standard-derived number, and on a board without a slot it measures the same line.
- v2 R4 and R5, the stitching capacitor made of overlapping inner planes. A technique for integrated converters ([2], section 4). The task's board has none, and a designer adds one only when told.
- v2 R6, R7 and R8, the signal traces at a digital isolator (short, on one layer, over a ground plane). General practice, but no signal crosses the barrier on the task's board: the converter carries power only. They can return with a task that has a digital isolator.
- The figures 3.2 mm and 2.5 mm of v2 R2 and R3: numbers of a safety standard at a voltage the board does not state. Reported in a note.
- Research R10 (45° signal bends): the general routing preferences already flag right-angle bends. Research R11 (ground stitching along board and fill edges): [2] describes shielding on its evaluation board and gives no required extent.
