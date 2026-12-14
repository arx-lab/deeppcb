# usb3-ss: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (layout guides and application notes about the technique):

1. Texas Instruments, "High-Speed Interface Layout Guidelines", application note SPRAAR7J. https://www.ti.com/lit/pdf/spraar7
2. Renesas Electronics, "RZ/G3E PCB Design Guidelines for High Speed Signal Interfaces and Others", design guide R01AN7722EJ0122. https://www.renesas.com/en/document/gde/rzg3e-pcb-design-guidelines-high-speed-signal-interfaces-and-others
3. Texas Instruments, "High-Speed Layout Guidelines for Signal Conditioners and USB Hubs", application note SLLA414A. https://www.ti.com/lit/pdf/slla414
5. Toradex, "Layout Design Guide", version 1.0. https://docs.toradex.com/102492-layout-design-guide.pdf

Sources about one part, used only as a second voice:

4. Pericom Semiconductor (now Diodes Incorporated), "PI3EQX7701 SuperSpeed USB Source Application", application note AN310. https://www.diodes.com/assets/App-Note-Files/AN310-P.pdf?v=1
6. Texas Instruments, "HD3SS3220, HD3SS3220L USB Type-C DRP Port Controller with SuperSpeed 2:1 MUX", datasheet SLLSES1E, section 9 "Layout". https://www.ti.com/lit/ds/symlink/hd3ss3220.pdf (the mux on this board)
7. Texas Instruments, "TPDxE05U06-Q1 1- and 4-Channel ESD Protection Diodes for SuperSpeed (Up to 6 Gbps) Interface", datasheet SLVSCO7C, section 9 "Layout". https://www.ti.com/lit/ds/symlink/tpd4e05u06-q1.pdf (the arrays on this board)

## How to grade

- The break-out rests on [1], section 3.3, page 10.
- Quote: "These deviations must be as short as possible and package break-out must occur within 0.25 inches of the package."
- Also in: [5], section 6.6, page 19: "Try to minimize the area in which the specified spacing is enlarged due to pad entries."
- v3 (2026-12-06): "the escape" is now "a break-out" and includes the track at a via and at a protection pad the track passes through, where a pair also has to spread. The 0.02 mm line is a measuring tolerance, not a requirement. The USB 2.0 pair is named: it is on the board but the gates are about SuperSpeed.
- v4 (2026-12-11): the words (pair, route, run, break-out, the same gap) are now the "Words" of the section "Differential pairs" of `general-preferences.md`, one text with `hdmi-tmds`; "check each selectable route through a switch separately" now reads "where a switch gives a conductor more than one way, each way is a route of its own". How to grade keeps the SuperSpeed and USB 2.0 sentence.

## Gates

### P1. Series parts side by side
- Source: [1], section 3.10 "Surface-Mount Device Pad Discontinuity Mitigation", page 12.
- Quote: "Place these components symmetrically during the layout process to ensure optimum signal quality and to minimize reflection."
- Source: [2], Appendix C, page 48.
- Quote: "The coupling capacitors should be placed symmetrically."
- Source: [5], section 6.6, page 20.
- Quote: "Some differential pair high-speed signals require serial coupling capacitors. Place such capacitors symmetrically."
- v3 (2026-12-06): reworded. "Where there was room" is gone; the test is a figure from the footprint, an offset of no more than one pad length (0.59 mm for the 0402 parts).
- v4 (2026-12-11): the words are now the pair rule "Series parts side by side" of `general-preferences.md`, section "Differential pairs", one text with `hdmi-tmds` P2; P1 names the AC coupling capacitors and the links, and the figure from the footprint is unchanged.

### P2. Protection at the connector
- Source: [1], section 3.14 "ESD/EMI Layout Rules", page 15.
- Quote: "Place ESD and EMI protection devices as close as possible to the connector."
- Source: [2], Appendix B, page 44.
- Quote: "they should be allocated near the USB transmission lines and the wiring should be as short as possible."
- Source: [7], section 9.1, page 12, the arrays on this board. No distance.
- Quote: "The optimum placement is as close to the connector as possible."
- Source: [1], section 3.5 "Connectors and Receptacles", page 10: why the copper before the arrays is not measured.
- Quote: "When implementing a through-hole receptacle (like a USB Standard-A), TI recommends making high-speed differential signal connections to the receptacle on the bottom layer of the PCB. Making these connections on the bottom layer of the PCB prevents the through-hole pin from acting as a stub in the transmission path."
- v3 (2026-12-06): reworded. "An open site nearer the connector" cannot be judged on an empty board. The test is now an order (the protection pads before the series part, counted from the connector) and the published layout's own length of copper from connector pad to first protection pad, 7.7 mm.
- v4 (2026-12-11): the order test is now the pair rule "Protection at the connector" of `general-preferences.md`, one text with `hdmi-tmds` P1, and P2 names its series parts. Where the arrays stand is judged by the gap between the facing copper edges of each connector pad and the protection pad nearest to it, against the published layout's 3.95 mm with the gate's own band of a half (to 5.93 mm), instead of the copper length (7.7 mm): layouts that meet the B-row pins on the bottom layer, as [1] recommends, had long copper while their arrays stood where the published layout's do.

### R1. Pair width and gap
- Source: [1], section 3.3, page 10.
- Quote: "Route all high-speed differential pairs together symmetrically and parallel to each other."
- Source: [5], section 6.6, page 19.
- Quote: "High-speed differential pair signals need to be routed in parallel with a specific, constant distance between the two traces."
- Source: [2], Table 4.1, page 23, and Appendix C, page 47.
- Quote: "As the same width as possible"
- Quote: "Do not place any components or vias between differential signals."
- v3 (2026-12-06): reworded. The gate grades what a designer controls on any stackup: both tracks one width, one gap, together outside the break-outs. "That no pad, via or length match needs" is replaced by the break-out, which can be measured. A ground pad that a protection array's footprint puts between the two tracks is excepted in words.
- v4 (2026-12-11): the words are now the pair rule "Pair width and gap" of `general-preferences.md`, section "Differential pairs", one text with `hdmi-tmds` R1; the meaning is unchanged.
- v5 (2026-12-12): the rule "Pair kept together" of `general-preferences.md` was added to this gate.
  The gate's own words are unchanged. Sources, with quotes and links: `../SOURCES-pair-kept-together.md`. 2.5 mm: IDT (Renesas) Tsi384 and Tsi381 board design guidelines and Philips AN10373, 100 mil;
  6.35 mm: TI SLLA414, 0.25 in; 1.5 mm and 3%: measured on six published boards.

### R2. Length match within each pair
- Source: [2], Table 4.1, note 2, page 23. The most lenient of the general figures.
- Quote: "Target value of difference in wiring length: within a maximum of 0.25 mm."
- Source: [5], Table 9 "USB3.0 Layout Requirements", page 36, is tighter.
- Quote: "Max intra-pair skew" "<1ps ≈150µm"
- v3 (2026-12-06): reworded. The 0.25 mm figure stays. Making up length within 15 mm of where the difference arises was one guide's method, not something a designer does untold, and is dropped.
- v4 (2026-12-11): the words are now the pair rule "Length match within each pair" of `general-preferences.md`, section "Differential pairs", one text with `hdmi-tmds` R2; R2 keeps its own figure, 0.25 mm.

### R3. One plane under each pair, or a handled crossing
- Source: [1], section 2.4 "High-Speed Signal Reference Planes", page 6.
- Quote: "High-speed signals should be routed over a solid GND reference plane and not across a plane split or a void in the reference plane unless absolutely necessary."
- Source: [2], section 4.1.2 "Differential Signal", page 25.
- Quote: "Do not allow differential pair wiring to cross power supply splits or plane voids."
- Source: [5], section 6.8, page 26.
- Quote: "A signal should not be routed over a spit plane as the return path is not able to follow the signal trace."
- Source: [3], section 3.4, page 6, for a plane on the next layer, ground or supply.
- Quote: "always have a ground plane or power plane on the layer above or below a signal layer"
- Source: [1], section 2.4, page 6, and [5], Table 9, page 36, disagree on a supply plane as the reference. [4], page 5, asks for ground.
- Quote: "TI does not recommend high-speed signal references to power planes unless completely unavoidable"
- Quote: "GND or PWR (if PWR, add 10nF stitching capacitors between PWR and GND on both sides of the connection for the return current)"
- Quote: "Every data signal trace should be routed entirely over the ground plane on an adjacent layer."
- v3 (2026-12-06): reworded. Was "Continuous reference plane". The gate fails a crossing of a split or a void, or a track with no plane beside it. Ground against supply is no longer graded: the general sources disagree on it, and on this board the plane beside the top layer is the starting board's supply plane, which the layout did not choose. The 1.5-width and 90 mil edge distances came from the mux's datasheet and one maker's guide and are dropped, as is the demonstrated-alternative test.
- v4 (2026-12-11): renamed from "Unbroken plane under each pair". The stackup decides which plane is a track's, and a track is off it only where no plane copper lies across its whole width (`general-preferences.md`, "Plane under a track"), so a bite into part of the width, such as the relief gaps round the receptacle's shield tabs, no longer fails. A pair may cross a split that the starting board has, no wider than it is there, once, with both tracks together (no more than 12 mil apart, offset by no more than R2's 0.25 mm) and by the shortest way; a new note reports each crossing, and This board gives the split's width.
- The sources of the crossing (Howard Johnson, "Differential U-turn", EDN, 2000, and "Return Current Matters", EDN, 2004; Patrick Carrier, "Return current on a stripline", Siemens, 2012) are named here without their quotes.

### R4. Signal vias
- Source: [2], Table 4.1, page 23.
- Quote: "Same via number (number is as few as possible)"
- Source: [1], section 3.9 "Equalize Via Count", page 12.
- Quote: "ensure that the via count on each member of the differential pair is equal and that the vias are as equally spaced as possible"
- Source: [5], Table 9, page 36.
- Quote: "Maximum allowed via" "2 vias for TX traces" "4 vias for RX traces (device-down)" "2 vias for RX traces (USB3.0 connector)"
- Source: [1], Table A-2, page 16, as a second voice.
- Quote: "Number of vias allowed on any USB3 differential trace (Total)" MAX "2" "Vias"
- Source: [2], section 5.1.2 "Differential Signals", page 29.
- Quote: "Avoid layer changes with vias as much as possible. If vias are used to trace differential signals, both wires should have the same number of vias."
- v3 (2026-12-06): reworded. Equal counts and at most two vias on a route stay. The four-via allowance for a soldered-down device is dropped, since every route on these boards ends at a connector or a socket. The "side by side" clause is left to R1, which fails a stretch where the two tracks run apart.
- v4 (2026-12-11): a clause on the two vias of a layer change, the same as `hdmi-tmds` R8: they join the same two layers and stand level, one no more than one via-land diameter ahead of the other along the pair on at least one of the two layers (a figure from the board, the pair's own via lands, with the quarter band to one and a quarter lands). No source gives a figure; the published designers kept the two vias level at every pair layer change of the board. The counts are unchanged.
- AMD UG583, chapter 12, "Differential Vias", page 316, on equal P and N paths through a transition, is named here without its quote.

### R5. Ground vias at layer changes
- Source: [1], section 2.4 "High-Speed Signal Reference Planes", page 8.
- Quote: "If unable to maintain the same GND reference, via-stitch both GND planes together"
- Quote: "Place these stitching vias symmetrically within 200 mils (centerto-center, closer is better) of the signal transition vias."
- Source: [2], section 4.1.2, page 25.
- Quote: "Place GND return vias adjacent to the differential pair vias."
- v3 (2026-12-06): reworded. The gate asks what the guide asks: a ground via that joins both planes near each signal via, only where the pair changes from one ground plane's layer to another's. The "on its own side of the pair" clause is dropped. A layout with no such layer change passes.

### R6. Space between pairs
- Source: [2], Table 1.1, page 7, where S is the gap inside the pair. The most lenient of the general rules.
- Quote: "Between Diff. and next Diff." "≥ 3S"
- Source: [1], section 3.1, page 9, asks for more.
- Quote: "the spacing between the signal pairs must be a minimum of 5 times the width of the trace."
- Source: [1], section 3.4, page 10, for where it applies.
- Quote: "To avoid crosstalk, ensure that each differential pair is not routed within 30 mils of another differential pair after package escape and before connector termination."
- Source: [5], Table 9, page 36 (printed with "<" for ">").
- Quote: "Minimum pair to pair spacing" "<500µm"
- v3 (2026-12-06): reworded. Was "Space around each pair" with the mux datasheet's numbers (5 track widths, 30 and 50 mil to other signals). The test is now a comparison on the layout itself, three times the pair's own gap, the most lenient general rule. The clause on other signals is dropped: the task has no other signal. The demonstrated-route test inside a break-out is dropped: inside a break-out nothing is judged.
- v4 (2026-12-11): the words are now the pair rule "Space between pairs" of `general-preferences.md`, section "Differential pairs", one text with `hdmi-tmds` R4; the meaning is unchanged.

### R7. Stubs
- Source: [5], section 6.4, page 18.
- Quote: "Stub traces can also produce reflections which negatively impacts signal integrity."
- Quote: "If such resistors are required, route the signals as a daisy chain."
- Source: [1], Table A-2, page 16, as a second voice.
- Quote: "Number of stubs allowed on any differential pair trace (Total)" MAX "0" "Stubs"
- v3 (2026-12-06): kept. The test-land clause is dropped: the task has no test lands and the layout cannot add parts.
- v4 (2026-12-11): the words are now the pair rule "Stubs" of `general-preferences.md`, section "Differential pairs", one text with `hdmi-tmds` R6; the meaning is unchanged.

### R8. Bends
- Source: [5], section 6.2, page 17.
- Quote: "When routing high-speed signals, bends should be minimized. If bends are needed, use 135°"
- Source: [1], section 3.11 "Signal Bending", page 13.
- Quote: "When bending is required, maintain a bend angle greater than 135°"
- Source: [2], Table 4.1, page 23.
- Quote: "Line bending Recommended: External angle 45° (Prohibition: > 45°)"
- v3 (2026-12-06): reworded. Was R9. The gate fails only a corner of 90° or more, which every designer avoids on a pair. The rule that joined two 45° turns across a segment shorter than 1.5 track widths is dropped: it was one guide's figure for serpentines, and it failed the published layout over 0.06 mm. A curve drawn as an arc or as a chain of short segments is not a corner.
- v4 (2026-12-11): the gate is now the pair rule "Bends" of `general-preferences.md`, one text with `hdmi-tmds` R9, and fails only a sharp corner as "How to measure" defines it: a turn of 90° or more from one full segment to the next, unless a diagonal of at least 0.4 track widths takes it up, it is a curve, a joint of it lies in the track's own pad or via, or it is a branch. A 45° diagonal shorter than the track's width but longer than 0.4 widths no longer counts as a slip that leaves a right angle.

## Notes

- Width, gap and impedance: [2], Table 4.1, page 23.
- Quote: "Line impedance" "✓: Differential 90Ω ± 10%" "Single-end 45Ω ± 10%"
- Through-hole receptacle pins: [1], section 3.5 "Connectors and Receptacles", page 10, and [4], section "Stub on SuperSpeed trace", page 9. Against it stands the general advice to use no vias, [2], Table 4.1.
- Quote: "TI recommends making high-speed differential signal connections to the receptacle on the bottom layer of the PCB."
- Quote: "The pin on USB3.0 receptacle connector become an open stub if the SS signal trace pair is designed on the top layer"
- Quote: "Recommended: Top layer without any vias"
- Lengths and vias: the tighter figures.
- Quote: "Skew within any USB3/SATA/PCIe/HDMI differential pair" MAX "5" "Mils"
- USB 2.0 pair: [4], section "Crosstalk between the signal trace", page 6.
- Quote: "In order to minimize the crosstalk issue, the routing of the signal trace between SSTX±/ SSRX± and D± pairs should not be closed to each other."
- Cut-outs under the coupling capacitors: [2], section 4.1.2, page 25, and [6], section 9.1.7.
- Quote: "To reduce signal reflections, provide a cutout of the GND plane under the pad of the AC-coupling capacitance."

## Left out, and why

- The v2 gate "Through-hole receptacle entry" (dropped in v3, now a note): entering a through-hole pin on the far side removes the pin's stub but costs a via on each conductor, and the general guides also say to use as few vias as possible. A designer weighs the two; neither is a break of practice. The published layout meets the four through-hole SuperSpeed pins on the body side.
- The 90 Ω differential impedance as a number: the stackup in the board file is KiCad's default fill-in, not the fabricator's, and the published layout's own tracks do not meet the figure worked out from it (This board). R1 grades the width and gap as a designer controls them; the note reports the impedance.
- Coupling capacitor location along the line ([2]: near the TX pin; [1]: at the common-mode filter): the sources differ and the task has no filter.
- Via barrel stubs ([1], section 3.6): they depend on layer depths and back-drilling, which the board file does not settle.
