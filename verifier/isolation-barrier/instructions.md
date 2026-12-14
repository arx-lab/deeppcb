# Galvanic isolation barrier: placement and routing criteria

An isolation barrier separates two circuits that share no conductor: each has its own supply and its own ground. A few parts bridge it: the isolator or isolated converter, and sometimes a capacitor rated for the voltage. The barrier is only as good as its narrowest place. Copper of one circuit that comes close to copper of the other, on any layer, shortens the path for a discharge through the air or along the board.

The schematic is fixed. Judge placement and routing only. A gate applies only to what the board has: skip the part of a gate that names something this board lacks, and never fail the layout for a missing part.

## How to grade

- Every item under Placement and Routing is a gate. The layout passes only if every gate passes.
- `general-preferences.md` applies: what is judged, how to measure, the three kinds of number and their band, and NA. Figures marked "This board" are under This board.
- "The two sides" are the two circuits. This board names the nets of each side and the parts that belong to one side only.
- "A bridging part" has pads on both sides: the isolator or converter, and a capacitor across the barrier. This board names them.
- "The gap" is the band of board between the two sides that carries no copper. This board says where the given planes leave it.
- Copper here means pads, tracks, vias and filled zones. A distance between the two sides is measured in plan view, from the edge of any copper of one side to the edge of any copper of the other, whatever layers the two are on.
- The given planes are not judged against each other. Copper that the layout adds is judged against the given planes and against the layout's other copper.

## Placement

- **P1. Each part on its own side.** A part whose pins are all on one side's nets stands on that side of the gap. A bridging part stands across the gap, each pad on the side of its net. Fail: a pad that lies, wholly or in part, beyond the gap, on the side that is not its net's.
- **P2. Bypass capacitors at the converter.** Each bypass capacitor that This board names sits close to the pin it serves. Measure from the capacitor's supply pad to the nearest pad of the converter or isolator on the same net. The yardstick is the published layout's own distance (This board). A bulk capacitor that This board names may stand farther when another part on the same net stands between it and the pin: that part has a pad on the net that is nearer to the pin than the capacitor's supply pad is, and nearer to the capacitor's supply pad than the pin is. For such a bulk capacitor the yardstick is the figure This board gives for a bulk capacitor behind another part. Fail: a bypass capacitor farther from its pin than its yardstick and its band.

## Routing

- **R1. Clear space under the bridging parts.** Under each bridging part, the strip between the facing edges of its two pad groups is free of copper on every layer: no track, no via, no pad of another part, no filled zone. This board gives each strip. Copper that reaches no more than 0.05 mm into a strip is not counted: pad edges and zone fills are drawn to that accuracy. Fail: copper that the layout placed or drew reaches further than that into a strip, on any layer.
- **R2. The two sides keep their distance.** Nowhere does copper of one side come closer to copper of the other than the bridging parts' own pads do. The figure is the smallest gap between the two pad groups of a bridging part, read from the footprints (This board). Fail: an approach closer than that figure and its band, on one layer or between two layers in plan view. A track, via or zone that crosses the gap is such an approach, at zero distance.

## Notes (reported, not graded)

- **Closest approach.** Give the closest pair of copper shapes of opposite sides on each layer and in plan view: which shapes, where, and how far apart. Say whose copper each is, the layout's or a given plane's, and compare with the width of the gap between the given planes.
- **What a standard would ask.** The clearance and creepage that an end product needs come from its safety standard at its working voltage. The board states neither, so no gate uses such a number. For the reader: one guide's rules of thumb are 3.2 mm for basic insulation and 6.4 mm for reinforced insulation.
- **Capacitors across the barrier.** Give the distance of each capacitor that bridges the barrier from the converter, and say which of them are fitted. One guide wants such a capacitor close to an integrated converter that switches at tens of megahertz. It is not graded here.
- **Capacitor distances.** Give P2's distance for each bypass capacitor, and the distance of its ground pad from the converter's ground pin.
- **Order at the input.** Say which part stands nearer the converter's input pin, the bulk capacitor or the TVS diode, and what lies between.
