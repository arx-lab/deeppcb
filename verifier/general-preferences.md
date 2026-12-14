# General placement and routing rules

These rules apply to every task, whatever skill is being verified. Every verifier is this file together with the
task's own criteria (`instructions.md`). Where the two differ, the task's criteria say so in words, and they win.
Otherwise this file holds.

## What is being judged

The review measures the common sense of the layout: whether it was placed and routed the way an experienced
electrical engineer or board designer would do it without being told. Every gate is a general practice of that kind.
A number that only the datasheet of one chip gives is not held against the layout. Do not add requirements of your
own, and do not fail a layout for something no gate names.

## The board and the layout

- **The starting board** (`context/before/`) is empty apart from its outline, its layer stack, its supply and ground
  planes, and the task's parts. One part, the anchor, is placed and locked. The other parts stand in rows below the
  outline. There are no tracks, no vias, no net classes and no keep-out areas. (A few boards keep areas that only
  hold the planes' fill out of a place, so that the planes have the shape they had. They forbid nothing else.)
- **The layout** is everything the reviewed board has that the starting board has not: where the parts were put, and
  every track, via and zone. All of it is judged.
- **The planes of the starting board** are not the layout's work. They cannot fail a gate as they were given. Where
  the layout changed a plane (cut it, moved its edge, removed it), the change is the layout's and is judged.
- **The anchor** may not be moved. A moved anchor fails the DRC gate.
- **Pads without a net** belonged to connections that went to parts which are not on this board. Nothing is expected
  at them, and copper may not touch them.

## How to measure

Use these definitions unless a gate gives its own.

- **Distance between two parts or pads**: the gap between the facing edges of their copper pads, in plan view. It is
  not measured centre to centre, nor between courtyards.
- **Routed length**: along the track centrelines, from pad centre to pad centre, through vias. The via barrel adds
  nothing. Through a pour, take the shortest passage through the filled copper.
- **Gap or clearance**: edge to edge between the copper shapes, on the same layer.
- **Plane under a track**: the filled copper of the track's plane, on the layer that the gate names or that the stackup
  of the starting board gives. A track is off its plane where, at some point along it, no plane copper lies across its
  whole width: a split between two pieces of plane, a slot, the edge of the plane, an opening, a track or a zone of
  another net in the plane's layer, or clearance holes of other nets that run together with no plane copper between
  them, that leave no plane copper across the width. A hole or a gap that takes away only part of the width leaves the
  track on its plane, however deep. The clearance hole of one via or one pad of another net does not take a track off
  its plane, even where it reaches across the whole width. The clearance holes of the track's own pads and vias, and for
  a track of a pair its partner's too, count as plane copper, even where a hole of another net overlaps them; so does a
  strip of plane that the fill leaves out at the rim of such a hole where no other hole, split or edge opens the plane.
  Measure the filled copper as the board was saved, not the zone's outline, and measure across the width, not by samples
  along the centreline. A gate may set stricter terms, and then says so.
- **Two tracks running together**: measure the gap over each stretch where they run side by side, and report how long
  each stretch keeps the required gap. Do not take one figure for the whole length.
- **Vias**: count physical vias. A via that passes through several layers is one via.
- **Sharp corners.** A track segment at least as long as the track is wide is a full segment; a shorter one is a short
  segment, often a slip of the drawing. The turn between two full segments that follow each other along a track is their
  change of direction, measured from the one to the other across any short segments between them: 0 degrees is straight
  on and 90 degrees a right angle. A turn or a joint within one degree of 90 degrees counts as 90, and one within one
  degree of 45 degrees counts as 45. A sharp corner is a turn of 90 degrees or more, so that the two full segments meet
  at an inside angle of 90 degrees or less. Two full segments joined end to end at such a turn are a sharp corner. The
  turn is not a sharp corner:
  - where a diagonal takes it up: leave out the short segments shorter than 0.4 times the track's width, and no joint of
    what is left turns the track by 90 degrees or more. A 45-degree piece shorter than that leaves the inside corner of
    the copper square (a definition from the track's width, with no band);
  - where it is a curve: an arc, or short segments none of whose joints turns the track by 45 degrees or more;
  - where a joint of it lies inside the copper of a pad or via of the track's own net;
  - where three or more track segments meet at one point: that is a branch, and the gates on branches and stubs judge
    it.
  Name in a note each short segment measured across, with its length.

## Numbers in the gates

- **Where a number may come from.** A gate's number is one of three kinds, and the gate says which.
  1. *From the board itself*: the stackup in the board file, the part's own footprint, the values in the schematic.
     "This board" gives the figure and how it was worked out.
  2. *A rule of thumb*: a figure that general layout guidance for the skill gives and that designers carry in their
     heads. Where the guidance gives several, the gate uses the most lenient.
  3. *The published layout's own figure*: where general guidance says only "close", "short" or "small", the yardstick
     is what the designers of this board achieved with these parts, measured on their layout. "This board" lists
     these figures. A layout that does as well as theirs passes.
  A number that only the datasheet of the chip on this board gives is never a gate's number. A review may mention it
  in a note.
- **A number is a target with a band.** A measured value that meets the target passes. A value beyond the target, but
  by no more than a quarter of it (more than the target for a maximum, less than it for a minimum), passes too. A value
  beyond the band fails. A gate may set its own band instead, and then says so.
- **Hard limits.** A gate marked *hard* has no band.

## Words without a number

"As close as possible", "as short as possible", "direct", "compact", "away from", "small" and the like are never
judged by whether something closer or shorter could have been drawn. On an empty board something closer can always be
drawn. Each gate that uses such a word gives its own test: an order ("nearer to the pin than the bulk capacitor is"),
a comparison ("shorter than", "inside the outline of"), or a yardstick of one of the three kinds above. Judge by that
test alone. Where a layout meets the test but looks wasteful, say so in a note.

## Results

- Each gate gets one result: PASS, FAIL or NA.
- NA is allowed only when the board has nothing the gate is about: the task lacks the part or the feature, as "This
  board" says. Give the reason. NA does not fail the layout.
- Items under Notes, and the preferences below, never change a result.

## Gates

These are gates like the gates in the task's own criteria: a layout that fails one of them fails, whatever else it passes.

- **DRC. Everything is connected, and KiCad's rule check shows no new error.** Run KiCad's rule check with the zones
  filled again.
  - *Connections.* Every pad that shares a net with another pad on the board is joined to it by copper. No connection
    is left open. This includes the several pins of one part that are on the same net: copper on the board joins all of
    them. Fail: any unconnected item.
  - *Errors.* The check shows no error that the starting board does not also show. Every part is on the board, inside
    the outline, and the anchor is where it was.
  - *Not counted:* warnings; an error the starting board already has; an error that lies inside one footprint and
    would be there wherever the part was placed (for example `footprint_type_mismatch`); `starved_thermal` (a pad
    joined to a pour by fewer spokes than the pour's setting asks for: the pad is connected, which is what the check
    above asks, and whether the copper is enough is the High current gate's question); and `zones_intersect` between
    two zones of the same net, which is only about their priorities (the copper is one net and merges).
- **High current. Copper on a high-current path is wide enough for its current.** "This board" says which paths carry
  high current and how much, as the circuit itself shows it (the rating of a regulator, a fuse, a connector). A task
  whose board facts name none gets NA. Judge the path, not the net: a branch from a high-current net to a small part
  that draws little current (a sense pin, a divider resistor, a capacitor) is not on the path, and may be thin.
  - *Target and band.* At every place on the path, the copper carries the current with a temperature rise of no more than
    10 °C, the conventional allowance. A rise of up to 20 °C, which the same source allows where the board permits, is
    the band. Narrower copper than the 20 °C width fails.
  - *The width.* Use the formula of IPC-2221, I = K × ΔT^0.44 × A^0.725. Here I is the current in amperes, ΔT the rise
    in °C, and A the copper's cross-section in square mils. K is 0.048 for an outer layer and 0.024 for an inner layer.
    Take the copper thickness from "This board", or else from the board's stackup, or else assume 35 µm (1 oz) on outer
    layers and 17.5 µm on inner layers.
  - *Pads.* A part's own pads are not judged: the footprint sets them. The gate judges copper from where it leaves a
    pad. Copper inside a pad's outline is part of the pad. So is the mouth of a pad: copper that runs along the current
    no farther than its own width and is at least as wide as each pad it joins is across the current, such as a flare at
    a pin, a bridge between two pads that nearly touch, or the last stretch into a pad from a row of vias. Judge the
    copper beyond the mouth.
  - *Several conductors.* Copper on several layers, joined at both ends by enough vias, adds up: add the currents each
    layer carries. Passages that run side by side between the same two places add up in the same way. Where the path
    is a pour, use its narrowest neck between the pads it joins. Thermal spokes count only by their own width.
  - *In the review.* Give the narrowest width on each stretch of the path, where it is, its layer, and the current it
    carries at 10 °C and at 20 °C.
  - *Sources.* The formula is the usual fit to the chart of IPC-2221, section 6.2. Advanced Circuits, "Trace Width
    Calculator": "For IPC-2221 internal layers: k = 0.024, b = 0.44, c = 0.725", "For IPC-2221 external layers: k =
    0.048, b = 0.44, c = 0.725", "where k, b, and c are constants resulting from curve fitting to the IPC-2221 curves".
    Altium, "IPC-2221 Calculator for PCB Trace Current and Heating": "There is also a single formula given in IPC-2221
    Section 6.2", and "The IPC-2221 calculator in Altium assumes the allowed temperature rise is limited to ∆T = 20 °C."
    The two rises: Sierra Circuits, "Role of PCB Trace Current Capacity in Design": "Conventionally, a temperature rise
    of 10°C is allowed above the ambient temperature of 25°C. In case board material and design permit, it is even
    possible to allow for a 20°C temperature rise." Saved in `research/sources/high-current/`.

## Differential pairs

This section holds only for a task whose criteria name it. There its words hold for every gate, and each rule below
holds where a gate names it. The gate gives the figure where the rule asks for one, and its parts and its measure where
the rule leaves them to the gate.

- **Words.** A pair is two conductors that carry one signal as the difference between them. A route is one conductor
  between two end pads named under This board. Follow it through series parts even where the net name changes; where a
  switch gives a conductor more than one way, each way is a route of its own. A run is the part of a route between two
  successive parts on it. A route's length is the sum of its runs; the parts themselves add nothing. A break-out is the
  track within 0.25 in (6.35 mm), measured along the track, of a pad or via that the track ends on or passes through. It
  is the general guides' limit for the track that leaves a package. Two gaps that differ by less than 0.02 mm are the
  same gap.
- **Series parts side by side.** Where a pair passes through series parts (coupling capacitors, resistors, links), the
  two parts at the same place on its two conductors sit side by side. Corresponding pads of the two parts are level
  across the direction the pair travels: one is offset from the other, along that direction, by no more than the length
  of one pad (a figure from the footprint, given under This board). Fail: a larger offset between the two series parts
  of a pair.
- **Protection at the connector.** The electrostatic discharge (ESD) protection sits at the connector. Counted along the
  copper from the connector, each conductor reaches its first protection pad before any of the parts the gate names. How
  near the protection stands is measured as the gate says, against the gate's own figure. Fail: a conductor on which a
  part the gate names comes before its first protection pad, counted along the copper from the connector; or a conductor
  whose protection stands farther from the connector than the gate's measure and figure allow.
- **Pair width and gap.** At every place along a run the two tracks of a pair have the same width. Outside the
  break-outs they run side by side at one gap and keep one width on each layer. They part or change gap only inside a
  break-out, or in a bump that makes up length. No via or pad of another net lies between the two tracks, apart from a
  ground pad that a protection array's own footprint puts there, with the via at that pad. Fail: two tracks of a pair
  with different widths at the same place; a stretch outside the break-outs where the tracks run apart, change gap or
  change width, other than a length bump; or a via or pad of another net between the two tracks.
- **Length match within each pair.** The two routes of a pair differ in routed length by no more than the figure the
  gate gives; where a switch gives the pair more than one way, compare the two routes of each way. Fail: a pair whose
  two routes differ by more.
- **Space between pairs.** Outside the break-outs, the gap between a track of one pair and a track of another pair on
  the same layer is at least three times the gap between the two tracks inside a pair (the most lenient of the general
  rules; where the two pairs have different gaps, use the smaller). Fail: a smaller gap between two pairs outside the
  break-outs.
- **Stubs.** Each conductor is one path through its pads. It enters each protection pad and leaves from it, with no
  branch to it, and no track runs on past its last pad. Fail: a branch from a conductor, or a track end that leads
  nowhere.
- **Bends.** No track of a pair has a sharp corner (general-preferences.md, How to measure). Fail: a sharp corner on a
  track of a pair; give where it is, its two full segments and any short segments between them.

## Pairs kept together

This section holds only for a gate that names its rule. It is a section of its own, apart from "Differential pairs": its
words hold for this rule alone and change no other rule or gate.

- **Pair kept together.** The two legs of a pair run as one line from end to end. They part only where they must, for a
  short way, and come back together each time.

  *Only an addition.* This rule excuses nothing. What another rule or gate fails still fails, also where this rule would
  allow it or does not judge it.

  *Words.* A run is the pair's way from the two pads where its two nets begin to the two pads where they end: at an end
  part, or at a series part, behind which the next run begins. A part whose pads the legs only pass on their way, such as
  a protection array or a pull-up resistor, does not end a run. The usual gap is the gap, edge to edge, that the pair keeps
  for the greatest length of the run. The legs are together where both are on the same layer with a gap of no more than
  three times the usual gap, or 0.5 mm if that is more. Anywhere else they are apart. A stretch apart ends only where the
  legs are together again for at least 0.25 mm: bumps with less than that between them count as one. The fan-out is the
  stretch from the run's end pads to the first place where the legs are together. A stretch is at a pad or via where a pad
  or via that one of the legs passes through stands on it, or within 0.3 mm of its ends. Track inside the pad field of a
  ball-grid part, the box around all its pads, is not judged.

  1. *Short stretches.* A stretch apart is at most 2.5 mm long, measured along either leg (a rule of thumb: 100 mil).
     Length is added by a series of short bumps, with the pair together again after each one, and not by one long bump or
     detour.
  2. *At pads and vias.* Where pads or vias hold the legs apart, the fan-out included, the stretch may be up to 0.25 in
     (6.35 mm) long (a rule of thumb: the general guides' limit for the track that leaves a package). That room is for the
     way to the pads and vias, not for adding length: between the fan-outs, a leg is in such a stretch at most 2.5 mm
     longer than the shortest track between the stretch's two ends in steps of 45 degrees. More than that is one long bump,
     and test 1 fails it.
  3. *No wide parting.* In a stretch apart the gap is at most 1.5 mm (the widest on the published boards that were
     measured), taken in plan view to the nearest track of the other leg. Where both legs reach a pad of one part there,
     the gap may be as wide as those two pads are apart, centre to centre, if that is more. This test does not hold for the
     fan-out.
  4. *Bumps on one leg.* Where the legs are uneven, the shorter one gets the bumps and the other runs straight on. Where
     the whole pair must be longer, both legs bend together at the usual gap. A bump is a stretch, not at a pad or via and
     not in the fan-out, where the gap is off the usual gap by more than a quarter of it (at least 0.05 mm). Add up for
     each leg what its bumps add over the shortest track between their ends in steps of 45 degrees. The smaller of the two
     sums is at most 3% of the run's length, which is the mean of the two legs (a little more than the most on the published
     boards that were measured).

  `measure.py pairing` measures all four, run by run. The figures have the usual band of a quarter: 3.125 mm, 7.94 mm, a
  quarter more than the 1.5 mm or the pads' distance, and 3.75%. They are the same for a slow pair as for a fast one: a low
  signal speed is no reason for careless routing, and does not excuse a failure. Fail: on any run, a longer stretch apart,
  a longer detour at a pad or via, a wider parting, or bumps on both legs that add more; or a leg that no track joins from
  end to end.

## Preferences

A layout that does not follow one of these is flagged in the review with a note. It is not failed for it: these preferences on their own leave the result a PASS.

1. Traces should be octolinear, only running horizontally, vertically, or in 45-degree diagonals
2. Edges of fills, pours, or zones should also be octolinear, running horizontally, vertically, or in 45-degree diagonals.
3. Fills and pours should not contain 90 degree angles, or sharper ones. At every corner the edge should turn by 45 degrees, so that the two edges meet at 135 degrees.
4. Traces should avoid sharp corners (How to measure) where possible, opting for 45 degree corners unless tightly space constrained.
