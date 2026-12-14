# High-current paths: placement and routing criteria

A high-current path carries current from a supply to a load and back through pours, wide tracks and sometimes vias. Extra copper length adds resistance and inductance. A narrow passage, or too few vias where the current changes layer, crowds the current and heats the board locally.

The schematic is fixed. Judge placement and routing only.

## How to grade

- Every item under Placement and Routing is a gate. The layout passes only if every gate passes.
- `general-preferences.md` applies: what is being judged, how to measure, the three kinds of number and the band on them, and NA. Its High current gate judges the width of the copper against the currents This board names. The gates here judge the rest: distance, directness, layer changes and vias.
- "The path" is the stretches This board names, each with its two end pads and its current. A branch to a part that draws little current (a capacitor, a sense pad, a test pad) is not on the path.
- A via's capacity, for R3, is a rule of thumb: the value general guidance gives for its drill at a 10 °C rise. 0.20 A at 6 mil (0.15 mm), 0.55 A at 8 mil (0.20 mm), 0.81 A at 10 mil (0.25 mm), 0.84 A at 12 mil (0.30 mm) and 1.1 A at 16 mil (0.41 mm). A drill between two listed sizes takes the value of the larger. The table ends at 16 mil, so a group with a larger via cannot fail R3. Use these values whatever the copper weight. A plated hole of a footprint counts as a via.
- Figures marked "This board" are under This board, each with its kind and how it was measured. The band of `general-preferences.md` applies to each.

## Placement

- **P1. Short path between power pads.** Successive parts on the path sit close together, so that the current travels a short way on the board. This board lists the gaps to measure, pad edge to pad edge, and gives a figure for each gap or sum of gaps. Where This board gives a figure its own band, that band applies instead of the quarter. Fail: a gap, or a sum of gaps, is more than its figure.
- **P2. Bulk capacitor near the supply.** Each input bulk capacitor sits near the supply terminals it stands across. Measure the gap from each of its pads to the supply terminal on that pad's net. This board gives one figure for the smaller of the two gaps and one for the larger. Fail: the smaller gap or the larger gap is more than its figure.

## Routing

- **R1. Direct route.** On each stretch the current goes straight from one end pad to the other. Take the shortest passage through the copper that the High current gate counts for the stretch, from the edge of one end pad to the edge of the other, and compare it with the straight gap between the two pads. Fail: the passage is more than a quarter longer than the straight gap.
- **R2. No needless layer change.** Where the two end pads of a stretch are on the same layer, copper on that layer joins them. Copper on other layers may add to it. Fail: a stretch whose end pads are on the same layer and which has no copper passage between them on that layer, so that all its current must pass through vias.
- **R3. Via capacity at a layer change.** Where part of a stretch's current passes to another layer, the vias there carry it. R3 judges a stretch only where the layout has a track or a fill of the stretch's net on another layer than the end pads' own. A part's own pads and holes are not such copper. A stretch whose copper is all on the end pads' own layer has no layer change: nothing crosses, and R3 passes for it. Whether that copper is wide enough is the High current gate's question and is not asked again here. For a stretch with copper on another layer, the current that crosses is the stretch's current less what the copper on the end pads' own layer carries at a 20 °C rise, the band of the High current gate. Where that copper carries all of it, nothing crosses and R3 passes. Otherwise, at each end of the stretch, add the capacities (How to grade) of the vias that join the end pad's copper to the other layers; a via counts for the end pad it is nearer to. Stretches that share an end pad share its vias: add their crossing currents. Fail: at either end the sum is less than the current that crosses.
- **R4. Several vias at a bulk capacitor pad.** Where a pad of a bulk capacitor reaches its net's plane through vias, at least two vias in parallel join it. Fail: a bulk capacitor pad whose connection to its plane depends on a single via.
- **R5. Solid bonds at thermal vias.** Where a power device's thermal pad carries load current, its thermal vias join the fills of their net with copper all round. This board names the thermal pads and their vias. Fail: a thermal via joins a fill only through thermal-relief spokes.

## Notes (reported, not graded)

- **Path lengths.** Give the gap between the end pads and the length of the copper passage on each stretch, including the return.
- **Copper carrying the current.** Give the layers that carry each stretch, whether tracks or pours, and the share of the current each layer is credited with under the High current gate.
- **Via counts and sizes.** For each end of each stretch give the layers joined, the number of vias, their drills and the sum of their capacities. A second general guideline is stricter (one standard via per 200 mA, with no diameter); it is not the gate's number.
- **Where the vias stand.** Give the distance from each end pad's edge to the vias that take its current to other layers. General guidance asks for them close to where the current enters or leaves the pad, and gives no figure.
- **Copper around the thermal pads.** Say how the fill meets each thermal pad on its own layer: on which sides it continues into a wide area, and where a gap cuts it off.
- **Margin.** Where This board gives a higher rating than the current it grades at, give the High current gate's result at the higher figure as well.
