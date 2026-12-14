# Exposed-pad thermal layout: placement and routing criteria

Some ICs shed their heat through an exposed metal pad on their underside. The heat leaves through the pad's land on the board, down the plated walls of the vias in that land, and out into the copper planes. Every gap on that way leaves the IC hotter: a land with no via under it, a via that meets its plane only through thin spokes, a land cut off from the copper around it.

The schematic and the footprints are fixed. Judge placement and routing only: the size of the land and its solder mask belong to the footprint and are not graded. A gate applies only to what the board has: skip the part of a gate that names something this board lacks (for example a plane on an inner layer), and never fail the layout for a missing part.

## How to grade

- Every item under Placement and Routing is a gate. The layout passes only if every gate passes.
- `general-preferences.md` applies: what is judged, how to measure, the three kinds of number and their band, and NA. Figures marked "This board" are under This board.
- "The land" is the footprint's pad for the package's exposed pad. This board names it, its net and its size.
- "A thermal via" is a plated hole on the land's net whose centre lies inside the outline of the land's copper: a via of the board, or a plated hole of the footprint itself. A via beside the package is not one, whatever its net.
- "The planes" are the copper layers, other than the package's own, that carry copper of the land's net under the package. This board names them.
- "Joined" means one piece of copper: filled copper, tracks and pads of the same net that touch.
- "The window" is a square centred on the land's centre, with its sides along the board's axes. This board gives its side.

## Placement

There is no placement gate of its own. Where the parts stand decides whether copper can leave the land on the package's layer, and how much copper is left around the package. R4 and R5 judge that result.

## Routing

- **R1. Thermal vias in the land.** Where a plane of the land's net lies on another layer, the land holds thermal vias: as many as fit at 1.2 mm between centres, the wider of the spacings that general guidance gives (a rule of thumb; This board works the number out for its land). Fail: fewer thermal vias than that number.
- **R2. Vias reach the planes.** Every thermal via is joined to copper of the land's net on every plane This board names: the inner planes and the opposite face. Fail: a named plane that a thermal via passes without touching copper of its net there, because the layout cut the plane, put other copper in its place, or used a via that does not reach that layer.
- **R3. Solid contact with the planes.** Where a thermal via passes through a plane, the plane's copper meets the via all the way round. Fail: a thermal via joined to a plane only through the spokes of a thermal relief, or with a gap in the copper around part of it.
- **R4. Land joined to the copper on its own layer.** On the package's layer the land is joined to copper of its net that lies outside the package's outline: through an end of the package that has no pins, or through a pin of the same net. This board names these openings. Fail: on its own layer the land is an island, and reaches the rest of its net only through its vias or not at all.
- **R5. Copper around the package.** The copper of the land's net is kept large near the package, on both faces of the board. Inside the window, take the area of that net's copper joined to the land on the package's layer, and the area joined to the thermal vias on the opposite face, and add the two. The yardstick is the published layout's own sum (This board). Fail: a sum smaller than that figure by more than a quarter.

## Notes (reported, not graded)

- **Count, drill and pitch.** Give the number of thermal vias, their drill and their pitch centre to centre, and count the vias of the same net that stand around the package separately. The guides' other numbers, for comparison: a pitch of about 1.0 mm for thermally demanding designs, a drill of 0.3 mm as a starting point (0.33 mm or smaller in the other two guides), five to nine vias under a small die. A number from the part's own datasheet may be mentioned here; it changes no result.
- **Where the vias stand.** Say how the thermal vias are spread over the land: over its whole length, or all in one end or one corner. One guide puts them toward the land's edges when the land cannot hold a full pattern.
- **Copper by face.** Give the two areas of R5 separately, and say what bounds the copper on each face.
- **Via through the land's solder.** Say whether the thermal vias are open in the land (not tented): solder can run down an open via. This is a matter for assembly and does not change the result.
