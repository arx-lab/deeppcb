# Kelvin current sensing: placement and routing criteria

A current-sense shunt turns a current into a voltage of a few millivolts to a few tens of millivolts. Two sense lines carry that voltage to an amplifier or a monitor IC. A small voltage picked up on the way, or dropped in copper that the load current shares, is a large error. So the lines start on the shunt itself, run together as a pair, are alike, and are short.

The schematic is fixed. Judge placement and routing only.

## How to grade

- Every item under Placement and Routing is a gate. The layout passes only if every gate passes.
- `general-preferences.md` applies: what is being judged, how to measure, the three kinds of number and the band on them, and NA.
- "The sense lines" are the two lines from the shunt's sense pads to the amplifier's two input pins, each through its series resistor. "The filter" is the series resistors in the sense lines and the capacitors between the lines. This board names the pads, the pins and the nets.
- Two tracks run "side by side" where they are on the same layer, parallel, and no farther apart than the pair gap This board gives, measured between the track edges.
- Figures marked "This board" are under This board, each with its kind and how it was measured. The band of `general-preferences.md` applies to each.

## Placement

- **P1. Filter at the amplifier.** The filter sits at the amplifier's input pins, not at the shunt. For each line a filter part is on, measure two gaps: from the part's pad on that line to the amplifier's pin, and from the part's pad on that line to the shunt's sense pad. For a series resistor these are its amplifier-side pad to the pin and its shunt-side pad to the sense pad. Fail: a filter part with a smaller gap to the shunt's sense pad than to the amplifier's pin. Fail: a filter part whose gap to the amplifier's pin is more than the figure This board gives.
- **P2. Same side.** The shunt, the filter parts and the amplifier are on the same side of the board, so that the sense lines need no via. Fail: the shunt or a filter part on the side opposite the amplifier.

## Routing

- **R1. Kelvin connection.** Each sense line reaches the shunt on its sense pad and nowhere else, as copper of its own, and touches no current pad. Fail: a sense line that reaches the shunt anywhere but on its sense pad. Fail: copper of a sense line that touches a current pad of the shunt.
- **R2. A coupled pair.** Between the shunt and the series resistors the two sense lines run side by side. They are apart only where they leave the shunt's sense pads and where they reach the resistors' pads. For each line, take its routed length from the sense pad to the resistor's pad and subtract the length that runs side by side with the other line. What remains is its length run alone. Fail: either line's length run alone is more than the figure This board gives. From the filter to the amplifier's pins the pads set the gaps; R3 and R4 judge that stretch.
- **R3. Identical lines.** The two sense lines are alike from the shunt's sense pad to the amplifier's pin: the same track widths, the same layer or layers, the same number of vias, and the same routed length. For the length, the target for the longer line is the length of the shorter line. Fail: a track width or a layer used on one line and not on the other. Fail: a different number of vias. Fail: the longer line is more than a quarter longer than the shorter.
- **R4. Nothing between the pair.** Where the sense lines pass a via, a pad or a part that is not on the sense lines, both lines pass it on the same side. The amplifier's own pins between its two input pins do not count. Plane fill between the lines where they are apart does not count either: R2 judges how far apart they run. Fail: a via, a pad or a part that is not on the sense lines lies between the two lines.
- **R5. Short lines.** The shunt sits near the amplifier and the sense lines go to it directly. Measure the routed length of each sense line from the shunt's sense pad, through its series resistor, to the amplifier's pin; the resistor's body adds nothing. Fail: either line is longer than the figure This board gives.

## Notes (reported, not graded)

- **Lengths and vias.** Give the routed length, the track width and the number of vias of each sense line, the difference in length, and each line's length run alone.
- **Gap of the pair.** Give the gap between the two sense tracks on each stretch where they run side by side, and the gap from the filter to the amplifier's pins.
- **Shunt's distance.** Give the gap between each sense pad of the shunt and the amplifier pin of its line.
- **Wasteful but passing.** Where a line meets its figure but wanders, or the pair runs wider than the pads it joins need, say so.
