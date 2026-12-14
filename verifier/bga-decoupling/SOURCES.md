# bga-decoupling: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links. Sources [1], [2], [5], [8], [9] and [10] were added for v3 on 2026-12-06.

General sources (a layout guide, or an application note about the technique):

1. Texas Instruments, "General hardware design/BGA PCB design/BGA decoupling", application report SPRABV2, February 2019. https://www.ti.com/lit/pdf/sprabv2.
2. Texas Instruments, "High-Speed Layout Guidelines", application report SCAA082A, November 2006, revised August 2017. https://www.ti.com/lit/pdf/scaa082.
3. Texas Instruments, "Sitara Processor Power Distribution Networks: Implementation and Analysis", application report SPRAC76H. https://www.ti.com/lit/pdf/sprac76. Written for one maker's processors; its layout rules are about the technique.
4. Texas Instruments, "nFBGA Packaging", application report SPRAA99C. https://www.ti.com/lit/pdf/spraa99.
5. Lattice Semiconductor, "PCB Layout Recommendations for BGA Packages", technical note FPGA-TN-02024-5.7, September 2026. https://www.latticesemi.com/view_document?document_id=671.
8. Steve Arar, "Via Configurations for Connecting Decoupling Capacitors", All About Circuits, 7 October 2019. https://www.allaboutcircuits.com/technical-articles/different-via-configurations-for-connecting-decoupling-capacitors/.
9. Zachariah Peterson, "Decoupling Capacitor Connections: Traces or Vias?", Altium resources, created 14 January 2026. https://resources.altium.com/p/decoupling-capacitor-connections-traces-or-vias.

Second voices (guides for one chip or one chip family; none of them carries a gate alone):

6. STMicroelectronics, "Getting started with STM32MP151, STM32MP153 and STM32MP157 line hardware development", application note AN5031, Rev 5.
7. Lattice Semiconductor, "iCE40 Hardware Checklist", technical note FPGA-TN-02006, version 2.4. The checklist for this task's FPGA.
10. Texas Instruments, "AM62x SiP Escape Routing for PCB Design", application note SPRADD4, October 2023. https://www.ti.com/lit/pdf/spradd4.
11. Texas Instruments, "PCB Design Guidelines for 0.4mm Package-On-Package (PoP) Packages, Part I", application report SPRAAV1C.

Not obtained on 2026-12-06: AMD/Xilinx UG483 and UG583, Intel AN 574 and AN 114, Microchip AC393, NXP AN10778 and Analog Devices MT-101. Their sites refused the download or returned an HTML page. Nothing is quoted from them. Five of the seven general sources are therefore from one maker (TI).

## Gates

### P1. Local capacitor at its ball
- Source: [1], section 3 "Methods of Placement for Bypass Capacitors", page 3.
- Quote: "This will allow caps to fit directly underneath the part and inductance will be minimized greatly Vs. placing the caps outside the footprint area."
- Source: [3], section 6 "Checklist for PDN", page 13.
- Quote: "Placement of decoupling capacitors and their associated vias should be as close to the processor ball as possible. Reserve the space directly underneath the processor for this purpose."
- Source: [5], section 4.4.4, page 39, a breakout example.
- Quote: "Decoupling 0402 capacitors are placed at secondary layer for VCC and VCCIOs."
- Second voice: [6], section 9.6 "Decoupling", page 51.
- Quote: "These capacitors need to be placed as close as possible to, or below, the appropriate pins on the underside of the PCB."
- v3 (2026-12-06): reworded. The v2 test, "farther from its ball than an open site would put it", cannot be decided on an empty board. The gate now measures the gap from the supply pad to the nearest ball of the rail against the published layout's own figure, 0.67 mm (C77 pad 1 to ball D8), because the general sources say only "as close as possible". The mounting vias left the gate: R2 measures them. The via-in-pad clause is gone with the open sites.
- A voice that weighs placement less, recorded here: [9] says of a BGA on planes that "the capacitor location becomes less sensitive than it would be for a trace-connected leaded package", and [1], page 5, calls placement "a secondary concern" beside trace length. Neither tells the designer to keep capacitors away from the balls, and on this board only `+3V3` and `GND` have planes.
- Source: [1], section 3, page 3, and section 6 "Summary", page 5.
- Quote: "Short capacitor trace length is the most important measure of inductance in most PCB systems. Placement in relation to the BGA is also important, but not as important as trace length."
- Quote: "Where you place them in relation to the BGA is a secondary concern to this because planes have very low inductance. Shortening the cap traces to/from the ground/power plane is THE MOST IMPORTANT concern for making a low inductance connection."
- v4 (2026-12-11): relaxed. The gap from the supply pad to its ball is now held to two ball pitches, 1.60 mm, a figure from the footprint, in place of the published layout's 0.67 mm, because the sources put the capacitor's trace length before its place beside the BGA (the two quotes of [1] just above); the multiplier two is our own.

### P2. One local capacitor to a ball
- Source: [1], section 2 "General Number and Value of Pin (bypass) Capacitors Required", page 2.
- Quote: "TI recommends placing one 0.1 µF cap (in the smallest possible package size, to reduce lead inductance) as close to the chip as possible for every two power pins."
- Second voice: [6], section 9.6, page 51.
- Quote: "each power supply pair must be decoupled with ceramic capacitors"
- Second voice: [7], section 7 "Layout Recommendations", page 17.
- Quote: "Each power pin has its own decoupling capacitor, typically 100 nF, that should be placed as close as possible to each other."
- v3 (2026-12-06): reworded. v2 decided which ball a capacitor serves by following its tracks. On a board where every track is the layout's own, the ball is now the one nearest the capacitor's supply pad, so the gate is an order test on positions alone. Its idea is unchanged: the capacitors of a rail are shared out over its balls, not stacked at one.

### P3. Smallest capacitor nearest
- Source: [2], section 2.4 "Decoupling Capacitors", page 13.
- Quote: "Place the lowest valued capacitor as close as possible to the device to minimize the inductive influence of the trace."
- Source: [1], section 2, page 2.
- Quote: "The larger bulk capacitors can be a little farther away, but still should be as close to the part as practical."
- Source: [3], section 5.1, page 12.
- Quote: "The mid-frequency capacitors are much smaller than the bulk capacitors and can be placed closer to the transistor circuit."
- v3 (2026-12-06): new gate. The smallest capacitor nearest the pin is general decoupling practice, every rail of this board has a 100 nF and a 4.7 µF capacitor, and v2 had no gate for their order (only a note on bulk capacitors and the supply entry, which this board no longer has). It is an order test at one ball: the local capacitor is nearer than the bulk capacitor that stands at the same ball.
- Source: [1], section 2.1 "Value For Pin Capacitors", page 2, for the allowance.
- Quote: "With the newer ceramic capacitor dielectrics, inductance is related only to the physical size of the capacitor body rather than the value of the capacitor."
- v4 (2026-12-11): relaxed. A local capacitor now fails only when its gap is greater than the bulk capacitor's by more than its own body length, 1.0 mm for the 0402 footprint, a hard allowance with no band; before, the gate had no allowance, and every failure in the batch was a difference of 0.05 to 0.16 mm. The allowance and making it hard are our own, with [1] section 2.1 as the reason.

### R1. A connection of its own for each local capacitor
- Source: [2], section 2.4, page 13.
- Quote: "Connect the pad of the capacitor directly with a via to the ground plane."
- Source: [3], section 3 "Physical Layout Optimization of the PDN", page 5 (again on page 13).
- Quote: "Whenever possible, attempt to achieve a ratio of 1:1 (or better) for component pins and associated vias. Do not share vias among multiple capacitors."
- v3 (2026-12-06): reworded from v2 R1 "Separate mounting vias". v2 failed a shared via only "when a demonstrated alternative gives one of them a via of its own", which cannot be judged on an empty board. The gate is now an order test and asks less than [3]: it fails only a pad of a local capacitor that reaches no via or ball except through another capacitor's pad (a chain). Two capacitors that end on one via by tracks of their own are reported in the note on shared vias, because a bulk and a local capacitor of one ball meet at that ball's via by design, and because [1] accepts shared vias for balls.
- To note: the published layout has three such pads (C18 pad 2, C21 pad 2, C24 pad 2). On the full board the gaps between the balls were taken by signal vias; on this board they are free. A voice for the published practice, from a guide for one chip, [10], section 10:
- Quote: "Note the sharing of the GND pad of the capacitor with other capacitors in the vicinity, which allows saving routing resources."

### R2. Short track from each local capacitor pad to its via
- Source: [1], section 6 "Summary", page 5.
- Quote: "Be absolutely sure that the traces for decoupling caps are as short as humanly possible."
- Source: [3], section 3, page 7.
- Quote: "This trace should be as short and wide as possible. Wherever possible, minimize the trace by locating vias near the solder pad landing."
- Source: [8].
- Quote: "The conventional method of mounting a decoupling capacitor is placing the vias next to the capacitor pads"
- v3 (2026-12-06): reworded from v2 R2. The v2 test, "a distant via when there was room for the via beside the pad", cannot be decided on an empty board. The sources give no length, so the gate uses the published layout's own figure: 1.51 mm, the longest track there that runs from a pad of a local capacitor straight to a via (C20 pad 2). The three pads that R1 flags are not part of the figure, so that the yardstick does not excuse them. Lengths are now from pad centre to via centre, as general-preferences measures routed length; v2 measured the exposed trace between the lands.
- v4 (2026-12-11): relaxed. A track to a via now passes up to one and a half times the published figure, and a pad joined straight to a ball pad of its net on one layer, with no via, is held to the R2 and R3 figures added together, with the band of general-preferences. The half is our band for ordinary distances, not a source's figure.

### R3. Short fan-out from each supply and ground ball
- Source: [4], section 2.5 "Conventional PCB Design", page 9, figure 2-6, on the dog-bone fan-out.
- Quote: "method is used to connect the through-hole via and the pad. This reduces the risk of trapped voids that can reduce the board mount process margin."
- Source: [1], section 2, page 2.
- Quote: "Power and ground routes to the BGA should go as directly as possible to the power and ground planes"
- Source: [5], section 4.1.1, page 17, the breakout example for this package, and section 4.3.1, page 35, an example with vias in the pads.
- Quote: "This breakout places an ICE40HX8K in a 9 × 9 mm, 0.8 mm pitch, 121-ball caBGA package in a 4-layer stackup with maximum I/O utilization. This example utilizes a 0.127 mm trace width/space, escape via pad of 0.350 mm and via drill of 0.200 mm."
- Quote: "in a 4-layer routing using via-in-pad technology. All vias are to be non-conductive epoxy filled."
- v3 (2026-12-06): reworded from v2 R4 "Short fan-out to a through via". On the new board the layout draws the fan-out of all 25 supply and ground balls, so the gate is no longer NA. "A track passing an open gap to reach a more distant one" is replaced by a length against the published layout's own figure, 2.50 mm (ball G4, which shares the via of E4). The ban on a via in a ball pad stays as an order test: [5] shows that vias in pads need filled vias, and the board file names no such process.

### R4. Ground plane left whole under the BGA
- Source: [3], section 6, page 13.
- Quote: "Whenever possible, the power and ground planes should be solid as this provides a continuous return path for return current."
- Source: [2], section 2.3 "Power and Ground Planes", page 10.
- Quote: "As previously mentioned, a complete ground plane in high-speed design is essential."
- v3 (2026-12-06): reworded from v2 R5 "Continuous plane copper". v2 failed a slot "where copper could have been kept through the gap", which cannot be decided on an empty board. The gate is now an order test: under the BGA the ground plane's layer carries no track, no zone of another net and no cut-out. Joined clearance holes of vias became a note, because they follow from the via pitch and not from a choice a reviewer can measure against a rule. The supply plane is not in the gate: an island for a second rail in it is ordinary practice.

## Notes

- Shared vias. [3], quoted under R1, asks for one via for each pin "whenever possible". [1], section 3, page 3, accepts a shared via for two balls, and discourages more:
  - Quote: "Sharing more than two power/gnd balls to one via is discouraged because of the extra inductance it causes."
- Loop of each local capacitor. Was the v2 gate R3 "Nearest ground ball"; see Left out. [11], section 20, page 21:
  - Quote: "When selecting a power and ground, choose the ground closest to the power pin for each decoupling capacitor."
- Mounting. [3], section 6, page 13, prefers wide traces and large vias and gives no figure; section 3, page 7, recommends vias in the capacitor pads only if the process allows.
  - Quote: "Use of short and wide surface traces to connect capacitor pads to the vias connected to the planes below is preferred."
  - Quote: "Use of large diameter vias is preferred for reduced inductance/resistance."
  - Quote: "If the PCB manufacturing process allows, and if cost-effective, via-in-pad (VIP) geometries are strongly recommended."
- Balls without a local capacitor. [11], section 20, page 21, allows one capacitor for several balls on its 0.4 mm design:
  - Quote: "A single decoupling capacitor can serve up to three balls."

## Left out, and why

- v3 (2026-12-06): v2 R3 "Nearest ground ball" is dropped as a gate. Its only source is one sentence of [11], a guide for one processor in a 0.4 mm package-on-package; no general source says which ground ball a capacitor must choose, and the v2 test needed a reading of our own (a ground via within one ball pitch). The loop it was after is held by P1, R2 and R3. It stays as the note on the loop.
- v3 (2026-12-06): the v2 note "Bulk capacitors and the supply entry" is gone. The regulators are not on the new board, so it has no supply entry. P3 grades the order of bulk and local capacitors at a ball.
- v3 (2026-12-06): the v2 bullets in How to grade on mounting vias, on which ball a capacitor serves by its tracks, and on via-in-pad as an open site are gone with the tests that used them.
- [7], Table 2.2: the capacitor values for each pin. They are the schematic's matter.
- [1], section 2, page 2: "Do not wire the BGA balls to the capacitor before going to the ground and power plane!" Not used. On this board three of the five rails have no plane, and [3] and [6] put the capacitor at the ball.
- Research R10 ([3], section 3, page 5), wide supply traces: the general High current gate covers a supply feed where a current is named. None is named on this board.
- Research R13 ([3], section 6, page 13), placing the regulator: no regulator is on this board.
