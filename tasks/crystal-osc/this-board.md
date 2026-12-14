The circuit is the 24 MHz crystal oscillator of a four-port USB 3.0 hub chip. The board is a six-layer board, 276 × 94 mm, from the MNT Reform 2 motherboard.

The parts:

- U15 is the hub chip (Texas Instruments TUSB8041, 64-pin QFN, 9 × 9 mm). It is the anchor, on the front at (85.75, 110.00). Pin 62 is the crystal input XI, at (90.19, 107.25). Pin 61 is the crystal output XO, at (90.19, 107.75). Both are on the east edge of U15. U15's ground is its exposed pad 65 under the chip, which has 25 thermal vias through all six layers. No other pin of U15 has a net on this board.
- Y1 is the 24 MHz crystal, in a 3.2 × 2.5 mm package with four pads. Pad 3 is on XI and pad 1 is on XO: the two signal pads are diagonal. Pads 2 and 4 are on `GND`.
- C10 (18 pF, 0603) is the load capacitor on XI: pad 1 on XI, pad 2 on `GND`.
- C8 (18 pF, 0603) is the load capacitor on XO: pad 1 on XO, pad 2 on `GND`.
- R61 (1 MΩ, 0603) is the feedback resistor across the crystal: pad 2 on XI, pad 1 on XO.

The nets in scope are `Net-(U15-XI)` (U15.62, Y1.3, C10.1, R61.2), `Net-(U15-XO)` (U15.61, Y1.1, C8.1, R61.1) and `GND`. The oscillator pins are U15.62 and U15.61. The same side as the IC is the front.

Planes and stackup:

- The starting board has six `GND` zones, one on each copper layer, each over the whole board. From front to back the layers are F.Cu, GND.Cu, Signal.Cu, Power.Cu, GND2.Cu and B.Cu. Each zone has the shape its copper had on the published board: where the pour of another net stood, the zone has an opening.
- GND.Cu, Signal.Cu and GND2.Cu have no opening anywhere on the board. B.Cu has one, about 200 mm from U15. F.Cu has nine and Power.Cu five. The nearest to U15 is on both of these layers: 3.9 × 3.9 mm, at x 109.10 to 113.00, y 109.80 to 113.70, which is 18.6 mm east of the oscillator pins' pads. The next is at x 121.8 to 125.7, y 110.3 to 114.3. The others are more than 130 mm away.
- Within 18 mm of the oscillator pins no zone has an opening. Where the published layout has the crystal, the capacitors, the resistor and their tracks and vias (x 90 to 104, y 103 to 113), every one of the six layers has `GND` in its zone.
- The five layers under the front are the ground plane of R2. Their fill is whole on the starting board but for the openings above. GND.Cu is the layer next under the front. A through via anywhere on the board reaches ground fill on GND.Cu, Signal.Cu and GND2.Cu.
- On F.Cu the zone has fill only inside U15's ring of pads, around the exposed pad. KiCad removes fill that no pad, track or via of `GND` touches, so the front has no ground fill elsewhere until ground copper of the layout touches it. Front ground fill around the oscillator is joined to the ground plane only by the vias the layout adds. It is not part of the ground plane of R2.
- Each zone connects to pads through thermal reliefs (0.4 mm spokes, 0.3 mm gap) and keeps 0.3 mm clear of other copper.
- The stackup in the board file is KiCad's fill-in, not the real board: every dielectric is 0.274 mm of FR4 with a constant of 4.5, and all six copper layers are 35 µm. It gives the order of the layers and nothing else that can be relied on. No gate here uses a dielectric thickness or constant.

Figures from the published layout, measured on `answer-key/`:

- P3: 1.93 mm (kind 3); a branch passes up to 2.90 mm. The capacitor branch is 1.93 mm from Y1.3 to C10.1 and 1.86 mm from Y1.1 to C8.1 (`measure.py path`, pad centre to pad centre along the track). P3 uses the longer, 1.93 mm.
- R2: 1.61 mm (kind 3); a length passes up to 2.42 mm. One via at (101.05, 108.00) joins the front ground copper at the two load capacitors to the ground plane. The shortest copper to the centre of that via is 1.61 mm from the centre of C8.2 and 1.59 mm from the centre of C10.2, through the front ground fill and the pads' thermal spokes (shortest passage through the filled copper, worked out on a 0.02 mm grid). R2 uses the longer, 1.61 mm.

High current: no path on this board carries high current. The High current gate is NA.

No gate of the task's own criteria is NA on this board.
