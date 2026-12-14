# Buck converter: placement and routing criteria

A buck converter uses a switch inside the regulator IC and an inductor to produce a lower DC voltage. Current changes abruptly in the input loop, so extra inductance there causes voltage spikes. The changing voltage on the switch node can also couple noise into the feedback trace.

The schematic is fixed. Judge placement and routing only. A gate applies only to parts the schematic has: skip the part of a gate that names something this board lacks (for example a catch diode or a feedback divider), and never fail the layout for a missing part.

## How to grade

- Every item under Placement and Routing is a gate. The layout passes only if every gate passes.
- `general-preferences.md` applies: what is judged, how to measure, the three kinds of number and their band, and NA.
- "The figure This board gives" is a distance or an area measured on the published layout of this board. This board lists each figure and how it was measured. Measure the reviewed layout the same way. The band of `general-preferences.md` applies to every figure, unless the gate sets its own band.
- The bypass capacitor is the input capacitor whose input-side pad is nearest the IC's input pin (VIN). Other input capacitors are not graded; a note reports them.
- The hot loop is the loop in which current changes abruptly when the IC switches. With both switches in the IC it has two legs: from the bypass capacitor's input-side pad to VIN, and from its ground pad to the IC's power-ground pin, which is then the return pad. With an external catch diode the return pad is the diode's anode, and the loop has a third leg, from the diode's cathode to the IC's switch pin (SW).
- The switch node is all the copper on the net of SW.
- The output bank is the group of output capacitors named under This board. A capacitor's positive pad is its pad on the output net. This board says which capacitors of the bank are ceramic and which are bulk capacitors (electrolytic or other large-value parts).
- The sense trace is the branch from the copper that carries the output current to the upper divider resistor. Its takeoff is the place where it leaves that copper. The feedback node is the copper from the divider junction to the feedback pin (FB), pads included.
- The body outline of the inductor or the diode is the outline of the part's body on its fabrication layer.

## Placement

- **P1. Bypass capacitor at the input pins.** The bypass capacitor stands at VIN and at the hot loop's return pad. Measure the gap from its input-side pad to VIN and the gap from its ground pad to the return pad, and add the two. Fail: the sum is more than the figure This board gives.
- **P2. Catch diode at the switch pin.** An external catch diode stands at SW. Measure the gap from its cathode pad to SW. Fail: the gap is more than the figure This board gives.
- **P3. Inductor at the switch pin.** The inductor stands near SW. Measure the gap from the inductor's switch-side pad to SW. Fail: the gap is more than the figure This board gives.
- **P4. Output capacitors at the inductor.** The output bank stands at the inductor's output pad. Measure the gap from the positive pad of each capacitor of the bank to the inductor's output pad. Each capacitor of the bank stands at the inductor's output pad or behind another capacitor of the bank. A ceramic capacitor passes when its positive pad is no farther than the figure This board gives from the inductor's output pad, or from the positive pad of a ceramic capacitor of the bank that passes. A bulk capacitor passes when its positive pad is no farther than that figure from the inductor's output pad or from the positive pad of a ceramic capacitor that passes. Fail: a capacitor of the bank that does not pass.
- **P5. Divider at the feedback pin.** The two divider resistors stand at FB, one behind the other if need be, so that the feedback node is small. Measure the routed length of the feedback node from FB to the feedback pad of each resistor, pad centre to pad centre. Fail: the longer of the two is more than the figure This board gives, beyond the band. This gate sets its own band: a half of the figure, in place of the quarter.

## Routing

- **R1. Hot loop on the IC's side, without vias.** The bypass capacitor and any external catch diode are on the same board side as the IC, and every leg of the hot loop is joined on that side: copper on the IC's layer runs from pad to pad. A via may branch off a leg to the supply or to a ground plane. Fail: the bypass capacitor or the catch diode is on the other side, or a leg has no path from pad to pad on the IC's layer.
- **R2. Direct hot-loop legs.** Every leg of the hot loop runs straight from pad to pad. Measure each leg from pad centre to pad centre by the shortest passage through the copper on the IC's layer. The target for a leg is the straight distance between the same two pad centres, and the band is a quarter of it. Fail: a leg is longer than its target by more than a quarter.
- **R3. Compact switch node.** The switch node has no more copper than it needs to join its pads. Measure the area of all switch-node copper: pads, tracks, vias and fills, on every layer. Fail: the area is more than the figure This board gives. The width the current needs is judged by the High current gate, not here.
- **R4. Sense takeoff at the output capacitor.** The sense trace leaves the output copper at an output capacitor, not at the inductor. Measure along the output copper from the takeoff to the nearest positive pad of the output bank, and from the takeoff to the inductor's output pad. Fail: the takeoff is on the inductor's pad, or is nearer to the inductor's output pad than to every positive pad of the bank.
- **R5. Sense trace clear of the switch node.** The sense trace and the feedback node keep away from the inductor, the catch diode and the switch node. There are two tests. Under the parts: no stretch of the sense trace or the feedback node lies inside the body outline of the inductor or the catch diode, on any copper layer, unless a ground plane lies on a layer between the trace and the part, with no void under the trace's width along that stretch. Beside the switch node: on every copper layer, measure the smallest gap between the copper of the sense trace or the feedback node and switch-node copper on the same layer. Fail: a stretch lies under the inductor or the diode with no such plane between, or the smallest gap is less than the figure This board gives.

## Notes (reported, not graded)

- **Hot-loop measurements.** Give the length of each leg of the hot loop and the area the loop encloses in plan view, closing it with straight lines between pad centres inside each part. This board gives the published layout's area.
- **Other input capacitors.** For each input capacitor other than the bypass capacitor, give the gap from its input-side pad to VIN, and say whether it reaches the hot loop on the IC's layer or through vias. One guide lets a bulk input capacitor stand about 2 cm away.
- **Bootstrap capacitor.** Give the gap from the bootstrap capacitor to its pin and the routed length of its two connections. The chip makers' datasheets ask for short connections; one general guide calls this trace not critical.
- **Compensation and timing parts.** Give the gap from each compensation part and the timing resistor to the pin it serves, and the smallest gap from these parts to the inductor. The general guides disagree on whether their place matters.
- **Ground returns.** Report where the IC, the bypass capacitor, the catch diode and the output bank reach a ground plane.
- **Feedback shielding.** Give the sense trace's layers and say where a ground plane lies between it and the inductor.
