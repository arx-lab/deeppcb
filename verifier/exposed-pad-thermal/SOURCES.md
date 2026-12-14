# exposed-pad-thermal: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (guides to the technique, for any package with an exposed pad):

1. Texas Instruments, "PowerPAD™ Thermally Enhanced Package", application report SLMA002H, revised July 2018. https://www.ti.com/lit/pdf/slma002
2. Texas Instruments, "AN-1520 A Guide to Board Layout for Best Thermal Resistance for Exposed Packages", application report SNVA183B, revised April 2013. https://www.ti.com/lit/pdf/snva183
3. Texas Instruments, "QFN and SON PCB Attachment", application report SLUA271C, revised December 2023. https://www.ti.com/lit/pdf/SLUA271

The datasheet of the chip on the task's board. No gate rests on it, and none of its numbers is a gate's number:

4. Texas Instruments, TPS7A91 datasheet SBVS282A (revised September 2026), section 7.1.4 "Power Dissipation", section 7.4 "Layout", and the DSK0010A "Example Board Layout", PDF page 35. https://www.ti.com/lit/ds/symlink/tps7a91.pdf

## Gates

### R1. Thermal vias in the land
- Source: [1], section 2.3 "Thermal Lands", page 4 (research rule R2)
- Quote: "Normally, the PCB thermal land has a number of thermal vias within it that provide a thermal path to internal copper planes (or to the opposite side of the PCB) that provide for more efficient heat removal."
- Source: [2], section 6 "PCB Design Recommendations", page 13
- Quote: "Use thermal vias connecting the DAP landing pattern on the top layer, inter GND, and bottom GND layer in both DAP landing pattern and ground plane."
- The spacing. Two general guides give one: [2], section 5.2 "Results and Discussion", page 13, and [3], section 3.4.1, page 7. The gate uses the wider, 1.2 mm, which asks for fewer vias.
- Quote: "The maximum number of vias is determined based on the pad size and 1.2 mm distance between vias."
- Quote: "For thermally challenging applications, TI recommends that the thermal vias be placed on a pitch of approximately 1,0 mm."
- That fewer vias than a full pattern still work is [1], section 2.4, page 8, which is why the gate takes the wider spacing and keeps the band:
- Quote: "Fewer vias may be used and still attain a reasonable thermal transfer into and through the PCB as shown in Figure 8 and Figure 9."
- v3 (2026-12-06): reworded. The v2 target was the count in the chip's own land pattern (four, from the TPS7A91 datasheet): a number a designer has only from that datasheet, so it is gone. The target is now the count that fits in the land at the rule-of-thumb spacing of the general guides, worked out from the footprint under This board. The condition "where This board says the part needs thermal vias" is gone too: a designer puts vias under any exposed pad that has a plane beneath it. The words about vias that were on the board before are removed: the starting board has none.

### R2. Vias reach the planes
- Source: [2], section 7 "Conclusion", page 14 (research rule R3)
- Quote: "The thermal vias should be used to connect the DAP landing pattern, internal ground plane, and bottom ground plane."
- v3 (2026-12-06): kept. The Fail sentence now names the three ways a layout can miss a plane (cut it, put other copper there, use a via that stops short), since the planes themselves are given and cannot fail as given.

### R3. Solid contact with the planes
- Source: [1], section 2.4 "Thermal Vias", page 10 (research rule R4)
- Quote: "Therefore it is recommended that all vias used under the package make internal connections to the planes using a continuous connection completely around the hole diameter."
- Quote: "Thermal relief construction for thermal vias is not recommended."
- v3 (2026-12-06): kept as it was. It is a comparison that the board alone decides.

### R4. Land joined to the copper on its own layer
- Source: [2], section 6 "PCB Design Recommendations", page 13 (research rule R6)
- Quote: "Connect the top GND pattern with the DAP landing pattern underneath the package."
- Source: [2], section 7 "Conclusion", page 14
- Quote: "It is critical to have a large ground plane on the top and bottom layers and connection to the DAP landing pattern for thermal dissipation."
- v3 (2026-12-06): reworded, and it takes in the v2 placement gate P1 ("a way to the copper on the package's side"), which asked the same thing of the parts' positions and rested on the same sentence. Both v2 gates failed only "when another arrangement was open" or "when there was an opening": on an empty board one always is. The gate now fails on what the reviewed board shows: the land is an island on its own layer.

### R5. Copper around the package
- Source: [2], section 6 "PCB Design Recommendations", page 13 (research rule R5)
- Quote: "Generate as large a GND plane as allowable on the top and bottom layers, especially right near the package."
- Source: [2], section 5.2 "Results and Discussion", page 10
- Quote: "Since the board area in the vicinity of the package will see the most heat, it is imperative to design boards with good thermal conductivity near the assembled package."
- Also in: [4], section 7.4.1.1 (board layout), page 25, the chip's own datasheet, as a second voice. "Larger ground planes improve the thermal performance of the device"
- v3 (2026-12-06): reworded. v2 failed "an open area where copper would fit and none is drawn", which on an empty board is always arguable. The guides say "as large as allowable" and give no area, so the yardstick is the published layout's own figure: the copper of the land's net joined to the land and its vias, on the two outer layers together, inside a window four times the package's side. The two faces are added because the published layout has its three test points on the back and a layout may as well keep them on the front; the sum treats both alike.

## Notes

- Count, drill and pitch. The pitch and the drill are starting points that depend on the package, the die and the board maker, so they are reported and not graded.
  - Source: [3], section 3.4.1 "Thermal Pad Via Design", page 7 (research rules R8 and R9)
  - Quote: "Per standard PCB manufacturing capabilities, 0,3 mm diameter drill holes are recommended as a starting point, but a smaller via offers less risk of solder volume loss."
  - Source: [1], section 2.4 "Thermal Vias", pages 8 and 9 (research rule R10)
  - Quote: "For a small die, having from five to nine vias should prove adequate for most applications."
  - Quote: "a via drill diameter of 0.33 mm (13 mils) or smaller works well when 1 ounce copper is plated at the surface of the board and simultaneously plating the barrel of the via."
  - Source: [2], section 6 "PCB Design Recommendations", page 13
  - Quote: "Use 0.33 mm diameter of vias if possible, especially for packages with small exposed pad"
  - The chip's own figure, which a review may mention: [4], section 7.1.4, page 23, and the DSK0010A land pattern, which draws four vias of 0.2 mm in the 2.0 × 1.2 mm land.
  - Quote: "This pad area must contain an array of plated vias that conduct heat to additional copper planes for increased heat dissipation."
  - Quote: "Vias are optional depending on application, refer to device data sheet. If some or all are implemented, recommended via locations are shown."
- Where the vias stand. v2 gate R6, a note since v3 (see below).
  - Source: [2], section 6 "PCB Design Recommendations" and Figure 13, page 13 (research rule R7)
  - Quote: "Make the thermal vias near the periphery of the exposed DAP if the maximum number of vias is not applicable."
- Copper by face. The two measurements that R5 adds; no source gives an area.
- Via through the land's solder. [3] discusses solder loss into open vias; it is a matter for assembly, which the verifier does not grade.

## Dropped in v3, and why

- v2 P1, "A way to the copper on the package's side". Folded into R4. It was the placement side of the same sentence of AN-1520, and its test needed "another arrangement was open". R4 now decides from the copper whether the land has a way out, and R5 measures how much copper the placement left.
- v2 R6, "Vias spread over the land". A note now. Its one source speaks of large exposed pads that cannot hold the full pattern ("generally valid for other packages with large exposed pads", [2] page 13), and asks for the periphery, which the v2 gate did not test. On a land of 2.0 × 1.2 mm no place is far from an edge. It is not a rule a designer carries untold.
- The count of the chip's land pattern in v2 R1 (four vias, TPS7A91 datasheet). A datasheet number; reported in the count note only.
- Research rules R1, R11 and R12 (solderable copper under the pad, the land's size, 0.2 mm from the land to the lead pads): properties of the footprint, which the task gives.
- The TPS7A91's own ground arrangement ([4], section 7.4.1.1: the noise-reduction capacitor and the lower feedback resistor returned to the thermal pad apart from power ground): an instruction for this chip only.
