# ESD protection: placement and routing criteria

This layout uses transient voltage suppressors (TVS) to divert an electrostatic discharge (ESD) that enters at an external connector. The discharge current rises so fast that a branch between the line and the TVS, or a long path from the TVS to ground, adds voltage at the part the TVS should protect. So the TVS stands at the connector, a signal line passes through its pad before it goes anywhere else, and its ground pad has a short way to the ground plane.

The schematic is fixed. Judge placement and routing only. A gate applies only to parts the schematic has: skip the part of a gate that names something this board lacks, and never fail the layout for a missing part.

## How to grade

- Every item under Placement and Routing is a gate. The layout passes only if every gate passes.
- `general-preferences.md` applies: what is judged, how to measure, the kinds of number and their bands, and NA.
- A protected line runs from a connector pad to the protected circuit. This board lists the lines, and for each one its connector pad, its TVS pads and what its protected circuit is.
- A protected line is a signal line or a supply rail. A signal line passes the clamp on its way to the pin it protects: it joins the connector pad to one input or output, through a series part where the schematic has one. A supply rail feeds the supply pins of several parts, and the clamp is one of its loads. This board says which each line is.
- The clamp pin of a line is the TVS pad that is bonded to the TVS inside the part. This board names it. Some TVS arrays give a line two pads, one bonded and one not, which the board's copper joins so that the line can pass under the part: the pad that is not bonded is part of the track, not a clamp pin.
- The entry is the copper from the connector pad to the clamp pin.

## Placement

- **P1. TVS at the connector.** The clamp pin of each protected line lies no farther from the line's connector pad than the figure This board gives (the published layout's own). Measure the gap between the two pads. Where a line has two clamp pins, take the nearer. Fail: a clamp pin farther from its connector pad than the figure.

## Routing

- **R1. Through the protection pad.** Each protected signal line reaches its clamp pin first and goes on to the protected circuit only from there. No copper leaves the entry toward the protected circuit: not as a branch from a track, and not at a via. Where a line has two joined TVS pads, it may enter at either, but the copper to the protected circuit leaves at the clamp pin or after it. Copper that leaves inside the clamp pin's own pad leaves at the clamp pin. A supply rail is not judged by this gate; the note "Supply rail" reports it. Fail: on a signal line, copper toward the protected circuit that leaves the line before the clamp pin, so that the clamp pin hangs on a stub.
- **R2. Ground via at the pad.** From each ground pad of a TVS, the copper to the nearest via that reaches the ground plane is no longer than the figure This board gives (the published layout's own), from pad centre to via centre. A via inside the pad meets it. Fail: a ground pad whose nearest ground via is farther along the copper than the figure, or a ground pad with no via to the plane.

## Notes (reported, not graded)

- **Lengths.** For each line give the length of the entry, and the length of the copper from the clamp pin to the protected part, adding the tracks on both sides of a series part. This board gives the published layout's lengths for comparison. The guides ask for a short, straight entry, and for the protected part to be farther from the TVS than the TVS is from the connector.
- **Vias and corners on the entry.** Give the number of vias on each entry, and say whether the entry changes layer. Name any corner on an entry that turns by more than 45°. One guide asks for no via before the TVS if possible, and for curves or corners of at most 45°.
- **Other tracks at the entry.** Name any track of a net without a TVS that runs between the connector pads and the clamp pins, or beside an entry. One guide keeps such tracks out of that area.
- **Supply rail.** For each protected supply rail, say how its copper runs from the connector pad to its loads and to its clamp pin: on which layers, through which vias, where the copper to the clamp pin leaves the rail, and how long that copper is. The guides state the rule of R1 for a signal line; none speaks of a supply rail.
- **Ground.** Give the number of vias at each TVS ground pad and their sizes. Say whether the TVS's own layer has ground copper at the pad. Name any slot, split or row of merged clearance holes that the layout makes in the ground plane between a TVS ground via and the connector's ground pins, with its length and its distance from the via.
