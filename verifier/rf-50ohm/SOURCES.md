# rf-50ohm: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

General sources (layout guides and application notes about the technique):

1. Infineon (Cypress), "AN91445 Antenna Design and RF Layout Guidelines", Document No. 001-91445 Rev. *H. https://www.infineon.com/dgdl/Infineon-AN91445_Antenna_Design_and_RF_Layout_Guidelines-ApplicationNotes-v09_00-EN.pdf?fileId=8ac78c8c7cdc391c017d073e054f6227
2. STMicroelectronics, "How to optimize the RF board layout for STM32WL3x MCUs", application note AN5923, Rev 1. https://www.st.com/resource/en/application_note/an5923-how-to-optimize-the-rf-board-layout-for-stm32wl3x-mcus-stmicroelectronics.pdf
3. Microchip (Atmel), "Atmel AT02865: RF Layout with Microstrip", application note 42131B-WIRELESS-05/2013. https://ww1.microchip.com/downloads/en/Appnotes/Atmel-42131-RF-Layout-with-Microstrip_Application-Note_AT02865.pdf
4. Texas Instruments, "CC13xx/CC26xx Hardware Configuration and PCB Design Considerations", application note SWRA640H. https://www.ti.com/lit/pdf/swra640
7. Maxim Integrated, Tutorial 5100, "General Layout Guidelines for RF and Mixed-Signal PCBs", by Michael Bailey. https://www.maximintegrated.com/en/design/technical-documents/tutorials/5/5100.html now redirects to analog.com, which timed out on 2026-12-06; read in the Internet Archive's copy of 2019-11-18, https://web.archive.org/web/20191118014628id_/https://www.maximintegrated.com/en/design/technical-documents/tutorials/5/5100.html. Added for v3.
8. Altium, "Clearing Up PCB Trace Impedance Calculators and Formulas". https://resources.altium.com/p/clearing-trace-impedance-calculators-and-formulas. Added for v4.
9. Missouri S&T EMC Laboratory, "Microstrip Impedance Calculator". https://emclab.mst.edu/resources/tools/pcb-trace-impedance-calculator/microstrip/. Added for v4. The page says its formulas are from IPC-2251, the IPC design guide for high-speed boards, not from IPC-2141: it is cited only for how close a closed formula of this kind comes, not as a statement about IPC-2141.

Documents of this board's own parts (a second voice only, never a gate's only source):

5. Maxim Integrated (Analog Devices), MAX2837 datasheet 19-0806 Rev 2, pin description, page 14. The receiver at the end of this task's path.
6. Maxim Integrated, MAX2837 Evaluation Kit data sheet, "Layout Considerations", page 2.

[2] and [4] are written around one family of radio chips. None of those chips is on this board, and they are quoted only where they state general RF layout practice. Every gate also rests on [1], [3] or [7], which are about the technique and no chip.

v3 (2026-12-06), the whole file: every gate was put to one test (would an experienced designer do this untold, on any board with an RF line?) and given a test that can be decided on an empty board. Of fifteen v2 gates, ten live on in nine gates (the v2 gates on close placement and on direct routing are now one), and five are gone.

## Gates

### P1. Hanging parts on the line
- Source: [1], section 14.2 "Tips for Matching Network", page 35.
- Quote: "Place the shunt components on the RF trace itself. Do not use long traces to connect to the shunt components."
- Source: [1], section 16.3 "RF Trace Layout Considerations", page 45.
- Quote: "For example, taking a branch from the RF trace to place a shunt component would alter impedance matching"
- v3 (2026-12-06): was P2 "Shunt pad on the path". The rule is kept. It now names every part that hangs on the line by one pad (the TVS diode, the bias choke, the two parts across the balanced pair), and the Fail sentence is a comparison that needs no judgement: the side track leaves the through route outside the pad's copper.

### P2. Short RF path
- Source: [1], section 16.3, page 45.
- Quote: "Maintain the shortest possible length for the RF trace because the traces and the substrate below attenuate the RF signal proportionate to the length."
- Source: [2], section 2 "Main rules summary", page 3.
- Quote: "RF traces must be short and straight."
- Source: [4], section 4.2 "Balun - Sub-1GHz", page 16, for the balanced legs.
- Quote: "It is important to keep the balun as close and symmetrical as possible with regard to the RF ports."
- Second voice, [6], page 2.
- Quote: "Keep PCB trace lengths as short as possible to minimize parasitic inductance."
- v3 (2026-12-06): was P3 "RF parts in path order, close together" and R6 "Direct route", now one gate. Both asked whether an open position or a shorter way existed, which on an empty board is always true. The sources say "short" and give no figure, so the yardstick is the published layout's own routed length (kind 3 of general-preferences), one sum for the single-ended path and one for a balanced leg. The order of the parts is no longer tested on its own: the schematic fixes it, and R5 keeps the path on one layer, where it cannot cross itself. The published single-ended path has one hop of 58.6 mm, routed round parts that are not on this board, so this yardstick is lenient; the brief accepts that.

### R1. Unbroken ground underneath
- Source: [1], section 16.3, page 45.
- Quote: "Ensure a clean, uninterrupted ground beneath the RF trace without any other traces crossing the RF trace to allow a proper return path for the RF currents."
- Source: [3], section 6 "Ground Planes and Microstrip", page 10.
- Quote: "At a minimum, the RF ground plane must lie directly underneath the transmission line and have a clear and unobstructed path to the balun, MCU IC and antenna launch areas. Watch out for thermal relief cartwheels and via clearances perforating the RF ground path."
- Source: [7], "Ground Planes".
- Quote: "Partial ground planes on a layer, sometimes required by design constraints, must underlie all RF components and transmission lines. Ground planes must not be broken under transmission line routing."
- Source: [2], section 7 "Routing for transmitter and receiver", page 16.
- Quote: "The best solution is to avoid any slots, and vias in the ground reference plane as illustrated in Figure 16."
- Source: [4], section 4.2, page 16.
- Quote: "There must be an uninterrupted and solid ground plane under all the RF components, stretching from the antenna and all the way back to the ground vias in the chip exposed ground pad (EGP)."
- v3 (2026-12-06): kept. The words "where that via or track could have stood clear" are gone: on an empty board every via is the layout's own and can stand clear. A clearance hole under any part of the RF track's width, or of an RF signal pad, fails, as general-preferences measures copper under a track. The only exception is the opening the starting board has under the connector's signal pad. The published layout fails this gate at two places (the AMP_BYPASS vias beside U14.5 and U12.5); [3] and [2] name via clearance holes under the line, so the gate stands. We decided on 2026-12-06 that the answer key is the published layout with those two vias moved clear; `tasks/rf-50ohm/key-repair.py` makes that repair.
- v4 (2026-12-11): the clearance hole of one via or one pad of another net no longer fails when it takes only part of the width of an RF track, or only part of a pad; ground missing across the whole width still fails, and the RF path's own vias are left to R5. This exemption is our own and goes beyond the guides, since [3] and [2] above name via clearances under the RF path; the new note "Via holes under the RF path" reports each such hole.

### R2. Line width
- Source: [1], section 16.3, page 44.
- Quote: "Ensure that the RF trace has a 50-ohm characteristic impedance. Use impedance calculators to calculate the trace width and gap needed for a given stackup."
- Quote: "The characteristic impedance must be constant throughout the trace. Therefore, maintain a constant width for the RF trace."
- Source: [7], "Microstrip" and "Characteristic Impedance".
- Quote: "The width of the routing, the thickness of the dielectric layer, and the type of dielectric determine the characteristic impedance (typically 50Ω or 75Ω)."
- Quote: "There are several calculators available to properly set the signal conductor line width to achieve the target impedance."
- Source: [3], section 2 "50Ω Unbalanced Microstrip", page 3. A rule of thumb that lands inside the band of the worked-out width.
- Quote: "a trace-width to dielectric-thickness ratio of 2 to1 results in approximately 50Ω Z0"
- Sources for leaving links of 3 mm or less out: [1], section 5, page 16; [2], section 7, page 14; [4], section 4.10, page 20.
- Quote: "For short traces less than 3 mm, the width of the trace for antenna feed can be relaxed."
- Quote: "The interconnections between components are not considered transmission lines since their lengths are much shorter than the wavelength, hence, the impedance of these lines is not critical."
- Quote: "Traces in the balun and LC filter are too short to be considered transmission lines"
- v3 (2026-12-06): reworded. The v2 target was 0.29337 mm, a width the project's README and a routing preset gave; neither is on the task board, so a designer cannot know it. The board file does give the stackup (0.2104 mm of 7628 prepreg, relative permittivity 4.6, 35 µm copper, 12.7 µm mask), so the target is now the width that a microstrip calculator gives for it, worked out under This board, with the general band of a quarter either side. The published width lies inside that band. The width is graded only on line runs, hops with more than 3 mm of track between pads, because [1], [2] and [4] all say that shorter links are not transmission lines. A neck at a pin narrower than the track is allowed for: a 0.36 mm track laid along a 0.24 mm pad of a switch, at its 0.4 mm pitch, comes within 0.10 mm of the next pad, which is under the board's 0.127 mm minimum, so a neck there is ordinary practice.
- Source: [8], for IPC-2141's formulas as the general ones for a microstrip.
- Quote: "IPC-2141 provides empirical impedance equations for common PCB transmission line geometries, including microstrips and striplines."
- Source: [9], for how close such a formula comes at this width (the board's width over height is 1.62).
- Quote: "1.5 < W/H < 2.0 within 5%"
- v4 (2026-12-11): the target is now the width that IPC-2141's formula for a surface microstrip gives for the board's stackup, 0.34 mm, band 0.255 to 0.425 mm. It was 0.36 mm by Hammerstad and Jensen's formula. The gate's words did not change. The reason is to rest on one recognized standard wherever there is one. IPC-2141 itself is sold and was not read; the formula is the one commonly quoted from it, and the field solution with the mask over the track gives the same 0.34 mm. The rows for ground beside the track are the field solution's reductions taken from the IPC-2141 width: that step is our own, not a source's.

### R3. No stubs
- Source: [1], section 16.3, page 45.
- Quote: "Avoid stubs or branching in the RF trace. Stubs have reactive impedance and affect impedance matching."
- v3 (2026-12-06): was R5. Kept as it was; the Fail sentence already needed nothing but the reviewed board.

### R4. Bend shape
- Source: [1], section 16.3, page 45.
- Quote: "Avoid bends in the RF trace. If bends are unavoidable, make a curved bend instead of a sharp bend to maintain a uniform width. For a right-angled turn, mitering can be done, as shown in Figure 51."
- Source: [7], "Transmission Line Bends and Corner Compensation".
- Quote: "In cases where a gradually curved bend is not possible, the transmission line can undergo a right-angle bend (noncurved)."
- Quote: "However, this must be compensated to reduce the impedance discontinuity caused by the local increase in effective line width going through the bend."
- v3 (2026-12-06): was R7. Kept; the Fail sentence now says in degrees what a sharp bend is (two runs meeting at 90 degrees or sharper with no arc and no diagonal piece between them), so that a turn in 45-degree steps is plainly accepted.
- v4 (2026-12-11): the Fail sentence now uses the definition of a sharp corner in `general-preferences.md`, "How to measure", the same as for the pairs (a diagonal of 0.4 track widths takes up a turn). A point where a side track or branch meets the RF track is no longer a bend, because P1 and R3 judge it and one junction should not fail twice.

### R5. No via in the RF path
- Source: [1], section 20 "Vias", page 48.
- Quote: "Avoid using vias to route the RF trace to a different layer."
- Source: [2], section 2 "Main rules summary", page 3.
- Quote: "Avoid using vias on RF signals lines."
- v3 (2026-12-06): was R8. The clause "wherever the signal pads can be joined on that layer" is gone: every part of the path is a surface-mount part that the layout places, and the connector's signal pad is on the front, so the pads can always be joined on one layer. [7] allows a layer change "When layout constraints required" it, with two vias; on an empty board nothing requires one.

### R6. Ground vias
- Source: [1], section 20 "Vias", page 48.
- Quote: "Place ground vias immediately next to pins/pads in the top layer."
- Quote: "A ground via placed far from a shunt component changes the impedance of the component seen at the trace, resulting in an impedance mismatch."
- Quote: "Use plenty of vias spaced not more than one-twentieth of the wavelength of the RF signals between ground fillings at the top layer and inner ground layer."
- Source: [7], "Coplanar Waveguide (Grounded)" and "Ground Planes".
- Quote: "Return currents induced on the top layer are shorted to the underlying ground layer."
- Quote: "Ground vias between layers should be added liberally throughout the RF portion of the PCB."
- Source: [2], section 11 "Via stitching and shielding", page 24, and the checklist, page 28.
- Quote: "To reduce high‑frequency issues, put some vias around the RF path, as shown in Figure 26 below."
- Quote: "less than λ/10 (one tenth) of the highest critical"
- Source: [3], section 6, page 10, for how near copper has to be to count as beside the line.
- Quote: "A keep-away distance of 4x the dielectric thickness will reduce the parasitic effects of copper pour to less than 1%."
- v3 (2026-12-06): was R10 "Ground vias beside a coplanar line", which on a microstrip board graded nothing. The gate now has two tests. The first is the general practice the v2 gates left to a note: each ground pad of an RF part has a ground via next to it ([1]). "Next to" has no figure in the sources, so the yardstick is the longest pad-to-via connection of the published layout. The second is the v2 rule, for a layout that pours ground on the RF layer: that copper is tied to the plane along the line. The sources give a twentieth ([1]) and a tenth ([2]) of a wavelength between vias; the gate uses the more lenient, as the distance from any point of the track to a via. Copper counts as beside the line within four times the dielectric thickness ([3]), a figure from the board's stackup.

### R7. Balanced legs alike
- Source: [4], section 4.2 "Balun - Sub-1GHz", page 16.
- Quote: "Therefore, the trace length from the single ended port to each of the RF pins should be equal to achieve best amplitude and phase balance."
- Source: [3], section 3 "100Ω Balanced Microstrip", page 5, and section 4 "Connecting to Baluns", page 9.
- Quote: "The PCB designer needs to preserve the 100Ω balanced impedance between the wireless MCU output and the balun, even if this distance is relatively short."
- Quote: "These components would be placed side-by-side to keep the mirrored structure of the balanced conductors."
- v3 (2026-12-06): was R12. The idea is kept. "Lengths that differ no more than the pad positions require" and "longer than a route open to it would make it" could not be decided on an empty board, so each leg is now the other's target with the general band: same layer, widths within a quarter, lengths within a quarter. [3] is added as the general source for the mirrored structure.

## Notes

- **Line dimensions.** The measurements behind P2 and R2 ([1], section 16.3, pages 44 and 45).
- **Ground on the RF layer.** v3 (2026-12-06): this note takes the place of three v2 gates, R3 "Constant coplanar gap", R4 "Width of the coplanar ground" and R11 "Pour kept off a microstrip". [3] wants a pour kept away from a microstrip; [1] and [2] bring ground close and call the line coplanar. These are two accepted practices that the sources disagree on, and the published layout has no copper on the RF layer at all, so none of the three is graded. The effect of nearby ground on the impedance is covered in R2 by the widths This board gives.
  - Quote: "For microstrip designs the copper pour on layer-1 should be kept away from the transmission line."
  - Quote: "For the CPWG, maintain a constant gap between the RF trace and the adjacent ground."
  - Quote: "For the CPWG, ensure that the ground pour area on either side of the trace is wider than the gap between the grounds."
- **Ground via detail.** [7], "Grounding of Shunt-Connected Components"; [1], section 20, page 48. The count and the sharing of vias differ between sources, so they are reported.
  - Quote: "the recommended practice is to use at least two grounding vias for each component"
  - Quote: "Never share a via with multiple pins or pads. Allow separate vias for each pin or pad."
- **Other tracks beside the RF track.** v3 (2026-12-06): was gate R9 "Separation from other tracks". The practice is general, but no source gives a distance or a length, and the only other tracks on this board are three static switch-control lines and short supply connections. With no figure the gate could only be judged by eye, so it is a note.
  - Quote: "Do not place any other traces close to and parallel to the RF trace. This causes mutual coupling of the signals between traces."
  - Quote: "Coupling between parallel microstrip lines will increase with decreasing separation and increasing parallel routing distance."
- **Via holes under the RF path.** v4 (2026-12-11): new, with R1. It reports the holes that R1 no longer counts; [3] and [2], quoted under R1, warn against via clearances under the line.

## Left out, and why

- v3 (2026-12-06): the v2 gate "Antenna match at the feed" is gone. The practice is general, but this board has no antenna matching network (the jack is a 50 ohm connector, and the parts at it are a protection diode, a bias choke and a DC block), so the gate graded nothing here.
- v3 (2026-12-06): the v2 notes "Shunt capacitor grounds" and "Test points" are gone. The board has no shunt matching capacitor and no test point on the RF path.
- v3 (2026-12-06): the two legs of the balanced pair are not held to a 100 ohm differential width. Each stretch of a leg is shorter than 3 mm on the published layout, and the board file gives no target for the pair.
- The via pitch of a twentieth to a tenth of the guided wavelength ([2], section 11, page 25) is given there for a ring of vias at the board edge. R6 uses the tenth only as a lenient reach from the track to a via; the spacing itself is reported in a note.
  - Quote: "The distance D between each via is determined according to the following equation:"
- [7], "Transmission Line Bends and Corner Compensation", asks for a bend radius of at least three line widths. R4 follows [1], which accepts any curved or mitred bend.
