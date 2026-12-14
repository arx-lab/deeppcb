# Length-matched memory byte lane: placement and routing criteria

This layout is one byte lane of a parallel memory bus (DDR3, DDR4, LPDDR and their kin): eight data lines, their mask line and the strobe pair that tells the receiver when to sample them. All of them have to arrive together. A line that is longer than the others, takes a different layer, or has one via more arrives late, and that time is taken straight out of the window in which the data can be sampled.

The schematic is fixed. Judge placement and routing only. A gate applies only to nets the lane has: skip the part of a gate that names something this lane lacks (for example a mask line), and never fail the layout for a missing net.

## How to grade

- Every item under Routing is a gate. The layout passes only if every gate passes.
- `general-preferences.md` applies: what is judged, how to measure, the kinds of number and their bands, and NA.
- "The lane" is the nets named under This board: the data lines, the mask line and the two legs of the strobe pair. "The length" of a net is its routed length from its pad at one end to its pad at the other. Give each net's length to 0.01 mm. A net that is not routed from end to end fails every gate that needs its length.
- "The pad field" of an end part is the smallest rectangle that holds all of that part's pads. Between the two pad fields is the lane's open run.

## Placement

The layout places one of the lane's two end parts. There is no placement gate: where the part stands, and how it is turned, shows in the lane's lengths, layers and vias, which the routing gates judge. Give the distance between the two parts' lane pads in a note.

## Routing

- **R1. Lane matched in length.** The longest and the shortest net of the lane, the two strobe legs included, differ in length by at most 50 mil (1.27 mm) (a rule of thumb for a byte lane, the most lenient of the general figures). Fail: a larger difference between any two nets of the lane.
- **R2. Strobe legs matched.** The two legs of the strobe pair differ in length by at most 20 mil (0.508 mm) (a rule of thumb, the most lenient of the general figures). Fail: a larger difference.
- **R3. Strobe routed as a pair.** Between the pad fields the two strobe legs run on the same layer, next to each other, with no track, via or pad of another net between them. Fail: a stretch between the pad fields where the legs are on different layers, or where copper of another net lies between them. The rule "Pair kept together" of `general-preferences.md` holds too, for the strobe pair's run from one end part to the other. Fail: as that rule says.
- **R4. One layer for the lane.** Between the pad fields, every net of the lane, the strobe included, runs on the same layer or layers as the others. Fail: one net of the lane on a different layer from the rest for a stretch of its open run.
- **R5. Same number of vias.** Every net of the lane has the same number of vias. Fail: two nets of the lane with different via counts.
- **R6. Unbroken plane under the lane.** Each track of the lane runs over the filled copper of one plane on an adjacent layer, under its full width, from one end to the other. It does not cross a split between two planes or a void, and it does not run where neither adjacent layer has plane copper. The clearance holes of the lane's own pads and vias count as plane copper, even where a hole of another net overlaps them; so does a strip of plane that the fill leaves out at the rim of such a hole where no other hole, split or edge opens the plane. Fail: a stretch of track that crosses a split; a place where its plane has no copper across the track's whole width (`general-preferences.md`, "Plane under a track"); or a stretch that has plane copper on neither adjacent layer.
- **R7. Point to point.** Each net of the lane is one path from its pad at one end to its pad at the other. Fail: a branch on a net of the lane, or a piece of track or a via that leads nowhere.

## Notes (reported, not graded)

- **Lengths.** Give a table: for every net of the lane its length, its layers and its number of vias; the difference between the longest and the shortest; and the difference between the two strobe legs. Tighter figures exist for particular controllers: ±10 mil (0.254 mm) for data against the strobe, and 1 to 5 mil between the strobe legs. Say whether the lane meets those too. This board gives the published layout's lengths for comparison.
- **Meanders.** Say where length was added and on which nets, and how far apart the turns of each meander are. A net that gains its length by a detour away from the rest of the lane, instead of by meanders in its own run, is worth a remark. Some guides ask for four or five track widths between the turns; in a short fan-out there is no room for that.
- **Which plane.** Say which plane lies beside the lane's layer and whether it is ground or a supply. Most guides ask for ground under a data lane; one accepts the memory's own supply plane.
- **Width and spacing.** Give the track width of the lane, the gap of the strobe pair, and the smallest gap between two nets of the lane between the pad fields. This board says what the board file's stackup gives for the nominal impedance, and why no gate grades it.
