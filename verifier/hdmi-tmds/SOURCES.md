# hdmi-tmds: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (layout guides and application notes about the technique):

1. Texas Instruments, "High-Speed Interface Layout Guidelines", application note SPRAAR7J. https://www.ti.com/lit/pdf/spraar7
3. STMicroelectronics, "HDMI ESD protection, filtering and signal conditioning products", application note AN5121, Rev 3. https://www.st.com/resource/en/application_note/dm00460966.pdf
4. Texas Instruments, "High-Speed Layout Guidelines for Signal Conditioners and USB Hubs", application note SLLA414A. https://www.ti.com/lit/pdf/slla414
5. Toradex, "Layout Design Guide", version 1.0. https://docs.toradex.com/102492-layout-design-guide.pdf
7. Renesas Electronics, "RZ/G3E PCB Design Guidelines for High Speed Signal Interfaces and Others", design guide R01AN7722EJ0122. https://www.renesas.com/en/document/gde/rzg3e-pcb-design-guidelines-high-speed-signal-interfaces-and-others

Sources about one part, used only as a second voice:

2. Texas Instruments, "TPD12S016 PCB Layout Guidelines for HDMI ESD", application report SLLA324. https://www.ti.com/lit/pdf/slla324
6. Texas Instruments, "TPD8S009 8-Channel ESD Protection for DisplayPort and HDMI", datasheet SLVS816B, section 9 "Layout". https://www.ti.com/lit/ds/symlink/tpd8s009.pdf (the array on this board)

## How to grade

- The break-out rests on [1], section 3.3, page 10.
- Quote: "These deviations must be as short as possible and package break-out must occur within 0.25 inches of the package."
- Also in: [5], section 6.6, page 19: "Try to minimize the area in which the specified spacing is enlarged due to pad entries."
- v3 (2026-12-06): "the escape" is now "a break-out" and includes the track at a via, where a pair also has to spread. The 0.02 mm line is a measuring tolerance, not a requirement: the published layout draws its 0.125 mm gap between 0.12 and 0.13 mm.
- v4 (2026-12-11): the words (pair, route, run, break-out, the same gap) are now the "Words" of the section "Differential pairs" of `general-preferences.md`, one text with `usb3-ss`; How to grade keeps the end pads and a pair's length. The break-out now also counts the track at a pad or via that the track passes through, as in `usb3-ss`; no result of the batch turned on it.

## Gates

### P1. Protection at the connector
- Source: [1], section 3.14, page 15.
- Quote: "Place ESD and EMI protection devices as close as possible to the connector."
- Source: [3], section 2.4 "PCB layout design", page 6.
- Quote: "The ESD protection/EMI filter must be placed as close as possible to the connector for ESD safety reasons."
- Source: [6], section 9.1, page 10, the array on this board. No distance.
- Quote: "The optimum placement is as close to the connector as possible."
- v3 (2026-12-06): reworded. "An open site nearer the connector" cannot be judged on an empty board. The test is now an order (the protection pad before the coupling capacitor, counted from the connector) and the published layout's own length of copper from connector pad to protection pad, 14.7 mm.
- v4 (2026-12-11): the words are now the pair rule "Protection at the connector" of `general-preferences.md`, section "Differential pairs", one text with `usb3-ss` P2; P1 names the coupling capacitors and keeps its own measure and figure, the copper from connector pad to protection pad through the series resistor, 14.7 mm (kept).

### P2. Series parts side by side
- Source: [1], section 3.10 "Surface-Mount Device Pad Discontinuity Mitigation", page 12.
- Quote: "Place these components symmetrically during the layout process to ensure optimum signal quality and to minimize reflection."
- Source: [5], section 6.6, page 20.
- Quote: "Some differential pair high-speed signals require serial coupling capacitors. Place such capacitors symmetrically."
- v3 (2026-12-06): reworded. "Where there was room" is gone; the test is a figure from the footprint, an offset of no more than one pad length (0.59 mm for the 0402 parts).
- v4 (2026-12-11): the words are now the pair rule "Series parts side by side" of `general-preferences.md`, section "Differential pairs", one text with `usb3-ss` P1; P2 names the coupling capacitors and the series resistors, and the figure from the footprint is unchanged.

### R1. Pair width and gap
- Source: [1], section 3.3, page 10.
- Quote: "Route all high-speed differential pairs together symmetrically and parallel to each other."
- Source: [5], section 6.6, page 19.
- Quote: "High-speed differential pair signals need to be routed in parallel with a specific, constant distance between the two traces."
- Quote: "It is not permitted to place any components or vias between the differential pairs"
- Source: [7], Appendix C, page 47.
- Quote: "Do not place any components or vias between differential signals."
- Source: [2], section 4, page 6, as a second voice.
- Quote: "one needs to keep differential pairs tight and width gap consistent."
- v3 (2026-12-06): reworded. The gate grades what a designer controls on any stackup: both tracks one width, one gap, together outside the break-outs. The narrowing at the protection pads (TPD12S016's guide) and the "short, quiet run" allowance are dropped: both came from one part's guide. A ground pad that the protection array's footprint puts between the two tracks, with its via, is excepted in words, because the footprint leaves no other place for it.
- v4 (2026-12-11): the words are now the pair rule "Pair width and gap" of `general-preferences.md`, section "Differential pairs", one text with `usb3-ss` R1; the meaning is unchanged.
- v5 (2026-12-12): the rule "Pair kept together" of `general-preferences.md` was added to this gate.
  The gate's own words are unchanged. Sources, with quotes and links: `../SOURCES-pair-kept-together.md`. 2.5 mm: IDT (Renesas) Tsi384 and Tsi381 board design guidelines and Philips AN10373, 100 mil;
  6.35 mm: TI SLLA414, 0.25 in; 1.5 mm and 3%: measured on six published boards.

### R2. Length match within each pair
- Source: [5], section 7.7, Table 12, page 38. The most lenient of the general figures.
- Quote: "Max intra-pair skew <5ps ≈750µm"
- Source: [5], section 6.7, page 22.
- Quote: "Differential pair signals often require a very tight delay skew between the positive and negative signal traces."
- Source: [7], page 12, gives a tighter target for another interface.
- Quote: "Target value of wire length difference: within a maximum of 500 µm."
- Source: [1], Table A-2, page 16, gives 5 mil for its processors; not used.
- v3 (2026-12-06): reworded. The match is over the whole route again. Matching segment by segment and making up length within 15 mm were one guide's method, not something a designer does untold; both are dropped.
- v4 (2026-12-11): the words are now the pair rule "Length match within each pair" of `general-preferences.md`, section "Differential pairs", one text with `usb3-ss` R2; R2 keeps its own figure, 0.75 mm.

### R3. Data length relative to the clock
- Source: [5], section 7.7, Table 12, page 38.
- Quote: "Max trace length skew between clock and data pairs <150ps ≈22mm"
- Source: [4], section 2.3, page 4, gives the same limit of the interface as a time.
- Quote: "Max Inter-Pair Skew for Source" "0.20 × Tcharacter"
- v3 (2026-12-06): kept. The limit is the interface's own skew budget put as a length, a rule of thumb, not a part's number.

### R4. Space between pairs
- Source: [7], Table 1.1, page 7, where S is the gap inside the pair. The most lenient of the general rules.
- Quote: "Between Diff. and next Diff." "≥ 3S"
- Source: [1], section 3.1, page 9, asks for more.
- Quote: "the spacing between the signal pairs must be a minimum of 5 times the width of the trace."
- Source: [1], section 3.4, page 10, for where it applies.
- Quote: "To avoid crosstalk, ensure that each differential pair is not routed within 30 mils of another differential pair after package escape and before connector termination."
- Source: [5], section 7.7, Table 12, page 38.
- Quote: "Minimum pair to pair spacing >500µm"
- v3 (2026-12-06): reworded. Was "Space around each pair" with one carrier guide's 0.5 mm. The test is now a comparison on the layout itself, three times the pair's own gap, which is the most lenient general rule. The clause on other signals (30 and 50 mil) is dropped: the task has no other signal. The demonstrated-route test inside a break-out is dropped: inside a break-out nothing is judged.
- v4 (2026-12-11): the words are now the pair rule "Space between pairs" of `general-preferences.md`, section "Differential pairs", one text with `usb3-ss` R6; the meaning is unchanged.

### R5. One plane under each pair, or a handled crossing
- Source: [1], section 2.4 "High-Speed Signal Reference Planes", page 6.
- Quote: "High-speed signals should be routed over a solid GND reference plane and not across a plane split or a void in the reference plane unless absolutely necessary."
- Source: [5], section 6.8, page 26.
- Quote: "A signal should not be routed over a spit plane as the return path is not able to follow the signal trace."
- Source: [4], section 3.4, page 6, for a plane on the next layer, ground or supply.
- Quote: "always have a ground plane or power plane on the layer above or below a signal layer"
- Source: [1], section 2.4, page 6, and [5], Table 12, page 38, disagree on a supply plane as the reference.
- Quote: "TI does not recommend high-speed signal references to power planes unless completely unavoidable."
- Quote: "GND or PWR (if PWR, add 10nF stitching capacitors between PWR and GND on both sides of the connection for the return current)"
- v3 (2026-12-06): reworded. Was "Continuous reference plane". The gate fails a crossing of a split or a void, or a track with no plane beside it. Ground against supply is no longer graded: the general sources disagree on it, and on this board the plane beside the top layer is the starting board's supply plane. The 1.5-width and 90 mil edge distances were one maker's figures and are dropped. The stitching-capacitor clause is dropped: the task has no such capacitors.
- v4 (2026-12-11): renamed from "Unbroken plane under each pair". The stackup decides which plane is a track's, and a track is off it only where no plane copper lies across its whole width (`general-preferences.md`, "Plane under a track"), so a bite into part of the width no longer fails. A pair may cross a split that the starting board has, no wider than it is there, once, with both tracks together (no more than 12 mil apart, offset by no more than R2's 0.75 mm) and by the shortest way; a new note reports each crossing, and This board gives the split's width.
- The sources of the crossing (Howard Johnson, "Differential U-turn", EDN, 2000, and "Return Current Matters", EDN, 2004) are named here without their quotes.

### R6. Stubs
- Source: [5], section 6.4, page 18.
- Quote: "Stub traces can also produce reflections which negatively impacts signal integrity."
- Quote: "If such resistors are required, route the signals as a daisy chain."
- Source: [3], section 2.4, page 6.
- Quote: "The tracks between the ESD protection device and the line to be protected and between the protection device and the ground plane must also be as short as possible"
- Source: [2], section 2.1, page 2, as a second voice.
- Quote: "The number of stubs should be kept to a minimum."
- v3 (2026-12-06): kept. The test-land clause is dropped: the task has no test lands and the layout cannot add parts.
- v4 (2026-12-11): the words are now the pair rule "Stubs" of `general-preferences.md`, section "Differential pairs", one text with `usb3-ss` R7; the meaning is unchanged.

### R7. Protection ground return
- Source: [3], section 2.4 "PCB layout design", page 6.
- Quote: "between the protection device and the ground plane must also be as short as possible"
- v3 (2026-12-06): reworded. "A via fitted beside the pad" cannot be judged on an empty board. The yardstick is the published layout's own: a via 0.98 mm from each ground pad's centre.

### R8. Signal vias
- Source: [5], section 6.6, page 20.
- Quote: "Try to reduce the amount of placed vias to a minimum and place the vias symmetrically."
- Quote: "Add the same amount of vias to the traces."
- Source: [1], section 3.9 "Equalize Via Count", page 12.
- Quote: "ensure that the via count on each member of the differential pair is equal and that the vias are as equally spaced as possible"
- Source: [7], Table 1.1, page 7.
- Quote: "Same via number (number is as few as possible)"
- Source: [7], Appendix C, page 47, for the two vias standing level.
- Quote: "The vias should be symmetrical."
- Source: [7], Appendix C, page 48, for the same layers.
- Quote: "Differential signals should be routed at the same layer and with the same number of vias."
- v3 (2026-12-06): reworded. "As few as the route allows" had no test. The count is now a comparison: equal in the pair on each run, and no more than one trip away from the pads' layer on a run. The "side by side" clause is left to R1, which fails a stretch where the two tracks run apart.
- v4 (2026-12-11): a clause on the two vias of a layer change: they join the same two layers and stand level, one no more than one via-land diameter ahead of the other along the pair on at least one of the two layers (a figure from the board, the pair's own via lands, with the quarter band to one and a quarter lands). No source gives a figure; the published designers kept the two vias level at every pair layer change of the board. The counts are unchanged.
- AMD UG583, chapter 12, "Differential Vias", pages 315 and 316, on equal P and N paths through a transition, is named here without its quote.

### R9. Bends
- Source: [5], section 6.2, page 17.
- Quote: "When routing high-speed signals, bends should be minimized. If bends are needed, use 135°"
- Source: [1], section 3.11, page 13.
- Quote: "When bending is required, maintain a bend angle greater than 135°"
- Source: [7], Table 1.1 "Guidelines for PCB Signal Lines of LVDS", note 3, page 8 of 51. The table is for LVDS, not HDMI.
- Quote: "Do not bend at an acute angle. Bend as arc."
- v3 (2026-12-06): reworded. Was R10. The gate fails only a corner of 90° or more, which every designer avoids on a pair. The rule that joined two 45° turns across a segment shorter than 1.5 track widths is dropped: it was one guide's figure for serpentines and graded hundredths of a millimetre. A curve drawn as an arc or as a chain of short segments is not a corner.
- v4 (2026-12-11): the gate is now the pair rule "Bends" of `general-preferences.md`, one text with `usb3-ss` R8, and fails only a sharp corner as "How to measure" defines it: a turn of 90° or more from one full segment to the next, unless a diagonal of at least 0.4 track widths takes it up, it is a curve, a joint of it lies in the track's own pad or via, or it is a branch. A 45° diagonal shorter than the track's width but longer than 0.4 widths no longer counts as a slip that leaves a right angle. The source line of [7] is corrected: the note is on page 8, under a table for LVDS.

### R10. Ground vias at layer changes
- Source: [1], section 2.4 "High-Speed Signal Reference Planes", page 8.
- Quote: "If unable to maintain the same GND reference, via-stitch both GND planes together"
- Quote: "Place these stitching vias symmetrically within 200 mils (center-to-center, closer is better) of the signal transition vias."
- Source: [7], Table 1.1, page 7.
- Quote: "Place GND vias symmetrically next to Diff."
- v3 (2026-12-06): reworded. Was R11. The gate asks what the guide asks: a ground via that joins both planes near each signal via, only where the pair changes from one ground plane's layer to another's. The "on its own side of the pair" clause is dropped. A layout with no such layer change passes.

## Notes

- Lengths: [5], Table 12, page 38, gives the carrier-board total. [1], Table A-2, gives 4000 mil for its processors.
- Quote: "Max trace length on carrier board <250mm"
- Width, gap and impedance: [4], section 2.3, page 4.
- Quote: "100Ω ±15% differential; 50Ω ±15% single ended"
- Reference plane: the two views are quoted under R5.
- Layers and vias: [2], section 3, page 4.
- Quote: "it is good practice to route all differential pairs the same way in order to minimize signal skew between the pairs."

## Left out, and why

- The v2 gate "Direct route" (dropped in v3): its only figures were a carrier guide's 250 mm budget and one processor table's 4000 mil, and "a detour where a shorter route was open" cannot be judged on an empty board. The lengths are reported in a note.
- The 100 Ω differential impedance as a number: the stackup in the board file is KiCad's default fill-in, not the fabricator's, and the published layout's own tracks do not meet the figure worked out from it (This board). R1 grades the width and gap as a designer controls them; the note reports the impedance.
- Via barrel stubs ([1], section 3.6): they depend on layer depths and back-drilling, which the board file does not settle.
- Narrowing of the tracks at the protection pads ([2], section 5.1), and rounded corners "with the largest radii possible" ([6], section 9.1): each from one part's document.
