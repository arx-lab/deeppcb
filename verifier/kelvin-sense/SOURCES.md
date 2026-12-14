# kelvin-sense: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (layout guides and notes about the technique):

1. Texas Instruments, "Best Practices for Board Layout of Motor Drivers", application note SLVA959B. https://www.ti.com/lit/an/slva959b/slva959b.pdf
3. onsemi, "Accurate Shunt Resistor Connections for Optimum Performance with the ON Semiconductor NCS21xR Current Sense Amplifiers", design note DN05117/D. Its section "The Shunt Connection" and its diagnosis list are written "for any current sense amplifier circuit". https://www.onsemi.com/download/design-notes/pdf/dn05117-d.pdf
7. Texas Instruments, TI Precision Labs – Current Sense Amplifiers, "Shunt Resistor Layout Considerations", slides and transcript.

Second voices (datasheets; none stands alone under a gate):

2. Texas Instruments, LMP8645 datasheet SNOSB29H, section 10 "Layout". https://www.ti.com/lit/ds/symlink/lmp8645.pdf
6. Texas Instruments, BQ76952 datasheet SLUSE13B, section 16.2 "Typical Applications" (page 65) and section 18.1 "Layout Guidelines" (pages 75–76). The battery monitor on the `kelvin-sense` task's board. https://www.ti.com/lit/ds/symlink/bq76952.pdf It gives no distance, gap or length for the sense lines, and no gate takes a number from it.

Numbers 4 and 5 of the v2 list (the INA240 datasheet and TI SDAA115 on shunts in parallel) are no longer quoted; the files stay in the folder.

## Gates

### P1. Filter at the amplifier
- Source: [1], section 7.8 "Input and Output Filters", page 34 (research rule R8)
- Quote: "The input and output filters for the sense amplifier are placed as close to the sense amplifier as possible."
- Source: [6], section 18.1, page 76 (second voice; the same rule, set against the shunt)
- Quote: "All filter components should be placed as close as possible to the device, rather than close to the sense resistor"
- v3 (2026-12-06): reworded; was v2 P2. The test "farther from the pin than an open place would put it" is gone: on an empty board a closer place always exists, and v2 failed the published layout on a place 0.015 mm above the minimum clearance. Two tests remain. An order: each filter part is nearer the amplifier's pin than the shunt's sense pad, which is what both sources say. A published figure: no filter part farther from its pin than the farthest filter part of the published layout (This board).

### P2. Same side
- Source: [3], section "The Shunt Connection", page 4 (research rule R7)
- Quote: "The current sense amplifier and the shunt resistor should both be on the same side of the PCB."
- Source: [2], section 10.1, page 21 (second voice)
- Quote: "The traces should be one continuous piece of copper from the sense resistor pad to the amplifier input pin pad, and ideally on the same copper layer with minimal vias or connectors."
- v3 (2026-12-06): kept; was v2 P3. The fail sentence lost "when there is room for it on the amplifier's side": on this board there always is. The test is a comparison: the same side as the amplifier.

### R1. Kelvin connection
- Source: [7], slides 2 and 5
- Quote: "Use Kelvin connections"
- Quote: "There are Kelvin connections from the resistor pads to the amplifier which provide the differential voltage to be measured."
- Source: [3], pages 3 and 4 (research rule R14)
- Quote: "The four terminal shunt resistor shown in Figure 4 provides a more straight forward way to connect the Kelvin sense traces to the shunt and maintain a high level of accuracy"
- Also in: [7], slide 7: "the recommendations may be that there are large pads for the high current path and small pads for the Kelvin connected sense traces."
- Source: [2], section 10.1, page 21 (second voice)
- Quote: "The amplifier inputs should be directly connected to the sense resistor pads using Kelvin or 4-wire connection techniques."
- v3 (2026-12-06): kept, and written for the four-terminal shunt this task has. The case of a two-terminal shunt is gone with the note on where a track leaves such a pad. The test is an order: the line ends on the sense pad and touches no current pad. On this footprint the netlist and the rule check enforce most of it; the gate stays because it is the practice the skill is named for.

### R2. A coupled pair
- Source: [1], section 7.6 "Routing", page 32 (research rule R4)
- Quote: "In a differential pair, both signals are tightly coupled in the layout and the traces must run parallel from the shunt or sense resistor to the CSA at the input of the IC."
- Also in: [1], section 7.7, page 33: "TI recommends using a differential pair to route the signals from the shunt resistor to the CSA."
- Source: [2], section 10.1, page 21 (second voice)
- Quote: "the input traces should be treated like a differential signal pair and routed tightly together with a direct path to the input pins (preferably on the same copper layer)."
- v3 (2026-12-06): reworded; was v2 R3. v2 failed a stretch whose gap "an open route would narrow"; that cannot be decided on an empty board. No source gives a gap in millimetres. The pair gap is now a figure from the board, the gap between the pads of the capacitor that lies across the pair, since the pair never needs to be wider than the pads it lands on. How much of each line may run alone is the published layout's figure: what its designers needed to bring the lines together from the shunt's two sense pads and to part them again at the resistors. The stretch from the filter to the pins, where pads set every gap, is left to R3 and R4.

### R3. Identical lines
- Source: [3], section "The Shunt Connection", page 4 (research rule R5)
- Quote: "The connection traces should be of equal length, equal dimension and as short as possible."
- Source: [7], slide 4
- Quote: "Using traces of mismatched lengths is also not recommended, for the same reasons as not using long traces."
- Source: [2], section 10.1, page 21 (second voice)
- Quote: "The paths of the traces should be identical, including connectors and vias, so that any errors will be equal and cancel."
- v3 (2026-12-06): reworded; was v2 R4. Width, layers and via count are comparisons between the two lines, as before. For length, v2 asked whether an open route would reduce the difference. Now each line is compared with the other: the longer may exceed the shorter by the quarter band of general-preferences. No source gives a tolerance, and the published layout's own difference (0.00 mm) cannot serve as a figure with a band.

### R4. Nothing between the pair
- Source: [1], section 4 "General Routing Techniques", page 17 (research rule R10)
- Quote: "Route traces in parallel pairs when routing around an object to avoid differential impedance and discontinuities caused by split traces. This method is important for the signals of the current sense amplifiers."
- v3 (2026-12-06): kept; was v2 R5. It is an order test already. Two things are now said outright: the amplifier's own pin between its two input pins does not count, and plane fill between lines that run apart is R2's matter.

### R5. Short lines
- Source: [1], section 7.5 "Placement", page 32 (research rule R6)
- Quote: "The shunt resistor should also be placed close to the connection to the CSA to decrease the possibility of coupling on other traces on the board."
- Source: [7], slide 3
- Quote: "Placing the shunt resistor close to the amplifier is important as it avoids complications resulting from long traces."
- Also in: [3], page 4: "The connection traces should be of equal length, equal dimension and as short as possible."
- v3 (2026-12-06): reworded; was v2 R6, and takes over the half of v2 P1 that asked for the shunt near the amplifier. "A shorter way was open" is replaced by the published layout's figure: the routed length of its sense lines from the shunt's sense pads to the amplifier's pins (This board). One figure judges both where the shunt was put and how directly the lines run.

## Notes

- Lengths and vias, gap of the pair, shunt's distance: reported so that a reader can see by how much a gate passed or failed. [2] page 21 allows thin sense tracks: "the connecting input traces can be thinner, signal level traces."

## Dropped in v3, and why

- v2 P1, "Shunt in line with the load path" ([1] section 7.5). On this task's board the shunt's current pads have no net: the load path went to parts that are not here, so there is nothing for the shunt to be in line with. The other half of the gate, the shunt near the amplifier, is judged by R5's length.
- v2 P4, "Shunts in parallel" ([5]). The task has one shunt. A rule that applies only to another board is not kept.
- v2 R2, "Nothing shared with the load current" ([2] section 10.1). There is no load-path copper on this board, and the shunt's footprint keeps the sense pads apart from the current pads. R1 keeps the part that can be seen here: no sense-line copper on a current pad.
- v2 R7, "Away from noise" ([2] section 10.1). The board has no other signal: no gate-drive, clock or switching net is on it. Nothing can be measured.
- The v2 note "Where the lines leave the pads" was about two-terminal shunts ([3] page 2).

## Left out, and why

- Whether there is an input filter at all: the schematic's choice, not the layout's.
- Clearance of the sense lines to the bus voltage ([2] page 21): KiCad's rule check covers clearance (the general DRC gate).
- Copper area on the shunt's current pads for heat ([2] page 21): the current pads have no net on this board, so no copper may join them.
- A ground plane around the filter ([6], section 18.1): optional in the source.
- The numbers of the BQ76952 datasheet's own example layout: a figure that only the chip's datasheet gives is never a gate's number.
