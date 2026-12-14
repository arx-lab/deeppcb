# buck-converter: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (layout guides and application notes about the technique):

2. Texas Instruments, "Five steps to a great PCB layout for a step-down converter", Analog Applications Journal, SLYT614. Pages below are PDF pages 1–3 (journal pages 11–13). https://www.ti.com/lit/an/slyt614/slyt614.pdf
3. ROHM, "PCB Layout Techniques of Buck Converter", application note 60AN066E Rev.004. https://fscdn.rohm.com/en/products/databook/applinote/ic/power/switching_regulator/converter_pcb_layout_appli-e.pdf
4. Texas Instruments, "AN-1149 Layout Guidelines for Switching Power Supplies", application report SNVA021C. https://www.ti.com/lit/an/snva021c/snva021c.pdf
6. Texas Instruments, "AN-1229 SIMPLE SWITCHER PCB Layout Guidelines", application report SNVA054C (June 2002, revised April 2013). A general guide to buck layout with an external catch diode. https://www.ti.com/lit/an/snva054c/snva054c.pdf

Datasheets (a second voice only; no gate rests on one alone):

1. Texas Instruments, LMR33630 datasheet SNVSAN3F, section 10 "Layout". https://www.ti.com/lit/ds/symlink/lmr33630.pdf
5. Texas Instruments, TPS54560B datasheet SLVSF00 (January 2019), section 10 "Layout", page 39. The part on the `buck-converter` task's board. https://www.ti.com/lit/ds/symlink/tps54560b.pdf No number of a gate comes from it.

## Gates

### P1. Bypass capacitor at the input pins
- Source: [6], section 4 "Placing Components 'acap' (as Close as Possible)", pages 6–7
- Quote: "To keep them small, clearly two components need to be acap. These are the input bypass capacitor and also the catch diode."
- Quote: "is to be placed very close to the VIN and GND pins of the IC"
- Source: [2], Step #1, page 1
- Quote: "Place the input capacitor as close to the IC as allowed by manufacturing rules."
- Source: [4], section 3 "Filter Capacitors", page 2
- Quote: "it should be located as close to the VIN pin of the IC as possible."
- Source: [5], section 10.1, page 39. The second voice: with an external catch diode the loop's return pad is the diode's anode.
- Quote: "Take care to minimize the loop area formed by the bypass capacitor connections, the VIN pin, and the anode of the catch diode."
- v3 (2026-12-06): reworded. The idea is general (every guide puts the input capacitor first). The v2 test, "an open place would shorten a gap", cannot be decided on an empty board. The test is now the sum of the capacitor's two gaps against the published layout's own sum (a figure of kind 4). Only the nearest input capacitor is graded; a second one is a note, since the guides let a further input capacitor stand off ([3]: "can be separated about 2cm"; [6]: "about an inch").

### P2. Catch diode at the switch pin
- Source: [6], section 4, page 7
- Quote: "it is essential to place the catch diode very close to the IC and connect it directly to the SW pin and GND pins of the IC, with traces that are very short and fairly wide"
- Source: [3], section 3, page 3 (right column)
- Quote: "Free-wheel diode D1 must be placed closer and on same surface of IC terminal."
- Source: [5], section 10.1, page 39 (second voice)
- Quote: "place the catch diode and output inductor close to the SW pins"
- v3 (2026-12-06): was P6, reworded. General for every buck with an external diode. The test is the cathode's gap to SW against the published layout's gap (kind 4). The anode's gap to the bypass capacitor, which v2 added here, is now counted once, in P1.

### P3. Inductor at the switch pin
- Source: [2], Step #2, page 2
- Quote: "place the inductor as close as possible to the IC with the area of the SW-node copper kept to a minimum."
- Source: [3], section 5 "Placing Inductor", page 5
- Quote: "Place inductor close to IC, no need to place it as close as the input capacitor, to minimize radiation noise from switching node, and do not expand copper pattern area if not necessary."
- v3 (2026-12-06): reworded. "Close" has no number in any guide, and [3] says the inductor need not be as close as the input capacitor, so the test is the published layout's own gap (kind 4), which is a lenient one: the diode stands between the inductor and the IC there.

### P4. Output capacitors at the inductor
- Source: [3], section 6 "Place Output Capacitor Close to Inductor", page 7
- Quote: "Place output capacitor close to inductor; no need to place it as close as input capacitor."
- Source: [4], section 5 "Traces and Ground Plane", page 2
- Quote: "The inductor, output capacitors, and output diode should be as close to each other possible."
- Source: [6], section 4 "Placing Components 'acap' (as Close as Possible)", page 6
- Quote: "Note that for this particular topology, the output capacitor current is smooth (because the inductor is in series with it)."
- v4 (2026-12-11): a ceramic capacitor of the bank may now stand behind another ceramic capacitor that passes, as the bulk capacitor already could; each capacitor passes within the same figure of the inductor's output pad or of a passing ceramic capacitor in front of it. The output capacitors carry the inductor's smooth ripple ([6]), so a row of ceramic capacitors chained from the inductor is sound practice.
- v3 (2026-12-07): the ceramic capacitors keep the published figure against the inductor's output pad. A bulk capacitor may instead be within that figure of a ceramic capacitor: it may stand behind them. A row with the ceramic capacitors nearest and the bulk capacitor behind is sound practice (the low-impedance parts take the ripple at the switching frequency, and the electrolytic stands farther from the hot parts), and [3] asks only for "close" and says "no need to place it as close as input capacitor". The published bank is a cluster, so its largest gap could not be met by any row. The same figure still applies, and a bulk capacitor placed away from the bank still fails.
- v3 (2026-12-06): reworded. The test is now a measured gap for every capacitor of the bank against the largest such gap of the published layout (kind 4). The largest gap is used, not the smallest, because the guides ask only for "close" and say this part matters less than the input capacitor.

### P5. Divider at the feedback pin
- Source: [2], Step #4, page 2
- Quote: "It is especially important to keep the FB node as small as possible to minimize noise pickup"
- Source: [6], section 8 "Signal Traces: Feedback", page 13
- Quote: "The feedback resistors are physically close to the IC and the trace from the output to the upper resistor has low impedances on either side, and so does not pick up noise."
- Quote: "Keeping the trace short may not be feasible. In fact, the feedback trace may be deliberately kept slightly longer so as to route it away from potential noise sources."
- Source: [4], section 2 "Feedback", page 2
- Quote: "These two sometimes involve a trade-off, but keeping it away from inductor EMI and other noise sources is the more critical of the two."
- Source: [1], section 10.1, item 4, page 33 (second voice)
- Quote: "Place the feedback divider as close as possible to the FB pin of the device."
- v4 (2026-12-11): reworded. The test is now the longer of the two routed lengths of the feedback node, from FB to each resistor's feedback pad, against the published layout's 4.56 mm with this gate's own band of a half (up to 6.84 mm), in place of the sum of two gaps against 3.09 mm; one resistor may stand behind the other. No source gives a length or a band, and [6] and [4] put distance from noise above shortness, so the band is our own, set on the runs.
- v3 (2026-12-06): reworded. The test is the sum of the two resistors' gaps to FB against the published layout's sum (kind 4). The feed-forward capacitor is left out: this board has none.

### R1. Hot loop on the IC's side, without vias
- Source: [6], section 4, page 8
- Quote: "The traces to either of these two components should be short, fairy wide, and should not go pass through any vias on the way to the IC. For SMT boards this implies that the input capacitor and catch diode are on the same layer as the IC."
- Source: [2], Step #3, page 2
- Quote: "Finally, no vias should be used to route these components"
- Source: [3], section 2 "PCB Layout Procedure", item 1, page 1
- Quote: "1. Place input capacitor and free-wheel diode on the same PCB surface layer as the IC terminal and as close as possible to IC."
- v3 (2026-12-06): kept, and v2's P2 (input parts on the IC's side) is folded into it: a part on the other side cannot be joined without a via. The gate now names all three legs of the loop, as [6] does, and grades the nearest input capacitor only. An order test: on the IC's layer or not.

### R2. Direct hot-loop legs
- Source: [3], section 3, page 3
- Quote: "Use short and wide wiring for free-wheel diode, and connect directly to GND terminal and switching terminal of IC."
- Source: [6], section 5 "Routing the Traces", pages 8–9
- Quote: "Decreasing the length of the trace should be the first step."
- Quote: "the area enclosed by all current loops carrying 'AC (switched) current' must be kept small"
- v3 (2026-12-06): was "Small hot loop", reworded. Where the parts stand is graded in P1 and P2, so what is left for routing is that the legs do not wander. The test is a comparison on the reviewed board itself: each leg against the straight line between its pads. The loop's area is a note. Width is left to the High current gate.

### R3. Compact switch node
- Source: [6], section 5, page 9
- Quote: "For the switching node therefore, the best option is to keep the amount of copper around it to the actual minimum requirement."
- Source: [2], Step #2, page 2
- Quote: "By keeping the SW node small, the area of the capacitor plate is minimized and the coupling reduced."
- Source: [3], section 5, page 5
- Quote: "Increasing copper area is most likely to be thought of to improve wire resistance and to cool down device, but enlarged area may work as an antenna"
- v3 (2026-12-06): reworded. The v2 test (a detour, a stub or a lobe) was stricter than its sources: it failed the published pour, a straight wide join of three pads, for not being narrowed. The test is now the copper area of the node against the published layout's area (kind 4), and width is left to the High current gate.

### R4. Sense takeoff at the output capacitor
- Source: [3], section 7, page 7, point (b)
- Quote: "(b). Part which detects the output voltage must be connected after output capacitor or at both ends of output capacitor."
- v3 (2026-12-06): was R5, reworded. The v2 test measured to a pad's edge with no tolerance and failed a takeoff 0.9 mm before the pad on 3 mm of copper, which senses the same voltage to within a millivolt. The source draws only a circuit node. The test is now an order: nearer along the copper to an output capacitor's pad than to the inductor's.

### R5. Sense trace clear of the switch node
- Source: [6], section 8, page 13
- Quote: "It should not pass under the inductor or diode in particular."
- Source: [4], section 2 "Feedback", page 2
- Quote: "Try to run the feedback trace as far from the inductor and noisy power traces as possible."
- Quote: "It is often a good idea to run the feedback trace on the side of the PCB opposite of the inductor with a ground plane separating the two."
- Source: [3], section 7, page 7, point (d)
- Quote: "(d). Draw wire far away from switching node of inductor and diode. Do not wire directly below the inductor and diode, and not parallel to power supply line."
- v3 (2026-12-06): was R6, reworded. "As far as the routing space allows" cannot be decided on an empty board. The gate now has two tests: not inside the body outline of the inductor or the diode (a comparison; the ground-plane exception stays, because [4] recommends the far side of a ground plane and the guides do not agree on that case), and a smallest gap to switch-node copper on the same layer, taken from the published layout (kind 4).

## Notes

- Hot-loop measurements. [6], section 5, page 9 (quoted under R2).
- Other input capacitors. [3], section 3, page 1, and [6], section 4, page 7, let a second or bulk input capacitor stand off.
  - Quote: "can be separated about 2cm"
  - Quote: "may be moved slightly further up (about an inch) without any deleterious effect"
- Bootstrap capacitor, and compensation and timing parts: see "Dropped in v3" below.
- Ground returns. [4], section 5, page 2, and [3], section 3, page 3, give different advice about capacitor grounds, so nothing is graded.
  - Quote: "The grounds of the IC, input capacitors, output capacitors, and output diode (if applicable) should be connected close together directly to a ground plane."
  - Quote: "placing ground of CIN and CO must be separated from each other by at least 1cm to 2cm."
- Feedback shielding. [4], section 2, page 2 (quoted under R5).

## Dropped in v3, and why

- Small-signal parts at their pins (v2's P7: compensation parts and timing resistor). The general guides disagree. [4] and [2] ask for these parts close to the IC; [6] says their traces are not critical. The timing resistor's rule comes only from the TPS54560B datasheet. A designer would not be held to it untold. Now a note.
  - Quote: "If external compensation components are needed for stability, they should also be placed closed to the IC."
  - Quote: "They are therefore not critical and can be routed relatively"
- Bootstrap capacitor connections (v2's R4). Its only source was a datasheet ([1], item 3), and the general guide [6] calls the bootstrap trace not critical (the quote above is about the compensation and bootstrap traces). No general source for buck converters asks for it. Now a note.
  - Quote: "Place CBOOT close to the device with short/wide traces to the BOOT and SW pins."
- Input parts on the IC's side (v2's P2). Not lost: folded into R1.
- Width per ampere, the thermal vias of the exposed pad, the ground junction: as in v2, not gates. Width is the general High current gate. The footprint of U16 has its vias built in.
