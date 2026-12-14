The KiCad 10 project in `project/` has a board, `{board}`. It holds a layout to review: {title}. The board has these {count} parts:

{list}

The layout started from an empty board: the outline, the layer stack, the supply and ground planes, and one part, {anchor}, placed and locked. That board is in `context/before/`, with the other parts standing in rows below the outline. Everything the board in `project/` has that the starting board has not is the layout: where the other parts were put, and every track, via and zone that was added.

Review the placement and routing of the layout. `context/instructions.md` says what to look for and how to grade it. `context/general-preferences.md` holds the rules that apply to every layout: what is being judged, how to measure, how firm the numbers are, and two more gates. Read both before you start.

`context/tools/README.md` describes tools for measuring the board, and what else is installed here. `context/plots/` holds KiCad's plots of the area the layout takes up. Use `context/before/` to see which planes the layout was given, and which rule-check errors the starting board already has.

Check every gate in `context/instructions.md` and every gate in `context/general-preferences.md`, also after one has failed. The layout fails if any gate fails.

When done, give your review as your closing message, in this order:

1. The first line: `VERDICT: PASS` or `VERDICT: FAIL`.
2. One line for each gate, in this form: the gate's label (`P1`, `R2`, `DRC`, `High current`), a colon, PASS, FAIL or NA, then the parts, nets or places it is about and the measurement or observation it rests on.
3. One line for each note.
4. Last, a fenced block in JSON, with exactly one entry for every gate in both files:

```json
{{"verdict": "PASS or FAIL",
 "gates": [
  {{"gate": "P1", "result": "PASS, FAIL or NA",
   "measured": "the numbers this result rests on, and where they were measured",
   "against": "what the gate's test compares them with: the order, the comparison, or the figure and its band",
   "na_reason": "for NA only: why the board has nothing the gate is about; else empty"}}
 ]}}
```

Output PNG renders that show what you found.
