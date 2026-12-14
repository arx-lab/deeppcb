The board carries the FPGA U30 (Lattice iCE40HX8K in a 121-ball BGA, 9 × 9 mm, ball pitch 0.8 mm, ball pads 0.35 mm across) with the 16 capacitors and 2 resistors that decouple its supplies. U30 is the anchor: it is on the front (F.Cu) at (83.70, 95.50) and locked. Only its 25 supply and ground balls have nets. The other 96 balls have no net.

The local capacitors are the 100 nF ones (0402). The bulk capacitors are the 4.7 µF ones (0603). Every capacitor has its supply on pad 1 and its return on pad 2.

| Rail | Supply balls | Local capacitors | Bulk capacitor | Return |
|---|---|---|---|---|
| `+1V2` (core) | D4, D8, H4, H8 | C18, C24, C25, C77 | C14 | `GND` |
| `+3V3` (I/O banks 0 to 2, VPP_2V5, VCC_SPI) | D6, F8, H6, C10, L11 | C20, C21, C23, C81 | C19 | `GND` |
| `/IO_Banks/VIO_AUX` (I/O bank 3) | E4 and G4, one group | C33 | C92 | `GND` |
| `/VCCPLL0` | J6 | C78 | C76 | `/GNDPLL0`, ball L6 |
| `/VCCPLL1` | C6 | C79 | C80 | `/GNDPLL1`, ball C5 |

The ground balls are E5, E6, E7, F5, F6, F7, G5, G6, G7 and H5, in the middle of the ball field. The schematic draws one row of capacitors for each rail and does not assign them to single balls. `+3V3` has five balls and four local capacitors.

R31 and R32 (100 Ω each) feed the two PLL supplies from `+1V2`: pad 2 of each is on `+1V2`, R31 pad 1 is on `/VCCPLL0` and R32 pad 1 on `/VCCPLL1`. The PLL returns `/GNDPLL0` and `/GNDPLL1` are nets of their own. The schematic does not join them to `GND`; each has only its ball and the return pads of its two capacitors.

The nets in scope are `+1V2`, `+3V3`, `/IO_Banks/VIO_AUX`, `/VCCPLL0`, `/VCCPLL1`, `/GNDPLL0`, `/GNDPLL1` and `GND`.

**Planes and layers.** The board is 80 × 49 mm with four copper layers: F.Cu, In1.Cu, In2.Cu, B.Cu. The starting board has two planes. Each is one zone in one piece and has the shape it had on the published board:

- `GND` on In1.Cu. It covers the board except two places at the board's edge: one at the left edge (x 50.00 to 56.95, y 90.5 to 100.5) and one at the lower edge (x 71.65 to 77.65, y 118.15 to 120.00).
- `+3V3` on In2.Cu. It covers the board except the four corners (9 × 9 mm each) and one place at the left edge (x 50.00 to 56.90, y 90.5 to 100.5).

Neither plane is missing anywhere under or around the BGA. The nearest of these places is 18.2 mm from the BGA's body and more than 15 mm from the nearest pad, track or via of the published layout, which lies within x 76.50 to 93.50, y 84.90 to 102.55. Inside that box and for 10 mm around it both planes are whole on the starting board. A `GND` via placed there reaches the `GND` plane on In1.Cu, and a `+3V3` via reaches the `+3V3` plane on In2.Cu. In the published layout all 10 `GND` vias and all 5 `+3V3` vias do.

`+1V2`, `/IO_Banks/VIO_AUX` and the four PLL nets have no plane and no copper on the starting board. A via of one of these nets reaches no plane: the layout brings these nets by track or by a pour of its own. The published layout has a `+1V2` pour of its own on In2.Cu under the BGA (x 78.35 to 85.30, y 93.90 to 99.20) and tracks of `+1V2` and `/IO_Banks/VIO_AUX` on In2.Cu. None of these is on the starting board: the `+3V3` plane is whole where they lie. F.Cu and B.Cu have no zone.

**Stackup.** The board file lists 35 µm copper on all four layers and three FR4 dielectrics of 0.48 mm each with a dielectric constant of 4.5. These are KiCad's fill-in values for a 1.6 mm board, not figures of the real board, so no gate uses a thickness or a dielectric constant from the file. The layer order is a fact of the file: the ground plane In1.Cu is the layer next to the BGA's side, and the `+3V3` plane In2.Cu is the layer next to the back.

**Rules in the board file.** The smallest track is 0.15 mm, the smallest via has a 0.40 mm land and a 0.20 mm hole, the clearance is 0.15 mm (0.1499 mm in the file) and the hole clearance 0.25 mm. There is one net class, Default. The centre of the gap between four ball pads is 0.566 mm from each of the four ball centres.

**Figures the gates use.** P1's is from the footprint. R2's and R3's are the published layout's own figures, measured on the answer key with pcbnew. General guidance gives no number for them: it says only close and short.

- P1: the ball pitch is 0.80 mm (kind 1, the footprint), so two pitches are 1.60 mm. In the published layout the gap in plan view between the supply pad of a local capacitor and the ball it stands at is 0.00 to 0.67 mm; the largest is C77 pad 1 to ball D8. It is measured between the exact copper shapes. `measure.py distance C77.1 U30.D8` measures between boxes around the pads and gives 0.64 mm for the same gap.
- R2: 1.51 mm (kind 3); a track to a via passes up to 2.27 mm. A track straight to a ball: 4.01 mm (1.51 + 2.50), band to 5.01 mm. In the published layout the longest track that runs from a pad of a local capacitor straight to a via is 1.51 mm, from C20 pad 2 to the `GND` via at (87.80, 100.17), measured from pad centre to via centre along the track. The others are 0.62 to 1.48 mm.
- R3: 2.50 mm. In the published layout 22 of the 25 balls reach a via after 0.57 mm, the diagonal to the gap beside the ball. L11 takes 0.71 mm and L6 1.60 mm. G4, the longest at 2.50 mm, has no via of its own and reaches the via of E4 at (84.10, 93.50) through E4's pad. It is measured from ball centre to via centre along the F.Cu track.

`measure.py path REF.PAD REF.PAD` prints the route between two pads with every corner and via, by layer. The lengths of R2 and R3 are the parts of such a route between the pad and the first via, or the whole route to the ball where a capacitor pad reaches its ball with no via on the way.

**R4.** The ground plane's layer is In1.Cu. The outline of the BGA is its 9 × 9 mm body: x 79.20 to 88.20, y 91.00 to 100.00. The plane of the starting board has no edge and no opening inside that outline.

**High current.** No path on this board carries high current. The regulators that make the rails are not on the board, and no part on it (no regulator, fuse or connector) gives a current rating. The High current gate is NA.

**NA.** No gate of the task's own criteria is NA on this board. Every rail has a bulk capacitor, so P3 applies to all five rails.
