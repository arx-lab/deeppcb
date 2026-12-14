# ethernet-phy: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (layout guides and application notes about the technique):

1. Texas Instruments, "Ethernet PHY PCB Design Layout Checklist", application report SNLA387. https://www.ti.com/lit/pdf/snla387
2. Texas Instruments, "AN-1469 PHYTER Design & Layout Guide", application report SNLA079D. https://www.ti.com/lit/pdf/snla079
3. Microchip (SMSC), "AN18.6 SMSC Ethernet Physical Layer Layout Guidelines", revision 0.8. https://ww1.microchip.com/downloads/en/AppNotes/en562748.pdf (a layout guide for a maker's whole family of 10/100 PHYs; the PHY on this board is one of them)
4. Microchip (Microsemi), "ENT-AN1231 Application Note, Design and Layout Guide", VPPD-04420, revision 1.1. https://ww1.microchip.com/downloads/en/Appnotes/VPPD-04420.pdf
6. Texas Instruments, "High-Speed Interface Layout Guidelines", application note SPRAAR7J. https://www.ti.com/lit/pdf/spraar7 (added in v3)
7. Texas Instruments, "ESD Protection Layout Guide", application report SLVA680A. https://www.ti.com/lit/pdf/slva680 (added in v4 for R5)

A source about one part, not quoted for any gate:

5. Microchip, "LAN8710A/LAN8710Ai Small Footprint MII/RMII 10/100 Ethernet Transceiver", datasheet DS00002164C. It has no layout section and gives no distance.

## How to grade

- The break-out rests on [6], section 3.3, page 10.
- Quote: "These deviations must be as short as possible and package break-out must occur within 0.25 inches of the package."
- Also in: [6], section 3.4, page 10: "after package escape and before connector termination"
- v3 (2026-12-06): the v2 "escape" was judged by a route that the review had to demonstrate. It is now a break-out of a fixed length, 0.25 in along the track from a pad or via on the route. A route leaves out its branches, as before. The 0.02 mm line is a measuring tolerance, not a requirement.

## Gates

### P1. Pull-up terminations at the PHY
- Source: [2], section 2.1 "PCB Layout Considerations", page 5.
- Quote: "near the PHYTER TD+/- and RD+/- pins"
- Source: [3], section 2.3 "Component Placement", page 4. The only figure the guides give.
- Quote: "The 49.9 ohm pull-up resistors on the differential lines, TXP/TXN and RXP/RXN, must be placed within 10mm (approx. 400mils) of the PHY device."
- v3 (2026-12-06): kept. Terminations at the driver are general practice, and two makers' guides say it. The 10 mm is a rule of thumb from a family layout guide, not a datasheet figure, and it is loose: the published layout has the resistors under the PHY.

### P2. Bias resistor and bypass capacitors at the PHY
- Source: [1], sections "Decoupling Capacitors" and "RBIAS Resistor", page 2.
- Quote: "Decoupling capacitors should be placed as close to the PHY as possible."
- Quote: "The RBIAS Resistor should also be placed close to the PHY."
- Source: [3], section 3.2 "Bias Resistor pin", page 8, and section 3.3 "Power Supply Bypass Capacitors", page 9. The only figures the guides give.
- Quote: "should be placed within 7mm (approx. 280mils) of the EXRES/RBIAS pin"
- Quote: "Bypass capacitors should be placed within 7mm (approx. 280mils) of the power pins of the PHY and connected with short traces."
- v3 (2026-12-06): reworded. Was P3. v2 tied each capacitor to "the power pin it serves", which only the schematic's drawing shows: the three 100 nF capacitors are on one net. The gate now asks that each supply pin has a bypass capacitor within the distance, whichever part it is.

### R1. Short routes
- Source: [1], section "MDI Traces", page 2.
- Quote: "The total length of each MDI trace should be less than 2 inches, or 2000 mils."
- Source: [2], section 2.1 "PCB Layout Considerations", page 5.
- Quote: "PCB trace lengths should be kept as short as possible."
- v3 (2026-12-06): reworded. Was "Short MDI traces". The clause "no detour where a shorter route was open" is dropped: on an empty board a shorter route is always open. The 2 in limit stays as a rule of thumb.

### R2. Pair routed together
- Source: [2], section 2.1 "PCB Layout Considerations", page 5.
- Quote: "Within the pairs (for example, TD+ and TD-) the trace lengths should be run parallel to each other and matched in length."
- Quote: "Route an entire trace pair on a single layer if possible."
- Source: [3], section 3.1 "Controlled Impedance for Differential Signals", page 7.
- Quote: "Differential pair nets must maintain symmetry."
- Source: [4], section 5.1 "Layout Considerations", printed page 10.
- Quote: "Route each positive and negative trace on each port as differential pairs"
- Source: [6], section 3.3, page 10.
- Quote: "Route all high-speed differential pairs together symmetrically and parallel to each other."
- v3 (2026-12-06): reworded. Was "The traces travel together", failed "where they could run parallel", which needs a judgment of what was possible. The test is now fixed: outside the break-outs, same layer, side by side, one gap, one width.
- v5 (2026-12-12): the rule "Pair kept together" of `general-preferences.md` was added to this gate.
  The gate's own words are unchanged. Sources, with quotes and links: `../SOURCES-pair-kept-together.md`. 2.5 mm: IDT (Renesas) Tsi384 and Tsi381 board design guidelines and Philips AN10373, 100 mil;
  6.35 mm: TI SLLA414, 0.25 in; 1.5 mm and 3%: measured on six published boards.

### R3. Length match within each pair
- Source: [3], section 2.3 "Component Placement", page 4. The most lenient of the general figures for 10 and 100 Mb/s.
- Quote: "independently matched in length to within 6mm (approx. 240 mils)"
- Source: [1], section "MDI Traces", page 2, asks for more.
- Quote: "The traces should be length-matched within 20 mils for 1G transmissions and within 50 mils for 100M or 10M transmissions."
- Source: [4], section 8.2.2 "Twisted Pair", printed page 15.
- Quote: "Differential pair traces should be kept the same length."
- v3 (2026-12-06): reworded. The 20 mil clause for 1 Gb/s and the clause on discrete magnetics are dropped: this board has a 10/100 PHY and a jack with the transformers inside.

### R4. Vias
- Source: [2], section 2.1 "PCB Layout Considerations", page 5.
- Quote: "Ideally there should be no crossover or via on the signal paths. Vias present impedance discontinuities and should be minimized. Route an entire trace pair on a single layer if possible."
- Source: [3], section 3.1 "Controlled Impedance for Differential Signals", page 7.
- Quote: "TXP and TXN must be equal length and symmetric with regards to shape, length, and via count."
- Source: [1], section "MDI Traces", page 2.
- Quote: "The number of vias and stubs on the MDI traces should be kept to a minimum."
- v3 (2026-12-06): reworded. Was "Paired layer changes", which failed "a layer excursion both traces could have avoided". The count is now a comparison: equal in the pair, and no more than one trip away from the layer of the PHY's pads.

### R5. Stubs
- Source: [2], section 2.1 "PCB Layout Considerations", page 5.
- Quote: "Stubs should be avoided on all signal traces, especially the differential signal pairs."
- Source: [1], section "MDI Traces", page 2.
- Quote: "The number of vias and stubs on the MDI traces should be kept to a minimum."
- v3 (2026-12-06): reworded. Was "No avoidable stubs", failed where "the route could have passed through that pad directly". The guides give no length, so the yardstick is the published layout's longest branch, 1.2 mm, from the route through a via to a pull-up resistor on the other side of the board.
- Source: [7], section 2.1 "Optimizing Impedance for Dissipating ESD", page 4, for a branch to a protection part.
- Quote: "The inductor shown at L2 should not be present in a well designed system. This represents a stub between the TVS and the line being protected."
- Source: [1], section "ESD Device Selection and Layout", page 4, for where the protection parts sit on this board.
- Quote: "The Ethernet-specific app note recommends that the protection device be placed on the PHY side of the magnetics, rather than the connector side."
- v4 (2026-12-11): the gate sets its own band of a half on the published 1.2 mm, so a branch up to 1.8 mm passes; the band is our own for ordinary distances, not a source's figure. [7] wants no stub to a TVS at all, but the protection parts here sit behind the jack's magnetics, as [1] recommends for Ethernet, where by our estimate a millimetre of branch costs less.

### R6. Space between the pairs
- Source: [1], section "Signal Routing", page 3.
- Quote: "different differential pairs must have at least 30 mils of separation between the pairs."
- Source: [6], section 3.4, page 10, gives the same figure and says where it applies.
- Quote: "To avoid crosstalk, ensure that each differential pair is not routed within 30 mils of another differential pair after package escape and before connector termination."
- v3 (2026-12-06): reworded. v2 judged the gap inside an escape by a route the review had to demonstrate, and the published layout failed it at the pads of the PHY and of the protection array. The figure now applies outside the break-outs only, which is where the general guide applies it.

### R7. Crossings
- Source: [3], section 3.1 "Isolation of TX/RX Traces", page 7.
- Quote: "Do not cross TX/RX lines with other PCB traces unless the traces are on the opposite side of the ground plane from TX/RX."
- Source: [1], section "Signal Routing", page 3.
- Quote: "No signals should cross unless properly separated by a ground layer."
- v3 (2026-12-06): reworded. Was "Ground between the pairs and other copper". The clause on parts over a pair is dropped: only one guide gives it. The escape "where a route over ground was open" is replaced by a fixed one: a crossing inside the area where the starting board's planes have no copper (under the jack) is not judged, because the board has no plane between the two layers there.

### R8. Shield isolation
- Source: [1], section "Earth Ground Isolation", page 5.
- Quote: "Earth ground should be isolated from the rest of the board by at least 20 mil keep out on all layers."
- Source: [2], section 2.4 "MDI EMI Recommendations", page 7.
- Quote: "Do not overlap the circuit and chassis ground planes, keep them isolated."
- Source: [4], section 3.1.2 "Ground Isolation", printed page 3.
- Quote: "a separate chassis ground region should be allocated."
- v3 (2026-12-06): reworded. Was R9, "Chassis-ground isolation". The whole of the shield net's copper is now the layout's. The gate says what it does not judge: the bridging capacitor's pads and pads without a net. The starting board has no plane under the jack and keeps its planes at least 0.67 mm from the jack's shield pads, so nothing of the planes needs excepting.

## Notes

- Pair measurements: the tighter match is in [1], quoted under R3.
- Width, gap and impedance: [1], section "MDI Traces", page 2, and [3], section 3.1, page 6.
- Quote: "The typical impedance should be a 100 Ohm differential with a +/- 10% control."
- Quote: "need to be designed to a 100 ohm differential impedance"
- Plane under the pairs: [1], section "MDI Traces", page 3, and [3], section 2.4, page 5. The two guides give different plane layouts.
- Quote: "Continuous ground is recommended on the layer under the MDI traces. The ground plane should be cut, or void, only under the components on the trace."
- Quote: "In general, no ground plane should extend under the TX and RX differential pairs, under the magnetics, or under the RJ45 jack."
- Copper under the jack: [1], section "Magnetic Isolation", page 4, and [3], section 2.4, page 5.
- Quote: "Metal under the RJ45 connector with integrated magnetic is allowed."
- Quote: "Under no circumstances should a ground plane exist under the magnetics, the RJ45 connector, or in between the magnetics and RJ45 connector."
- Ground on the same layer: [1], section "MDI Traces", page 2.
- Quote: "If w equals the width of the MDI trace, ground planes on the same layer should be distanced at least 3*w from the MDI trace. The preferred distance is 5*w from the MDI trace."

## Left out, and why

- The v2 gate "Discrete magnetics at the jack" (P2, dropped in v3) and the v2 gate "Keepout under discrete magnetics" (dropped in v3): this board's jack has the transformers inside, so neither had anything to judge here.
- The v2 gate "Clearance to same-layer ground" (dropped in v3): three track widths is one checklist's figure, the published layout keeps two, and on this board the ground on the pairs' layers is the starting board's own pour, whose clearance the board sets. It is reported in a note.
- The 100 Ω differential impedance as a number: the stackup in the board file is KiCad's default fill-in, and the published layout's own tracks do not meet the figure worked out from it (This board). R2 grades width and gap as a designer controls them; the note reports the impedance.
- At least 25 mm from PHY to magnetics ([3], section 2.3, page 3): one maker's placement rule for emissions, and the TI guides ask for short routes.
- Parts beside or over the pairs ([3], section 3.1, page 7, five times the gap inside the pair, and no pair under a part): one guide only.
- The bias resistor's traces "very short and isolated from nearby traces if possible" ([3], section 3.2, page 8): no figure; P2 grades its distance.
