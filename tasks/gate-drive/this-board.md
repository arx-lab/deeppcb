The board carries the half bridge of a solar charge controller's step-down converter. U1 (Texas Instruments LM5107, SOIC-8) is the gate driver. Q1 is the high-side MOSFET and Q2 the low-side MOSFET (both IPA045N10N3G, TO-220 lying flat, through-hole). The bridge stands between `/DCDC_HV+`, which comes from the solar input terminal J1, and `GND`. The inductor that the switch node feeds, the battery side and the source of `+12V` are not on this board.

The board has 20 parts. J1 is the anchor: it is placed and locked, on the front. The other 19 are placed by the layout. All twelve nets of the circuit are in scope. Three pads have no net: J1 pad 2, and U1 pins 2 and 3 (the driver's inputs HI and LI). The 6.5 mm tab holes of Q1 and Q2 are not plated and have no net.

- Driver U1: pin 1 VDD on `+12V`, pin 4 VSS on `GND`, pin 5 LO, pin 6 HS, pin 7 HO, pin 8 HB.
- MOSFETs Q1 and Q2: pad 1 gate, pad 2 drain, pad 3 source. The three leads stand in two rows 2.54 mm apart: pads 1 and 3 in one row, pad 2 in the other. The pads are 1.905 × 2.0 mm with 1.1 mm holes. Q1 pad 2 is on `/DCDC_HV+`, Q1 pad 3 and Q2 pad 2 are on the switch node `/DC/DC/SW_NODE`, and Q2 pad 3 is on `GND`.
- High-side gate loop. Outgoing leg: U1 pin 7 (HO) on `/DC/DC/HS_DRV` to R1 pad 2, and R1 pad 1 on `Net-(D14-Pad2)` to Q1 pad 1. R1 (3.3 Ω) is the series gate resistor. D14 (SS14FL) is the turn-off diode beside it: pad 1 on `/DC/DC/HS_DRV`, pad 2 on `Net-(D14-Pad2)`. Return leg: Q1 pad 3 to U1 pin 6 (HS). The return net is `/DC/DC/SW_NODE`.
- Low-side gate loop. Outgoing leg: U1 pin 5 (LO) on `/DC/DC/LS_DRV` to R2 pad 2, and R2 pad 1 on `Net-(D15-Pad2)` to Q2 pad 1. R2 (3.3 Ω) is the series gate resistor. D15 (SS14FL) is the turn-off diode: pad 1 on `/DC/DC/LS_DRV`, pad 2 on `Net-(D15-Pad2)`. Return leg: Q2 pad 3 to U1 pin 4 (VSS). The return net is `GND`.
- Bootstrap loop: U1 pin 8 (HB) to R5 pad 1, R5 pad 2 to C10 pad 1, and C10 pad 2 to U1 pin 6 (HS). C10 (100 nF, 0603) is the bootstrap capacitor and R5 (3.3 Ω) the part in series with it. D16 (1N4148) is the external bootstrap diode. Its cathode, pad 1, is on `Net-(D16-Pad1)` with U1 pin 8 and R5 pad 1. Its anode, pad 2, reaches `+12V` through R3 (3.3 Ω).
- Driver supply bypass: C12 (2.2 µF, 0603), pad 1 on `+12V` for U1 pin 1, pad 2 on `GND` for U1 pin 4.
- Capacitors across the bridge rails, each with pad 1 on `/DCDC_HV+` and pad 2 on `GND`: the ceramic capacitors C3 (1 µF, 0805) and C4 (100 nF, 0805), and the bulk capacitors C1 and C2 (390 µF, radial, 18 mm). The high-side drain is Q1 pad 2 and the low-side source is Q2 pad 3.
- Snubber across the low-side switch: C6 (2.2 nF) from the switch node to `Net-(C6-Pad2)`, then R4 and R12 (4.7 Ω each, side by side) to `GND`.
- The switch node has five pads: Q1 pad 3, Q2 pad 2, U1 pin 6, C10 pad 2 and C6 pad 1. It has no branch to a load on this board.

Planes on the starting board. The copper layers are named Top, GND, 3V3 and Bottom. The board outline runs from x = 99.9 to 200.1 and from y = 39.9 to 140.1 (y grows downward, as in KiCad). Each plane has the shape it had on the published board, so it has no copper where a pour of another net lay. J1 is at (126.25, 132.00). The published layout puts the bridge, the driver and their small parts about 45 mm from it, within x 102 to 144 and y 74 to 92, and the bulk capacitors between, at (117, 96) and (115, 111).

- Layer GND: a `GND` zone. Right of x = 141 the fill reaches the upper edge of the board. Left of x = 141 the fill begins at y = 68.5 as far as x = 123.5, then at the straight line from (123.5, 68.5) to (135, 81), then at y = 81: at smaller y there is no fill. There is also no fill in the block from x = 129 to 140 and y = 92.5 to 114.5. A slot 0.5 mm wide (at x = 142 to 142.5 and at y = 92.5 to 93) separates the tongue of fill at x 129 to 142, y 81 to 92.5 from the fill to its right. The two sides join where y is greater than 114.5.
- Layer Bottom: a `GND` zone. Right of x = 140 the fill reaches the upper edge of the board. Left of x = 130 the fill begins at y = 65 as far as x = 116, at y = 67.8 as far as x = 122.6, and then at the straight line from (122.6, 68) to (130, 76.3): at smaller y there is no fill. The strip from x = 130 to 140 has no fill down to y = 114. Around J1 there is no fill in an irregular area within x 125.8 to 142.8 and y 116.8 to 134.8, and none at x 142.8 to 147.8, y 129.2 to 134.8. J1 pad 2 stands in that area; J1 pad 1 has fill around it.
- Layer 3V3: a `+3V3` zone, right of x = 138 where y is less than 69 and right of x = 150 where y is greater. It lies under none of the places named above. A small rule area at x 155.1 to 156.4, y 79.3 to 80.6 keeps zone fills out; tracks, vias and pads are allowed in it.
- Top has no zone. The zones are set to join pads solidly, without thermal spokes.

The board file has no stackup table: it gives four copper layers and a board thickness of 1.6 mm, and no copper or dielectric thickness. The fabrication note of the published board gives 70 µm copper on Top and Bottom and 35 µm on the two inner layers. No gate of this skill needs more from the stackup.

Figure from the footprint (kind 2).

- R2: on Q1 and on Q2 the centres of the gate pad and the source pad are 5.08 mm apart. The target is 5.08 mm for both gate loops.

Figures from the published layout (kind 4). Each gap is between the facing edges of the two pads' copper.

- P1: U1 pin 7 is 10.30 mm from Q1 pad 1, and U1 pin 5 is 10.07 mm from Q2 pad 1. The figure is the larger, 10.30 mm, and it holds for each of the two gaps.
- P2: the supply connection is U1 pin 8 to R5 pad 1 plus R5 pad 2 to C10 pad 1, the return connection is C10 pad 2 to U1 pin 6, and the diode's gap is D16 pad 1 to the nearer of U1 pin 8 and R5 pad 1. In the published layout they are 2.99 mm (1.39 + 1.60), 0.88 mm and 0.80 mm.
- P4: C3 is the bridge bypass capacitor there. Its pad 1 is 2.52 mm from Q1 pad 2 and its pad 2 is 7.95 mm from Q2 pad 3. The figure is the sum, 10.47 mm. (For C4 the sum is 14.31 mm.)
- P5 (footprint): the body of Q1 and of Q2, pads and courtyard, is 10.59 mm wide and 23.76 mm long. The figure is the width, 10.59 mm: the gap between the two bodies is less than that.
- For the note on the switch-node pads: in the published layout the two bodies overlap, with the lead rows facing each other and interleaved, and Q1 pad 3 is 3.18 mm from Q2 pad 2.
- R1, high-side loop: 4.17 mm from U1 pin 7 to R1 pad 2, 10.91 mm from R1 pad 1 to Q1 pad 1, and 14.33 mm from Q1 pad 3 to U1 pin 6 (a track). The figure is the sum, 29.41 mm.
- R1, low-side loop: 4.72 mm from U1 pin 5 to R2 pad 2, 8.72 mm from R2 pad 1 to Q2 pad 1, and 22.00 mm from Q2 pad 3 to U1 pin 4 (17.08 mm by the shortest passage through the plane on layer GND to a via, then 4.92 mm of track). The figure is the sum, 35.44 mm.
- R5: the return connection is C10 pad 2 to U1 pin 6; in the published layout it is routed 2.36 mm, pad centre to pad centre.

High current, for the general gate. Use 70 µm copper for Top and Bottom and 35 µm for the layers GND and 3V3 (the fabrication note above). The schematic's top sheet rates the solar input "MPPT: 60V 10A" and the battery side "Battery: 12V/24V 20A". The inductor current is therefore up to 20 A, and it flows through Q1 for part of each cycle and through Q2 for the rest. These stretches are on the path:

- `/DCDC_HV+` from J1 pad 1 to Q1 pad 2: 10 A;
- the switch node between Q1 pad 3 and Q2 pad 2: 20 A. The inductor is not on this board, so the path is judged no further;
- Q2 pad 3 into the `GND` copper: 20 A. The battery's return is not on this board, so the gate judges the copper where it leaves the pad, all layers added.

Not on the path: the branches from the rails to C3, C4, C1 and C2 (they carry ripple, and the schematic states no ripple current), the snubber, the two gate loops, the bootstrap loop, the driver's supply and U1's ground pin. The pads of Q1 and Q2 are the footprint's; the gate judges copper from where it leaves a pad.

Rule check, for the general gate DRC. On this board three errors are not counted when they are between Q1 and Q2: `courtyards_overlap` of Q1 and Q2, and `pth_inside_courtyard` where a lead hole of one of the two lies inside the courtyard of the other. The product places the two MOSFETs with their lead rows interleaved, closer than their courtyards allow, so that they share one heatsink; the courtyards are drawn for a part that stands alone. Every other error counts as the gate says, also a courtyard error between Q1 or Q2 and any other part.

NA: none of this skill's gates is NA on this board. The driver's inputs have no net here, so nothing is asked of them.
