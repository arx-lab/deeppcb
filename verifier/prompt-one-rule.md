The KiCad 10 project in `project/` has a board, `{board}`. It holds a layout to review: {title}. The board has these {count} parts:

{list}

The layout started from an empty board: the outline, the layer stack, the supply and ground planes, and one part, {anchor}, placed and locked. That board is in `context/before/`, with the other parts standing in rows below the outline. Everything the board in `project/` has that the starting board has not is the layout: where the other parts were put, and every track, via and zone that was added.

Review the layout against one rule only: "{rule}", which is in `context/general-preferences.md` and which gate {gate} of `context/instructions.md` names. `context/instructions.md` says what the board is and which nets and parts form the pairs. `context/general-preferences.md` holds the rule itself, and the rules that apply to every layout: what is being judged, how to measure, and how firm the numbers are. Read both before you start. Do not grade the rest of gate {gate}, nor any other gate.

`context/tools/README.md` describes tools for measuring the board, and what else is installed here. `context/plots/` holds KiCad's plots of the area the layout takes up.

Check the rule's four tests on every run of every pair that gate {gate} covers, also after one has failed. Look at the place itself, on the board or in the plots, for every stretch that decides a result.

When done, give your review as your closing message, in this order:

1. The first line: `VERDICT: PASS` or `VERDICT: FAIL`.
2. One line in this form: `{gate}`, a colon, PASS or FAIL, then the nets and places it is about and the measurement it rests on.
3. One line for each run of each pair, with the figure of each of the four tests.
4. One line for each note.
5. Last, a fenced block in JSON, with exactly one entry under "gates", and one under "runs" for every run of every pair:

```json
{{"verdict": "PASS or FAIL",
 "gates": [
  {{"gate": "{gate}", "result": "PASS or FAIL",
   "measured": "the numbers this result rests on, and where they were measured",
   "against": "which of the rule's tests, and its figure and band"}}
 ],
 "runs": [
  {{"run": "the two nets and the two ends", "usual_gap": 0.0, "free_stretch": 0.0, "stretch_at_pads": 0.0,
   "detour_at_pads": 0.0, "widest_gap": 0.0, "both_legs_percent": 0.0, "failed_tests": []}}
 ]}}
```

Output PNG renders that show what you found.
