# crystal-osc: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (layout guides and application notes about oscillator layout):

1. STMicroelectronics, "Guidelines for oscillator design on STM8AF/AL/S and STM32 MCUs/MPUs", AN2867, Rev 25, section 7.1 "PCB design guidelines", page 45. https://www.st.com/resource/en/application_note/an2867-guidelines-for-oscillator-design-on-stm8afals-and-stm32-mcusmpus-stmicroelectronics.pdf.
2. Texas Instruments, "MSP430 32-kHz Crystal Oscillators", SLAA322D, section 3 "PCB Design Considerations", page 8. https://www.ti.com/lit/pdf/slaa322.
3. Atmel, "AVR186: Best Practices for the PCB Layout of Oscillators", application note 8128B, 09/2016, section 2 "Design Guides", page 3. https://ww1.microchip.com/downloads/en/AppNotes/Atmel-8128-Best-Practices-for-the-PCB-Layout-of-Oscillators_ApplicationNote_AVR186.pdf.
4. Microchip Technology, "AN949: Making Your Oscillator Work", DS00949A, 2004, "Circuit Layout", page 4. https://ww1.microchip.com/downloads/en/AppNotes/00949a.pdf.
5. Microchip Technology, "AN1288: Design Practices for Low-Power External Oscillators", DS01288A, 2009, page 2. https://ww1.microchip.com/downloads/en/AppNotes/01288A.pdf.
6. Texas Instruments, "PCB Design Guidelines For Reduced EMI", SZZA009, November 1999, section 2.6.2 "Layout for Susceptibility", page 16. https://www.ti.com/lit/pdf/szza009.
7. Microchip Technology, "Selecting and Testing 32 KHz Crystal Oscillators for AVR Microcontrollers", AN2648, DS00002648B, section 2 "PCB Layout and Design Considerations", page 9. https://ww1.microchip.com/downloads/en/Appnotes/AN2648-Selecting_Testing-32KHz-Crystal-Osc-for-AVR-MCUs-00002648B.pdf.
8. Texas Instruments, "Selection and Specification of Crystals for Texas Instruments USB 2.0 Devices", application report SLLA122, "Layout Recommendations", page 4. https://www.ti.com/lit/pdf/slla122.

Second voices (a chip maker's own data sheet; never a gate's only source):

9. Microchip Technology, "dsPIC33EPXXXGP50X, dsPIC33EPXXXMC20X/50X and PIC24EPXXXGP/MC20X Data Sheet", DS70000657H, section 2.6 "External Oscillator Pins", page 31. This section is part of the chapter "Guidelines for Getting Started", which Microchip prints in the same words in the data sheets of its microcontroller families. https://ww1.microchip.com/downloads/en/DeviceDoc/70000657H.pdf.
10. Texas Instruments, "TUSB8041 Four-Port USB 3.0 Hub", datasheet SLLSEE4E, section 8.3.4 "Clock Generation" (page 14) and section 11.1.1 "Placement" (page 38). The datasheet of this task's IC. It gives no distance, length or count for the crystal. https://www.ti.com/lit/ds/symlink/tusb8041.pdf.

## Gates

### P1. Crystal at the oscillator pins
- Source: [1], section 7.1, page 45.
- Quote: "Mount the crystal as close as possible to the MCU/MPU, to keep tracks short, and to reduce inductive and capacitive effects."
- Source: [4], "Circuit Layout", page 4.
- Quote: "The oscillator circuit connections should be as short as reasonably possible. This suggests that the oscillator circuit should be placed next to the controller and on the same surface."
- Source for the number: [9], section 2.6, page 31, the only general figure for a distance. [5], page 2, gives a stricter figure, for the length of the traces.
- Quote: "place the oscillator circuit close to the respective oscillator pins, not exceeding one-half inch (12 mm) distance between them."
- Quote: "If the traces to the oscillator are kept short, under 10 mm-long each, their capacitance will be very low and almost negligible."
- Second voice: [10], section 11.1.1, page 38.
- Quote: "If a crystal is used, it must be placed as close as possible to the TUSB8041’s XI and XO pins."
- v3 (2026-12-06): reworded. The 12 mm stays as a rule of thumb: of the two figures general guidance gives (10 mm of trace in [5], 12 mm of distance in [9]) it is the more lenient. The clauses "as close as possible", "where an open site was closer" and "unless This board gives the IC datasheet's own distance" are gone: on an empty board a closer site always exists, and a datasheet's own number is not a gate's number. The gap is now taken to every pad on the pin's net, so the feedback resistor is covered as part of the "oscillator circuit" of [9]; v2 graded the resistor's branches under R1.

### P2. Same side
- Source: [4], "Circuit Layout", page 4.
- Quote: "This suggests that the oscillator circuit should be placed next to the controller and on the same surface."
- Second voice: [9], section 2.6, page 31.
- Quote: "The oscillator circuit should be placed on the same side of the board as the device."
- v3 (2026-12-06): kept as it was. It is an order test and needs no number. It had only the data sheet chapter [9] behind it; the application note [4] now stands first.

### P3. Load capacitors at the crystal
- Source: [2], section 3, page 8.
- Quote: "the traces between the crystal and the capacitors and the trace between the two capacitors should be as short as possible."
- Source: [8], "Layout Recommendations", page 4.
- Quote: "The crystal and the load capacitors should be located as close as possible to one another, minimizing the loop area created by the combination of the three components."
- Second voice: [9], section 2.6, page 31.
- Quote: "The load capacitors should be placed next to the oscillator itself, on the same side of the board."
- v3 (2026-12-06): reworded. "Next to" had no test but "set back from that pad", judged by eye. General guidance gives no figure, so the yardstick is the published layout's own capacitor branch, 1.93 mm, with the quarter band. The branch length is used, not the pad gap, because the published gap is 0.73 mm and a quarter of that is less than the width of a track.
- v4 (2026-12-11): relaxed. The gate now sets its own band of a half in place of the quarter band: a capacitor branch passes up to one and a half times the published figure. The half is our band for ordinary distances, not a source's figure.

### R1. Short oscillator lines
- Source: [2], section 3, page 8.
- Quote: "Signal traces between the MSP430 MCU pins, the crystal and, if used, the external capacitors must be as short as possible."
- Source: [1], section 7.1, page 45.
- Quote: "Long tracks/paths behave as antennas for a given frequency spectrum, generating oscillation issues when passing EMI certification tests."
- Source: [7], section 2, page 9.
- Quote: "Signal lines from XTAL1/TOSC1 and XTAL2/TOSC2 to the crystal should be as short as possible to reduce parasitic capacitance and increase noise and crosstalk immunity."
- Source for the number: [5], page 2 ("under 10 mm-long each"), and [9], page 31 (12 mm), both quoted under P1.
- Second voice: [10], section 8.3.4, page 14.
- Quote: "Since XI and XO are coupled to other leads and supplies on the PCB, it is important to keep them as short as possible and away from any switching leads."
- v3 (2026-12-06): reworded; the v2 name was "Direct signal paths". v2 judged each length against what another placement of the parts would give, which cannot be decided on an empty board. The gate now has a number: 12 mm along the copper of each oscillator line. [5] calls traces short when they are "under 10 mm-long each", but says it of a low-power 32 kHz oscillator and as a remark on capacitance, not as a limit; [9] allows the oscillator circuit to stand 12 mm from its pins, and a line to a crystal that far away is at least that long. The gate takes the more lenient figure. The capacitor branches are graded by P3. The resistor's copper is reported in a note: no general source places a feedback resistor, and P1 keeps it within the same distance as the crystal.

### R2. Short ground connection at the load capacitors
- Source: [3], section 2, page 3.
- Quote: "The ground connection for the load capacitors should be short and avoid the return currents from USB, RS232, LIN, PWM,… and power lines"
- Quote: "Connect the external capacitors needed for the crystal and the ceramic resonator operation as well as the crystal housing to the ground plane"
- Source: [4], "Circuit Layout", page 4.
- Quote: "This also suggests that the loading capacitor grounds should be connected directly back to the controller. If possible, there should be no other connections or vias between the loading capacitors and the controller ground, except at the controller itself. The exception would be if a ground plane is present and the loading capacitors are connected to it."
- Source: [6], section 2.6.2, page 16.
- Quote: "By far, most susceptibility problems are associated with the loop defined by the oscillator pins, the crystal, the crystal bypass capacitors, and the path between the bypass-capacitor ground connection and the ground of the microcomputer."
- Source: [2], section 3, page 8.
- Quote: "Never route the ground connection between the capacitors or all around the crystal, because this long ground trace is sensitive to crosstalk and EMI."
- v3 (2026-12-06): reworded; this was v2 R3, "Short return between capacitors", and it takes in what was general in v2 P4. v2 failed a ground path that "circles the crystal or leaves the capacitor pair on a detour", judged by eye. On a board with a ground plane the short return is through the plane ([3], [4]), so the gate now measures the copper from each load capacitor's ground pad to the nearest via into the plane. General guidance gives no figure, so the yardstick is the published layout's own, 1.61 mm, with the quarter band. The path between the two ground pads is not measured: two capacitors on opposite sides of the crystal, each with its own via, are a sound layout and would have failed it.
- v4 (2026-12-11): relaxed. The gate now sets its own band of a half in place of the quarter band: the copper from a load capacitor's ground pad to its via passes up to one and a half times the published figure. The half is our band for ordinary distances, not a source's figure.

### R3. Ground beneath the oscillator
- Source: [3], section 2, page 3.
- Quote: "A ground area should be placed under the crystal oscillator area. This ground land should be connected to the oscillator ground."
- Source: [2], section 3, page 8.
- Quote: "a ground area should be placed under the crystal oscillator area."
- Source: [1], section 7.1, page 45. ST asks for a separate local plane; the gate accepts any ground fill beneath, which is what the sources have in common.
- Quote: "The oscillator PCB must be underlined with a dedicated underneath ground plane, distinct from the application PCB ground plane."
- v3 (2026-12-06): kept; this was v2 R5. The test is the same, and now says in words that ground on any other layer counts and that the capacitor branches are covered. The starting board gives ground under the whole board on three layers, and on all five layers under the front wherever the oscillator can stand, so the gate fails only where the layout took all of it away.

## Notes

- Signal lengths and vias: [2] and [7], quoted under R1. No general source gives a limit on vias in an oscillator line, so a via is reported and not graded.
- Symmetry (v3, 2026-12-06: was the gate v2 R2): [2], section 3, pages 8 and 9. The sources give no measure of symmetry, and the v2 test ("differ in shape or length where their pad positions leave room") cannot be decided on an empty board. With both branches held short by P3 the difference between them is small.
- Quote: "Keep this signal path (crystal to CL1 to CL2 to crystal) as short as possible and use a symmetric layout."
- Capacitor grounds (v3, 2026-12-06: was the gate v2 P4): [2], section 3, page 8, and [3], page 3. The v2 gate failed the published layout for a pad gap that a move of 0.5 mm would have closed by 0.70 mm, while the loop the source wants short would have become 3 % shorter (triage of the v2 review). What the sentence is for, a short ground return, is graded by R2.
- Quote: "Hence, both capacitors' ground connections should always be as close together as possible."
- Quote: "The load capacitors should be placed close to each other"
- Ground around the oscillator (v3, 2026-12-06: was the gate v2 R4): [1], page 45; [3], page 3; [2], page 8. The general sources do not agree that a guard is needed on a board with a ground plane: [1] calls it essential, [3] asks for it where there is only one layer, [2] says it could improve the performance. On this board the ground zone of the starting board is also on the front, so ground fill around the oscillator is not the layout's work.
- Quote: "A guard ring around these connections, connected to the ground, is essential to avoid capturing unwanted noise, which can affect oscillation stability."
- Quote: "In case there is only one PCB layer, it is recommended to place a guard ring around the oscillator components and to connect it to the oscillator ground pin"
- Quote: "An additional ground guard ring could improve the performance."
- Spacing between the oscillator lines: [2], section 3, page 8. The same page asks for short lines, and gives no gap.
- Quote: "Reduce the parasitic capacitance between XIN and XOUT signals by routing them as far apart as possible."

## Left out, and why

- v3 (2026-12-06): v2 had twelve gates; six remain. Dropped to notes: v2 P4 (capacitor grounds together), v2 R2 (symmetric capacitor branches) and v2 R4 (ground around the oscillator); the reasons are under Notes above.
- v3 (2026-12-06): dropped altogether: v2 R6 (no signals underneath), v2 R7 (clearance from switching signals) and v2 R8 (only oscillator wiring inside the guard). All three are about other signals near the oscillator. The task's board has three nets, the two oscillator nets and ground, and every other pin of the IC is without a net, so there is nothing for them to judge. v2 R7 had been judged on the pads of unrouted USB lines; those pads have no net now.
- v3 (2026-12-06): How to grade no longer speaks of "the section" or of a guard, and defines the ground plane by This board.
- Grounding the crystal housing ([1] page 45, [2] page 8, [3] page 3): the sources differ on connecting a metal case to the oscillator ground. On this board the schematic puts the crystal's two case pads on ground, and the DRC gate asks only that they are connected.
- Load capacitance, resistor values and drive level: the schematic fixes these.
- [10], section 11.1.1, page 38, on voltage regulators near the crystal: no regulator is on this board.
- [6], page 13: "No unrelated components should be closer than 1 inch to the crystal." There is no unrelated part on this board.
