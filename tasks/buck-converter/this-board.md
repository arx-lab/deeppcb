The board carries one buck converter. U16 (Texas Instruments TPS54560BDDA) is a 5 A step-down regulator with its high-side switch inside and an external catch diode. It makes `+5V` from `VDC`. The schematic names 24 V as the input, and its note on the enable divider also reckons with 12 V. The source of `VDC` and the loads of `+5V` are not on this board.

The board has 18 parts. U16 is the anchor: it is placed and locked, on the front. The other 17 are placed by the layout. All ten nets of the converter are in scope, and every pad has a net.

- Input capacitors: C126 and C127 (10 µF, 0805), pad 2 on `VDC`, pad 1 on `GND`. The one whose pad 2 is nearer U16 pin 2 (VIN) is the bypass capacitor.
- Catch diode: D1 (B560C, SMC package). Cathode pad 1 is on the switch node, anode pad 2 on `GND`. The anode is the hot loop's return pad. The hot loop has three legs: bypass pad 2 to U16 pin 2, bypass pad 1 to D1 pad 2, and D1 pad 1 to U16 pin 8 (SW).
- Switch node: net `Net-(D1-K)`, with U16 pin 8, D1 pad 1, L1 pad 1 and C2 pad 1.
- Inductor: L1 (7.2 µH). Pad 1 is the switch-side pad, pad 2 the output pad on `+5V`.
- Output bank: C4, C5, C7 (10 µF ceramic, 0805, positive pad 2) and C125 (100 µF electrolytic, the bank's bulk capacitor, positive pad 1).
- Divider: R50 (53.6 kΩ, pad 1 on `+5V`, pad 2 on the feedback node) and R51 (10 kΩ, pad 1 on the feedback node, pad 2 on `GND`). The feedback node is `Net-(U16-FB)`, at U16 pin 5 (FB). The sense trace is the `+5V` copper that runs to R50 pad 1.
- Bootstrap capacitor: C2 (100 nF), pad 1 on the switch node, pad 2 on U16 pin 1 (BOOT).
- Compensation at U16 pin 6 (COMP): C9 (47 pF) to `GND`, and R52 (16.9 kΩ) in series with C8 (4.7 nF) to `GND`. Timing resistor: R49 (243 kΩ) from U16 pin 4 (RT/CLK) to `GND`.
- Enable divider: R3 (10 kΩ) from `VDC` to U16 pin 3 (EN), R4 from pin 3 to `GND`.
- U16 pin 7 and its exposed pad 9 are `GND`. The footprint has six vias built into the exposed pad.

Planes on the starting board: `GND` on F.Cu, In1.Cu and B.Cu, and `+3.3V` on In2.Cu, one zone on each layer. Each plane has the shape it had on the published board, so it has no copper where a pour of another net lay. The board runs from x = 66.6 to 215.6 and from y = 50.0 to 145.0. U16 is at (107.56, 133.13), and the published layout puts the other parts within x 95.0 to 115.7 and y 113.3 to 138.6. In1.Cu, In2.Cu and B.Cu are filled everywhere within 20 mm of that area; over the whole board `GND` covers 99 % of In1.Cu and 96 % of B.Cu. F.Cu `GND` covers 92 % of the board. Within 20 mm of that area its gaps all lie left of x = 95.2; the nearest is at x 83.1 to 95.2, y 118.2 to 124.2. Three small areas keep fill out, far from U16: on B.Cu and In2.Cu at x 115.4 to 119.5, y 63.1 to 72.5, and on B.Cu at x 173.7 to 175.9, y 116.1 to 117.1. The layer under the parts is therefore `GND` on In1.Cu. The board file's stackup gives four copper layers of 35 µm each, separated by three FR4 layers of 0.48 mm (εr 4.5). No gate of this skill needs more from the stackup.

Figures from the published layout (kind 4). Each gap is between the facing edges of the two pads' copper.

- P1: C126 is the bypass capacitor there. Its pad 2 is 4.72 mm from U16 pin 2, and its pad 1 is 6.48 mm from D1 pad 2. The figure is the sum, 11.21 mm.
- P2: D1 pad 1 is 3.89 mm from U16 pin 8. The figure is 3.89 mm.
- P3: L1 pad 1 is 11.37 mm from U16 pin 8. The figure is 11.37 mm.
- P4: the positive pads of the bank are 0.88 mm (C7), 3.10 mm (C4), 5.19 mm (C125) and 5.34 mm (C5) from L1 pad 2. The figure is the largest, 5.34 mm. It holds as P4 says: for each capacitor of the bank against L1 pad 2, or against the positive pad of a ceramic capacitor of the bank that passes.
- P5: the routed length from U16 pin 5 to R51 pad 1 is 2.39 mm and to R50 pad 2 is 4.56 mm, the second through R51 pad 1. The figure is the longer, 4.56 mm.
- R3: the switch node has 62.1 mm² of copper, all layers added: 59.4 mm² on F.Cu (a fill that joins U16 pin 8, D1 pad 1 and L1 pad 1, and the four pads, which are 18.9 mm² of it), 1.6 mm² on B.Cu and 0.6 mm² on each inner layer (the bootstrap connection and its two vias). The figure is 62.1 mm².
- R5: the smallest gap on one layer between the sense trace or the feedback node and switch-node copper is 2.16 mm (on B.Cu, between the sense trace and a via of the bootstrap connection). On F.Cu the smallest is 3.11 mm, between U16 pin 5 and the switch-node fill. The figure is 2.16 mm. It is a minimum: a smaller gap is beyond it.
- R5, body outlines: on the fabrication layer L1's body is 7.1 × 6.7 mm and D1's is 7.2 × 6.3 mm, each centred on its part.
- For the note on the hot loop: the loop of the published layout encloses 64 mm², through the pad centres of U16 pin 2, C126, D1 and U16 pin 8.

High current, for the general gate. The copper is 35 µm on every layer. U16 is a 5 A regulator, so the inductor carries up to 5 A. The switch inside U16 carries that current for part of each cycle and D1 for the rest. The effective currents are 3.2 A in the switch at 12 V input (5 A × √(5/12)) and 4.5 A in the diode at 24 V input (5 A × √(19/24)). These stretches are on the path:

- from the bypass capacitor's pad 2 to U16 pin 2: 3.2 A;
- switch-node copper that only the current of U16 pin 8 passes: 3.2 A;
- switch-node copper that only the current of D1 pad 1 passes: 4.5 A;
- switch-node copper that both pass on the way to L1 pad 1: 5 A. Where one fill joins the three pads, the neck between pin 8 and the next pad carries 3.2 A, and the neck that leads into L1 pad 1 carries 5 A;
- from L1 pad 2 to the positive pad of the output bank that is nearest along the copper: 5 A. The load is not on this board, so the path is judged no further;
- D1 pad 2 into the ground copper: 4.5 A.

Not on the path: the ground pads of the input and output capacitors (they carry ripple, not the load current), the branches from the output copper to the other capacitors of the bank, the sense trace, the bootstrap connection, the divider, the compensation, timing and enable parts, and U16's own ground pins. U16's pins are pads 0.60 mm wide; the gate judges copper from where it leaves a pad.

NA: none of this skill's gates is NA on this board. The schematic has no feed-forward capacitor, no soft-start capacitor and no separate analog ground.
