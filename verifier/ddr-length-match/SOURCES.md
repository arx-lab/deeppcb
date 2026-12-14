# ddr-length-match: where each criterion comes from

The sources behind each gate, with the words each gate rests on. The sources themselves are not copied here: follow the
links.

Every source here is a memory-routing guide written by a maker of controllers. None is the datasheet of a part on this
board. A rule that several of them share is treated as general practice; a number that only one of them gives is not
a gate's number unless it is the most lenient of the general figures.

1. Microchip Technology, "SmartFusion 2 and IGLOO 2 FPGA Board and Layout Design Guidelines", revision G, section 2.10.2.1 "Data Group Signal Routing". https://onlinedocs.microchip.com/oxy/GUID-2952C8AA-A592-489E-8058-3FD06065EDDB-en-US-7/GUID-BF756F91-DDD4-4FA1-A655-8DEF8A1968D2.html
2. Texas Instruments, "DDR3 Design Requirements for KeyStone Devices", application report SPRABI1D. https://www.ti.com/lit/pdf/SPRABI1
3. STMicroelectronics, "STM32MP1 Series DDR memory routing guidelines", application note AN5122 Rev 3. https://www.st.com/resource/en/application_note/an5122-stm32mp1-series-ddr-memory-routing-guidelines-stmicroelectronics.pdf
4. AMD (Xilinx), "Zynq-7000 SoC and 7 Series Devices Memory Interface Solutions v4.2", user guide UG586. The guide of the maker of the FPGA on this board; a second voice only.
5. AMD (Xilinx), "UltraScale Architecture PCB Design User Guide", UG583 v1.22.1.
6. Microchip Technology, "SAMA5D2 Dynamic Memory Implementation Guidelines", application note AN2717, section 3 "Hardware Aspects". https://onlinedocs.microchip.com/oxy/GUID-BCEA4067-D69A-4529-81CC-133D9195C03C-en-US-4/GUID-C33E36ED-2752-4075-9EE6-5DBA2F0D2B36.html (added for v3). Its list of guidelines for SDRAM signals refers to the memory maker's Technical Note TN-46-14.

## How to grade

- v3 (2026-12-06): "the breakout" is now "the pad field", since one end part is placed by the layout. The sentence that added lengths inside a package is gone: the board gives none. The sentence about the guidelines' widest numbers is gone: each gate now says what kind of number it uses.

## Placement

- v3 (2026-12-06): one end part is now placed by the layout. No placement gate was added: no general source gives a distance or a length for a byte lane that is not one controller's, and the routing gates judge what a poor placement causes.

## Gates

### R1. Lane matched in length
- Source: [6], section 3. The most lenient of the general figures, and stated for the lane as a whole.
- Quote: "Trace length difference between signals from the same data byte lane should not exceed 50 mils."
- Source: [3], section 6.1, page 24.
- Quote: "DQ or DQM to DQS_N/DQS_P +/- 40 mils (1.016 mm)"
- Source: [1], section 2.10.2.1, and [2], section 6.3.1.6, page 19, are tighter.
- Quote: "Within the data lane, each trace must be matched to within ±10mils of its respective data strobe"
- Quote: "All nets within a single data group must be length-matched with ±10 mils."
- v3 (2026-12-06): reworded. Was "Data and mask matched to the strobe" within 40 mil, one controller guide's figure. The gate now takes the most lenient general figure for a byte lane, 50 mil between any two nets of the lane, which a designer knows as "match the lane to within a millimetre or so". Controller-specific figures are in the note.

### R2. Strobe legs matched
- Source: [6], section 3. The most lenient of the general figures.
- Quote: "DQS/DQSN signal pairs should be routed as differential signals with the length difference between traces not exceeding 20 mils."
- Source: [1], section 2.10.2.1, and [2], section 6.3.1.6, page 19, are tighter.
- Quote: "The DQS and DQS# need to be matched within ± 5mils."
- Quote: "All data strobe pairs must be length-matched with ±1 mils of each other."
- v3 (2026-12-06): reworded. Was 5 mil, the wider of two controller guides' figures. The gate now takes the most lenient general figure, 20 mil.

### R3. Strobe routed as a pair
- Source: [6], section 3.
- Quote: "DQS/DQSN signal pairs should be routed as differential signals"
- Source: [2], section 6.3.1.6, page 19.
- Quote: "pairs must be routed differentially."
- Source: [3], section 5.2, page 17.
- Quote: "The spacing between N and P must be constant"
- v3 (2026-12-06): reworded. The test is now what can be measured: same layer, next to each other, nothing of another net between. "A gap that changes for no reason the pads give" and the limit on a bump's length could not be decided from the board and are gone.
- v5 (2026-12-12): the rule "Pair kept together" of `general-preferences.md` was added to this gate.
  The gate's own words are unchanged. Sources, with quotes and links: `../SOURCES-pair-kept-together.md`. 2.5 mm: IDT (Renesas) Tsi384 and Tsi381 board design guidelines and Philips AN10373, 100 mil;
  6.35 mm: TI SLLA414, 0.25 in; 1.5 mm and 3%: measured on six published boards.

### R4. One layer for the lane
- Source: [6], section 3.
- Quote: "Signals belonging to the same data byte lane should be routed on the same layer."
- Source: [1], section 2.10.2.1.
- Quote: "The DQS signal must be routed along with associated data byte lane on the same critical layer with the same via count."
- Source: [2], section 6.3.1.6, page 19.
- Quote: "All nets in a single byte-lane group should be routed on the same layer"
- v3 (2026-12-06): kept. "Breakouts" are now "pad fields".

### R5. Same number of vias
- Source: [2], section 6.3.1.6, page 19.
- Quote: "All nets in each data group must have same number of vias"
- Source: [1], section 2.10.2.1, quoted under R4 ("with the same via count").
- v3 (2026-12-06): reworded. Equal counts stay. The limit of two vias and the ban on a via between the breakouts each came from one controller's guide and are dropped.

### R6. Unbroken plane under the lane
- Source: [2], section 6.3.1.6, page 19.
- Quote: "All data-group nets must route adjacent to a solid ground plane."
- Source: [1], section 2.10.2.1.
- Quote: "The reference plane for data signals must be GND plane and must be contiguous between memory and SmartFusion2/IGLOO2."
- Source: [3], section 6.5.1, page 26, accepts the memory's supply plane on one layer.
- Quote: "This power plane must overlap every DDR3/3L (LPDDR2/3) trace on the bottom layer, in order to avoid impedance discontinuities."
- v3 (2026-12-06): reworded. The gate fails a crossing of a split or a void, or a track with no plane beside it. Ground against supply is a note: the guides differ, and the starting board sets which plane lies beside each layer. The demonstrated-alternative test is gone.
- v4 (2026-12-11): a void now fails only where the track's plane has no copper across its whole width (`general-preferences.md`, "Plane under a track"), and the lane's own holes, with the strip the fill leaves at their rim, count as plane copper. Crossing a split still fails, with no exception for a pair crossing together: the lane is single-ended apart from the strobe pair.

### R7. Point to point
- Source: [2], section 6.3.1.6, page 19.
- Quote: "Data group nets are routed point-to-point and do not have VTT terminations."
- Source: [5], chapter 2, the heading of its LPDDR4 data routing.
- Quote: "LPDDR4 without ECC Data (DQ and DM) Point-to-Point Routing"
- v3 (2026-12-06): kept.

## Notes

- Meanders: [2], section 6.3.1.6, and [1], section 2.10.2.1, for adding length by serpentines; [2], section 6.3.1.3, page 16, and [3], section 5.2, page 17, for the spacing of the turns and its exception at the parts.
- Quote: "Serpentine routing must be used to adjust the data group signals to meet this requirement."
- Quote: "Switchback patterns are preferred."
- Quote: "Center-to-center spacing, including serpentine, must be at least 5 W where W is the trace width."
- Quote: "The only exceptions should be made when signals are very close to the memory chip or STM32MP1 Series, due to the constraints of high via density and BGA pitch"
- Lengths: [4], "Trace Lengths", printed page 198, gives the FPGA maker's DDR3 rule as a delay.
- Quote: "The maximum electrical delay between any DQ or DM and its associated DQS/DQS# must be ≤ ±5 ps."

## Left out, and why

- The v2 gate "Length added in the line, not by a detour" (dropped in v3, now part of the Meanders note): "a detour away from the rest of the lane" has no measure, and on a board with two parts there is nothing to detour around. R4 and R5 already fail a net that leaves the lane's layer or takes extra vias.
- The v2 gate "Meander spacing" (dropped in v3, now part of the Meanders note): four to five track widths between the turns is one controller guide's figure for long runs; the guides themselves except the fan-out at the parts, and this lane is fan-out from end to end.
- Via limits ([2]: a maximum of two; [5]: no via in the middle of a net): each from one controller's guide.
- Track impedance as a number: the stackup in the board file is KiCad's default fill-in, not the fabricator's (This board).
