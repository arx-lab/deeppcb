# Ethernet PHY: placement and routing criteria

This layout carries Ethernet signals on two differential pairs, transmit and receive, from the transceiver (PHY) to the RJ45 jack. The two tracks of a pair work as one line: they run together and are equal in length. A branch reflects part of a signal, a neighbouring pair couples noise into it, and the jack's shield must stay isolated from the circuit's ground.

The schematic is fixed. Judge placement and routing only. A gate applies only to parts the schematic has: skip the part of a gate that names something this board lacks, and never fail the layout for a missing part.

## How to grade

- Every item under Placement and Routing is a gate. The layout passes only if every gate passes.
- `general-preferences.md` applies: what is judged, how to measure, the kinds of number and their bands, and NA.
- A route is one conductor of a pair from its PHY pad to its jack pad, as This board lists them. A branch from the route to a pull-up resistor or to a protection pad is not part of the route: the route's length and its via count leave branches out.
- A break-out is the track within 0.25 in (6.35 mm), measured along the track, of a pad or via on the route. It is the general guides' limit for the track that leaves a package.
- Two gaps that differ by less than 0.02 mm are the same gap.

## Placement

- **P1. Pull-up terminations at the PHY.** Each pull-up termination resistor named under This board sits within 10 mm of the PHY pin on its line (a rule of thumb). Measure the gap between the resistor's pad on the line and that PHY pad. Fail: a pull-up resistor farther from its PHY pin.
- **P2. Bias resistor and bypass capacitors at the PHY.** The bias resistor sits within 7 mm of the PHY's bias pin. Each supply pin of the PHY that This board names has a bypass capacitor on its net within 7 mm (a rule of thumb for both). Measure the gap between the part's pad on the pin's net and the pin's pad. Fail: the bias resistor farther from the bias pin, or a named supply pin with no bypass capacitor within that distance.

## Routing

- **R1. Short routes.** Each route is at most 2 in (50.8 mm) long (a rule of thumb). Fail: a longer route.
- **R2. Pair routed together.** Outside the break-outs the two tracks of a pair run side by side on the same layer, at one gap, and both have the same width. They part or change gap only inside a break-out, or in a bump that makes up length. Fail: a stretch outside the break-outs where the two tracks are on different layers, run apart, change gap or differ in width. The rule "Pair kept together" of `general-preferences.md` holds too, for each pair's run from the PHY to the jack. Fail: as that rule says.
- **R3. Length match within each pair.** The two routes of a pair differ in routed length by at most 6 mm (a rule of thumb for 10 and 100 Mb/s, the most lenient the guides give). Fail: a larger difference in either pair.
- **R4. Vias.** The two routes of a pair have the same number of vias. No route leaves the layer of the PHY's pads more than once: a route has at most two vias. Fail: unequal via counts in a pair, or a route with more than two vias.
- **R5. Stubs.** Each route is one path from the PHY pad to the jack pad. A pull-up resistor or a protection part joins it at a pad the route passes through, or by a branch no longer than the figure This board gives (the published layout's own). This gate sets its own band: a branch up to half as long again as the figure passes. Measure a branch along the copper from the point where it leaves the route to the centre of the part's pad, through a via if it has one. A pad that the route's track touches has no branch. No track runs on to an end that leads nowhere. Fail: a branch longer than the figure and its band, or a track end that leads nowhere.
- **R6. Space between the pairs.** Outside the break-outs, the copper of the transmit pair and the copper of the receive pair on the same layer are at least 30 mil (0.762 mm) apart (a rule of thumb). Fail: a smaller gap between the two pairs outside the break-outs.
- **R7. Crossings.** Where a track of another net crosses or overlaps a track of a pair in plan view, on another layer, filled ground copper lies on a layer between the two at that place. This holds for a track of the other pair too. The other track of the same pair and ground tracks are not judged. A crossing inside an area where the starting board's planes have no copper, as This board names it, is not judged. Fail: a judged crossing or overlap with no ground copper between the two tracks.
- **R8. Shield isolation.** Tracks and zones on the shield net named under This board keep at least 20 mil (0.508 mm) from the copper of every other net on the same layer, on every layer (a rule of thumb). Where the layout draws a zone on the shield net, no zone or plane copper of another net lies over or under it on another layer. Not judged: the pads of the capacitor that bridges the shield to ground, and pads without a net. Fail: a smaller gap on any layer, or zone or plane copper of another net over or under a shield zone.

## Notes (reported, not graded)

- **Pair measurements.** Give both route lengths, their difference and the via counts for each pair, and the width and gap on each stretch where the two tracks run side by side. One guide gives a tighter match at 10 and 100 Mb/s: 50 mil (1.27 mm).
- **Width, gap and impedance.** The nominal differential impedance is 100 Ω. This board says what width and gap the board file's stackup gives for it, and why no gate grades it.
- **Plane under the pairs.** For each stretch of a pair, say which plane lies on the next layer and where the tracks run over no plane. The guides differ: one recommends continuous ground under the pairs, another keeps ground away from under them.
- **Copper under the jack.** List the layers with plane or zone copper under the jack's body, and its net. One guide allows metal under a jack with the transformers inside; another asks for no ground plane under the jack.
- **Ground on the same layer.** Give the smallest gap from a track of a pair to ground pour on its own layer, in track widths. One checklist asks for three widths and prefers five.
