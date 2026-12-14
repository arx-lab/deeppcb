# Crystal oscillator: placement and routing criteria

The circuit is a crystal at an IC's two oscillator pins, with its load capacitors and, where the schematic has one, a feedback or series resistor. The oscillator lines carry a small signal at high impedance. Long copper on them adds stray capacitance and picks up noise. Either can disturb the oscillation.

The schematic is fixed. Judge placement and routing only.

## How to grade

- Every item under Placement and Routing is a gate. The layout passes only if every gate passes.
- `general-preferences.md` applies: what is judged, how to measure, where a gate's number may come from, the band on a number, and NA.
- An oscillator line runs from an oscillator pin of the IC to the crystal pad on the same net. A capacitor branch runs from that crystal pad to the signal pad of the load capacitor on the same net. Measure each along the copper, from pad centre to pad centre, by the shortest way the copper gives.
- The ground plane is the starting board's ground fill on the layers that This board names.

## Placement

- **P1. Crystal at the oscillator pins.** The crystal sits close to the IC's two oscillator pins, and its load capacitors and any feedback or series resistor sit with it. The gap from each oscillator pin's pad to every other pad on that pin's net is at most 12 mm. This is a rule of thumb from general guidance. Fail: any such gap is longer than 12 mm by more than the band allows.
- **P2. Same side.** The crystal and its load capacitors are on the same side of the board as the IC. Fail: the crystal or a load capacitor is on the opposite side.
- **P3. Load capacitors at the crystal.** Each load capacitor sits next to the crystal pad it connects to. Its capacitor branch is no longer than the figure This board gives from the published layout. This gate's band is a half: a branch of up to one and a half times the figure passes. Fail: a capacitor branch longer than one and a half times that figure.

## Routing

- **R1. Short oscillator lines.** Each oscillator line is at most 12 mm long along the copper. This is the rule of thumb of P1, taken along the route. Fail: an oscillator line is longer than 12 mm by more than the band allows.
- **R2. Short ground connection at the load capacitors.** Each load capacitor's ground pad is joined to the ground plane close to the capacitor: by a via at the pad, or by a track or ground fill on the capacitor's layer that leads to a via into the plane. Measure the copper from the centre of the ground pad to the centre of the nearest via that joins it to the plane. It is no longer than the figure This board gives from the published layout. This gate's band is a half: a length of up to one and a half times the figure passes. A ground pad that lies in the plane's own fill meets the gate. Fail: the copper from a load capacitor's ground pad to the nearest such via is longer than one and a half times that figure.
- **R3. Ground beneath the oscillator.** Ground fill on another copper layer lies beneath the crystal, its load capacitors, the oscillator lines and the capacitor branches. A shared plane and a local ground area both count, on any other layer. Fail: the crystal, a load capacitor or a stretch of oscillator track lies over a place where no other copper layer has ground fill. The clearance holes around the layout's own pads and vias do not count.

## Notes (reported, not graded)

- **Signal lengths and vias.** Give the routed length and the via count of each oscillator line and each capacitor branch, the length of the copper from each resistor pad to the crystal pad on its net, and the total track on each oscillator net. Name any via in an oscillator line.
- **Symmetry.** Give the two capacitor branch lengths side by side, and say whether the two halves of the oscillator are laid out alike.
- **Capacitor grounds.** Give the gap between the two load capacitors' ground pads and the length of the shortest copper between them. Say whether that copper passes around the crystal.
- **Ground around the oscillator.** Say whether ground copper on the crystal's layer lies around the crystal, its capacitors and the oscillator lines, and where that copper is joined to the ground plane.
- **Spacing between the oscillator lines.** Where the two lines run side by side on one layer, give the smallest gap between them and the length of that run.
