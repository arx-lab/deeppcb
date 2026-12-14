# esd-protection: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (layout guides and application notes about the technique):

1. Texas Instruments, "ESD Protection Layout Guide", SLVA680A, revised April 2022. https://www.ti.com/lit/pdf/slva680
2. STMicroelectronics, "ESD protection of STM32 MCUs and MPUs", AN5612, Rev 1, June 2022. https://www.st.com/resource/en/application_note/an5612-esd-protection-of-stm32-mcus-and-mpus-stmicroelectronics.pdf
3. ROHM, "PCB Layout for TVS Diodes", application note No. 66AN067E Rev.001, December 2023. https://fscdn.rohm.com/en/products/databook/applinote/discrete/diodes/pcb_layout_for_tvs_diodes_an-e.pdf

A source about one part, used only as a second voice and for which pads are bonded:

4. Littelfuse, "SP3012 Series 0.5pF Diode Array" datasheet, 2021 (the arrays D22 and D23).

## How to grade

- Source: [1], section 2.1, page 4.
- Quote: "The Protected Line should run directly from the ESD Source to the protection Pin of the TVS, ideally with no VIAs in the path."
- Source: [4], page 1, pin configuration, for which pads of the array are bonded. This is a fact about the part, which This board passes on; no gate takes a number from it.
- Quote: "Pins 1, 2, 3, 4, 5, 6, 7 are not internally connected"
- v3 (2026-12-06): the definitions of the "onward run" and of an "unprotected trace" are gone with the gates that used them. The clamp pin stays as the pad the gates measure to: a line that is routed in at one pad of its channel and out at the other meets R1 whichever pad is bonded, so the gate asks nothing that only the datasheet tells.

## Gates

### P1. TVS at the connector
- Source: [1], section 2.1 "Optimizing Impedance for Dissipating ESD", page 4.
- Quote: "Place the TVS as near to the connector as design rules allow"
- Source: [2], section 2.5 "Optimizing the application for ESD protection", page 11.
- Quote: "Keep the TVS device as close as possible to the expected point of electrostatic discharge."
- Source: [3], "Guidelines for PCB layout", item 2, page 4.
- Quote: "Place the TVS diode close to the ESD entry source."
- Source: [4], "Application Information", page 4, as a second voice. No distance.
- Quote: "ESD devices should be placed as close as possible to the port being protected"
- v3 (2026-12-06): reworded. "A closer legal position is open" cannot be judged on an empty board. No guide gives a distance, so the yardstick is the published layout's own: its farthest clamp pin is 8.9 mm from its connector pad.

### R1. Through the protection pad
- Source: [1], section 2.1, page 4, and its summary.
- Quote: "The Protected Line should run directly from the ESD Source to the protection Pin of the TVS, ideally with no VIAs in the path."
- Quote: "Do not use stubs between the TVS and the Protected Line, route directly from the ESD Source to the TVS"
- Source: [1], section 2.3 "Routing with VIAs", page 7.
- Quote: "If a VIA is required between the ESD Source and the Protected IC, route directly from the ESD Source to the TVS before using the VIA"
- Source: [2], section 2.5, page 11.
- Quote: "the TVS device is placed directly on the PCB signal and ground tracks"
- Source: [4], "Application Information", page 4, for the flow-through package, as a second voice.
- Quote: "the data lines can pass directly underneath the device"
- v3 (2026-12-06): reworded, and the v2 gate "Signal vias after the TVS" is merged into it. The two counted one finding twice: a branch that leaves at a via before the clamp pin. The gate is now one order test: nothing leaves toward the protected circuit before the clamp pin, at a track or at a via. The clause "an entry via where a via-free route was open" is dropped: the guide says "if possible", and it is reported in a note.
- v3 (2026-12-06): the gate judges signal lines only, and a protected supply rail is reported in a note. Every source states the rule for a signal line: [1] speaks of "the Protected Line" that runs "to the protection Pin of the TVS" on its way to "the Protected IC", [2] of "the PCB signal and ground tracks", [4] of "the data lines". None speaks of a supply rail, and the published board lays its rail out as a rail: one trunk from the connector pin that feeds eight parts, with the clamp as one more load on it. A signal line is told from a rail by the schematic, in words that hold on any board: it passes the clamp on its way to the one pin it protects.

### R2. Ground via at the pad
- Source: [1], section 2.4 "Optimizing Ground Schemes for ESD", page 7.
- Quote: "These ground planes should be stitched together with VIAs, with one VIA immediately adjacent to the ground pin of the TVS"
- Source: [2], section 2.5, page 11. L3 is the inductance between the TVS and ground.
- Quote: "it is important to keep L2 and L3 as small as possible"
- Source: [3], "Guidelines for PCB layout", item 1, page 4.
- Quote: "The anode side of the diode is connected to the ground plane"
- v3 (2026-12-06): reworded. Was R7. "A via fits nearer the pad" cannot be judged on an empty board. The yardstick is the published layout's own: its longest copper from a TVS ground pad to its via is 1.2 mm.

## Notes

- Lengths: [1], section 2.2, page 5, and section 2.1, page 4; [2], section 2.5, page 11.
- Quote: "The best method of routing from the ESD Source to the TVS is using straight paths which are as short as possible."
- Quote: "Place the Protected IC much further from the TVS than the TVS is to the connector"
- Quote: "it is closer to the ESD source than to the IC to protect, thus maximizing the L4/L1 ratio."
- Vias and corners on the entry: [1], section 2.3, page 7, and section 2.2, page 6.
- Quote: "Avoid VIAs between the ESD Source and TVS if possible"
- Quote: "If corners must be used, curves are preferred and a maximum of 45° is acceptable."
- Other tracks at the entry: [1], section 2.2, pages 5 and 6.
- Quote: "Do not route unprotected circuits in the area between the ESD Source and the TVS."
- Supply rail: no source. The guides state the through-the-pad rule for a signal line and say nothing of a supply rail, so the note only reports how the rail reaches its clamp and its loads.
- Ground: [1], section 2.4, pages 7 and 8; [3], item 1, page 4.
- Quote: "The TVS ground pin should connect to a same layer ground plane that is coupled with another ground plane on an immediately adjacent layer."
- Quote: "The ground plane should not be broken in the vicinity of the GND VIA."
- Quote: "make both the VIA pad diameter and the VIA drill diameter as large as possible"
- Quote: "The value can be decreased by arranging several vias."

## Left out, and why

- The v2 gate "Distance to the protected IC" (dropped in v3): the guides want impedance between the TVS and the part. On this board a series resistor stands there on every data line and on the sense line, and the published layout puts the translators right behind the resistors: on one data line the copper behind the clamp pin is shorter than the entry. A comparison of lengths is not what a designer checks when a resistor does the job. Reported in a note.
- The v2 gate "Direct entry run" (dropped in v3): "as short as the pads and obstacles allow" cannot be judged on an empty board, and the guide says "if possible". P1 grades how near the TVS is; the entry's length is reported in a note.
- The v2 gate "Bends on the entry run" (dropped in v3): one guide's figure. Corners of 90° are a general preference already.
- The v2 gate "Unprotected traces clear of the entry run" (dropped in v3): one guide only, and "the area between" and "immediately alongside" have no measure. Reported in a note.
- The v2 gate "Ground pad on a same-layer pour" (dropped in v3): the starting board has no ground copper on the outer layers, so it had nothing to judge here.
- The v2 gate "Unbroken ground at the via" (dropped in v3): the test, a straight line from the via to a connector ground pin, is not in the guide, which says only "in the vicinity" and gives no distance. Reported in a note.
- A chassis screw near the TVS and the connector shield ([1], section 2, page 3): the enclosure fixes where a screw is.
