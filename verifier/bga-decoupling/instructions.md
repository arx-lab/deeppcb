# BGA decoupling: placement and routing criteria

This task places the decoupling capacitors of a ball grid array (BGA) and connects them to its supply and ground balls. When the chip switches, current flows from a capacitor to a supply ball and back through ground. Every length of track in that loop adds inductance, and the supply voltage at the ball dips further as the current rises.

The schematic is fixed. Judge placement and routing only.

## How to grade

- Every item under Placement and Routing is a gate. The layout passes only if every gate passes.
- `general-preferences.md` applies: what is judged, how to measure, the kinds of number and their band, words without a number, and NA.
- This board names the rails, the balls of each rail, and the local and bulk capacitors of each rail. A group of balls that This board names counts as one ball: measure to the nearest ball of the group.
- **The ball a capacitor stands at** is the ball of its rail nearest its supply pad. Measure the gap between the copper of the pad and the copper of the ball pad in plan view, through the board: the capacitor may be on the other side.
- **To follow the copper from a pad**, go along the tracks and filled copper on the pad's own layer. Lengths are routed lengths, from the centre of the pad to the centre of the via or pad that is reached.

## Placement

- **P1. Local capacitor at its ball.** Each local capacitor stands close to a supply ball of its rail, under the BGA or beside it. The gap between its supply pad and the ball it stands at is no more than two ball pitches, a figure from the footprint, which This board gives. Fail: a local capacitor whose gap is larger than two ball pitches, beyond the band.
- **P2. One local capacitor to a ball.** The local capacitors of a rail stand at different balls of that rail, as far as the balls go. Fail: two local capacitors of one rail stand at the same ball while another ball of that rail has none.
- **P3. Smallest capacitor nearest.** Where a bulk capacitor and a local capacitor of one rail stand at the same ball, the local capacitor does not stand behind the bulk capacitor. Compare the gap from each one's supply pad to that ball. Fail: the local capacitor's gap is greater than the bulk capacitor's by more than the length of the local capacitor's body (1.0 mm for the 0402 footprint). This allowance is hard: no band is added to it.

## Routing

- **R1. A connection of its own for each local capacitor.** Each pad of each local capacitor reaches a via or a ball pad of its net without passing through the pad of another capacitor. Follow the copper from the pad. Fail: every way from the pad to a via or ball pad of its net passes through the pad of another capacitor.
- **R2. Short track from each local capacitor pad to its via.** Follow the copper from each pad of each local capacitor to the nearest via or ball pad of its net. Where the way passes through the pad of another capacitor, R1 judges that; measure here only as far as that pad. A track to a via is no longer than the figure This board gives (the published layout's own figure). This gate's band is a half: a track of up to one and a half times the figure passes. A pad joined to a ball pad of its net on one layer, with no via on the way, has no fan-out of its own: that track is no longer than the R2 and R3 figures added together, and the band of `general-preferences.md` applies. Fail: a track to a via longer than one and a half times the figure. Fail: a track straight to a ball longer than the two figures added together, beyond the band.
- **R3. Short fan-out from each supply and ground ball.** Each ball that has a net reaches a via of its net beside it. Follow the copper on the BGA's side from the ball to the nearest via of its net, or to a capacitor pad of its net if that comes first. Its length is no more than the figure This board gives (the published layout's own figure). No via stands in a ball pad. Fail: a length greater than the figure, beyond the band. Fail: a via whose land overlaps the copper of a ball pad.
- **R4. Ground plane left whole under the BGA.** Inside the outline of the BGA that This board gives, the layer of the ground plane carries the plane and the clearance holes of vias, and nothing else. Fail: inside that outline, a track on the ground plane's layer, a zone of another net on that layer, or a cut-out that the layout made in the plane.

## Notes (reported, not graded)

- **Shared vias.** List each via on which the pads of two or more capacitors end, with the capacitors, and say whether it is also the via of a ball. General guidance asks for a via for each capacitor pad where that is possible. R1 fails only a pad that has no way of its own.
- **Loop of each local capacitor.** For each local capacitor give the distance between the via its supply pad reaches and the via its ground pad reaches, the ground balls on that ground via, and the ground ball nearest the capacitor's supply ball.
- **Mounting.** Give the width of each track from a capacitor pad to its via, the number of vias at each pad, and the land and hole of the vias. Say where a via stands inside a capacitor pad: the board file names no via-filling process. For the bulk capacitors give also the length of each pad-to-via track.
- **Balls without a local capacitor.** List the supply balls at which no local capacitor stands.
- **Clearance holes in the ground plane.** Where the clearance holes of neighbouring vias join into one opening in the ground plane, give its place and its length.
