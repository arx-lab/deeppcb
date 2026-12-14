# Tools for measuring the board

## measure.py

`context/tools/measure.py` reads a board with KiCad's own Python module and prints exact positions, distances,
lengths and angles. It never saves the board. A length or an angle read off a picture is an estimate; these
are measured from the board file.

    python3 context/tools/measure.py project/BOARD.kicad_pcb COMMAND [arguments]

    parts REF...             each part: what it is, where it is, the net on every pad, the zone under every pad
    nets REF...              the nets on those parts: their pads here and elsewhere, and their routed length
    lengths NET...           routed track length of nets, by layer, with vias and pads (NET may be a pattern: CAN*)
    distance A B...          between parts or pads (REF or REF.PAD): centre to centre, the gap between their boxes,
                             and the gap between their copper edges
    path REF.PAD REF.PAD     the routed length along tracks and vias from one pad to another on the same net
    neck REF.PAD REF.PAD     the narrowest place of the copper (tracks and zone fills) between two pads of one net,
                             and the current that width carries by IPC-2221
    coupled NET_A NET_B      how much of two nets runs side by side on the same layer, how far apart, and where they
                             part; and where the pair changes layer, the offset between its two vias
    pairing P1 P2 N1 N2      a pair from part to part, each leg given by its two end pads: where the legs run together,
                             every stretch where they are apart, and the length that bumps add to each leg
    angles [NET...]          direction of every track segment, every bend, the turns between full segments, and the
                             corners of zone outlines
    under NET...             what zone fill lies on the other copper layers under the tracks and pads of a net: by
                             area, then each place with no fill and what opens the plane there
    zones                    every zone: net, layers, extent, filled area
    extent REF...            the area these parts take, and the area all tracks and zones take
    joined REF...            for every net on these parts: which of its pads the copper joins, and which it does not
    drc REF...               KiCad's own rule check, sorted into what concerns these parts and what does not

Positions and lengths are in millimetres, in the board's own coordinates as the KiCad board editor shows them:
x to the right, y downward. Add `--help` after a command for its options.

What the numbers are:

- `distance` gives, as before, the gap between boxes drawn around pads and courtyards. Under it, it gives the gap
  between the copper edges of the pads in plan view, exactly (curves drawn to within 0.0001 mm): for two pads, the
  gap between them; for two parts, the closest copper, and for each pad of the first part the nearest pad of the
  second on the same net, with the gap between their copper edges. This is the gap the general preferences mean by
  a distance between copper ("between facing copper edges in plan view").
- `path` follows tracks and vias, not zone fills, and measures from pad centre to pad centre. A track reaches a
  pad if its copper touches the pad anywhere along its length, whether or not a segment ends there. Each via the
  route changes layer at counts once, whatever layers it spans: a through via from F.Cu to B.Cu is one via on a
  board of any number of layers. A via adds no length. Of routes equally long, the one through fewest vias is taken.
- `neck` gives the width of the narrowest place of a net's copper between two pads: the widest circle that can
  be slid inside the copper from touching one pad to touching the other. The copper is the net's zone fills,
  tracks and pads together. A route changes layer at a via or at a pad with a hole, and is printed when it does;
  `neck` does not say whether a via can carry the current. Where the copper runs in several passages side by
  side (two tracks, the spokes of a thermal relief), the widest passage counts, not their sum.
  Under the width, `neck` gives the current that width carries on its layer at a 10 °C and a 20 °C rise, by the
  High current gate's formula (IPC-2221: I = K × ΔT^0.44 × A^0.725, K 0.048 on an outer layer and 0.024 on an inner
  one). The copper's thickness is taken from the board's stackup, or else 35 µm outer and 17.5 µm inner; it says
  which. Where "This board" gives another thickness, give it: `--thick 0.07` for every layer, `--thick F.Cu=0.07`
  for one (a figure for every layer is applied first, then those for one layer). `--amps A` adds the width that
  current needs at each rise.
  The narrowest place is often where the copper meets an end pad. `neck` then says so and gives the extent of the
  pad's copper in x and y. Whether that copper is the pad's mouth (High current, *Pads*) it does not judge: that
  depends on which way the current runs, and is judged by hand. Once you have judged where the mouth ends, `--past
  MM` counts the copper within MM of each end pad (on the pad's layers, joined to it) as part of the pad and gives
  the narrowest place beyond it.
  For copper on several layers (High current, *Several conductors*), `--cut X1 Y1 X2 Y2` gives the net's copper on
  every layer along that straight line: each piece, its length along the line, where it lies, and the current it
  carries by its own width; then all layers added. Draw the line across the current: a piece's length is its width
  only where the line crosses it at a right angle. Via lands on the line count as copper. Whether vias join the
  layers at both ends, and whether there are enough of them, `neck` does not judge.
- `coupled` sets each straight piece of one net's track against the pieces of the other net on the same layer
  that lie alongside it and lean less than 5 degrees from parallel to it (`--angle`). Along the stretch where they
  overlap it works out the gap between the track edges at every point, exactly: the distance from the middle of
  the one track to the middle of the other, less half of each width. Where several pieces lie alongside, the
  nearest counts. Side by side is the length where that gap is at most `--within` (1 mm unless you give another).
  Each side-by-side stretch is printed with the smallest and largest gap along it, so a pair that slowly draws
  apart shows as, for example, `0.50 to 1.00 mm`. `--gap X` adds the length at a gap of X, give or take `--tol`
  (0.02 mm unless you give another). Under "where it parts" it lists the stretches where the other net runs
  parallel but further away than `--within` (up to twice `--within`, or `--within` + 1 mm if that is more), and
  the stretches between two side-by-side ones where the pair comes apart, as where one leg jogs around something.
  A stretch is listed there only if, for some of its length, no track of the other net is within `--within` in
  any direction, so the short offset of the inner and outer track at a bend is not listed. Each net is measured
  along its own track, so the two nets' lengths can differ a little. An arc is taken as a chain of straight pieces
  0.1 mm long: on arcs of 2 mm radius or more this makes no difference, but on a tighter curve the pieces of the
  two tracks lean apart and the outer track's side-by-side length comes out short (about three quarters of it at
  0.5 mm radius).
  Then, where both nets change layer, "Layer changes of the pair": each via of the first net matched with the
  nearest via of the second, nearest pairs first. For each pair: the distance between the centres; both via lands
  and their mean; the layers each via joins (those on which a track of its net ends in it). On each layer both
  join, the direction each track leaves its via: from the end in the via, its first straight piece at least as long
  as the track is wide, even inside the land, so a short stub at the via is passed over. The pair's direction is
  halfway between the two tracks' directions, and the offset of the two via centres along it is given in mm and in
  mean via lands. Directions are in degrees from +x towards +y (y downward, as on the screen). Where the two tracks
  leave in opposite directions there is no direction halfway between them, and it says so. Where several tracks of
  one net leave a via on one layer, the one ending nearest the via's centre is taken, and it says so. Vias with no
  partner are listed; a part's pad where the pair changes layer is not.
- `pairing P1 P2 N1 N2` measures what the rule "Pair kept together" asks, for one run of a pair between two parts. `P1` and
  `P2` are the two end pads of one leg, `N1` and `N2` those of the other, at the same parts in the same order, for example
  `pairing J1.2 U3.10 J1.3 U3.11`. A run ends at a series part: measure each run by itself. `--field REF` leaves out the
  track inside the box around all pads of a ball-grid part. Each leg is followed the shortest way along its tracks and
  vias, as `path` does, and the gap to the other leg is taken every 0.01 mm: to its nearest track in any direction, less
  half of each width. The usual gap is the 0.06 mm wide class of gaps on one layer that holds the greatest length. Whether
  the legs are together is told from the gap on the same layer; how wide they part, from the gap in plan view to the other
  leg's nearest track on any layer. For each leg it prints the fan-out at each end (the track before the legs are first
  together) and every stretch apart between the fan-outs: its ends, its length, how much longer it is than the shortest
  track between those ends in steps of 45 degrees, the widest gap, the pads and vias of either leg that stand on it or
  within 0.3 mm of its ends, and how long the legs are together after it. Then the bumps that add length, each with the
  gap at its crest as a multiple of the usual gap. Last come the figures the rule's tests compare.
- `under` takes the copper of each track as KiCad draws it, the full width with round ends, and intersects it
  with the filled copper of the zones on each other copper layer, using KiCad's own polygon operations. Nothing is
  sampled. It prints the area of the track's copper that has fill of each net under it, and the area that has no
  fill under it, in mm2 and as a share of the track's area. These area lines count only zone fill.
  Then each place with no fill under the track. Here the clearance holes of the track's own vias and pads, and of
  its pair partner's (the same name ending in _P and _N, or + and -), count as plane copper, and it says so;
  `--own NET` adds another net's. For each place: where it starts and ends along the middle of the track, how far
  across the track's width it reaches at its widest, and over how much of its length it is bare across the whole
  width ("the whole width for X mm", or "nowhere the whole width"). The whole-width length is exact: copper of the
  plane anywhere across the width, however little, ends it. Places are given segment by segment, so a place under
  a bend is listed once for each segment it lies under. Each layer ends with how many places are bare across the
  whole width and the longest.
  Under each place, "there:" says what opens the plane: the hole of another net's via or pad (how far its copper is
  from the track, how wide the hole is round it, how far it reaches across the track, and the nearest pad of its
  net), a track of another net in the plane's layer, fill of another net, a split between fills of two nets, the
  plane's edge or an opening in its outline, a rule area, or nothing (the fill leaves it out by itself). An own hole
  that lies there is named "counted as plane copper". "so" sums it up: only own holes (a strip at their rim), one
  hole of another net alone, or several holes and nothing else. The gap round a hole is the zones' own clearance
  where they set one, or else the item's clearance, capped at what the fill as saved keeps. Where the fill as saved
  overlaps vias (it was not refilled after they were placed), it says so for the layer, and holes there are taken
  at the zones' clearance.
  Then each pad of the net that is on one copper layer: on each other layer, whether fill lies under all of it, or
  how much of it has none, where, and what opens the plane there.
  With `--ref NET` (for example `--ref GND`) only that net's fill counts as the plane, so a place under another
  net's fill is listed too; this is the form a gate asks for as `measure.py under NET --ref GND`. `--on LAYER`
  looks only at that layer. Bare patches less than 0.005 mm across, the rounding of curves, count in the area but
  are not listed.
- `parts` looks at the filled copper of zones on the other layers at the centre of each pad.
- `angles` reports zone outlines as they are drawn. The filled copper inside can differ where it keeps clear of
  other copper.
  "Turns between full segments" is the bend count the gates ask for. A full segment is at least as long as the
  track is wide. Between two full segments of one track on one layer, `angles` measures the turn across the short
  segments between them, and lists every turn of 89 degrees or more (90, give or take a degree). For each: where,
  the angle, the two full segments' lengths, the width, and whether it is taken up by a diagonal (leaving out short
  segments under 0.4 track widths, no joint turns by 89 degrees or more), by a curve (short segments none of whose
  joints turns by 44 degrees or more), or by a joint inside the copper of the track's own pad or via (and how deep);
  then how many are taken up by none of these. The short
  segments between are listed with their lengths in mm and in widths. Not measured across: a point where three or
  more segment ends meet, a change of layer, short segments at the end of a track.
- `joined` is KiCad's own connectivity. `drc` is KiCad's own rule check; on a board where much is unrouted its
  list of missing connections is cut short, so use `joined` for what is connected.
- A part can have several pads with one number, for example a tab and its leg, or the pieces of a thermal pad.
  `joined`, `path` and `neck` take each as a pad of its own and name it by where it is. Pads with one number all have
  to be joined.

## Also installed here

The maker of the layout worked in this same container, with the same programs:

- `python3` with KiCad's `pcbnew` module, for any measurement of your own:
  `import pcbnew; board = pcbnew.LoadBoard("project/BOARD.kicad_pcb")`.
- `kicad-cli` (`pcb drc`, `pcb export svg` and the rest), `rsvg-convert`, and Python's Pillow.
