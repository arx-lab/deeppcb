# Sources of the rule "Pair kept together"

The rule is in `general-preferences.md`, section "Pairs kept together". Four gates name it: `ddr-length-match` R3,
`ethernet-phy` R2, `hdmi-tmds` R1 and `usb3-ss` R1. `tools/measure.py pairing` measures it.

It was added on 2026-12-12, after all 672 layouts had been graded. It only adds a test: no other words of those gates
changed, so it can turn a pass into a fail but never a fail into a pass. Every layout that had passed its pair gate (154)
was then graded on this rule alone; 39 of them fail it. Layouts that pass every gate went from 216 to 203.

## Where the figures come from

| Test | Figure | Where it comes from | Worst of 180 published pairs |
|---|---|---|---|
| 1. Length of a stretch apart | 2.5 mm | 100 mil (2.54 mm) in three PCIe guides, below | 1.76 mm |
| 2. The same, at pads and vias | 6.35 mm | 0.25 in, the guides' limit for leaving a package | 4.11 mm between the fan-outs; fan-outs 6.57 mm and one of 8.87 mm |
| 3. Widest parting | 1.5 mm | The published boards | 1.49 mm |
| 4. Length that both legs add | 3% of the run | The published boards | 0.7% |

The last column is what `measure.py pairing` finds on 180 pairs of six published open-source boards: Jetson Nano
baseboard (66 pairs), MNT Reform (44), ButterStick (39), LPDDR4 test board (17), ThunderScope (9) and OrangeCrab (5).
179 of the 180 pass the rule with its band of a quarter. The one that fails is the Ethernet pair with the 8.87 mm fan-out.
An earlier measurement, with another way of counting, found 2.8% for test 4; the figure of 3% was set on that one.

## 2.5 mm

- IDT (Renesas), "Tsi384 Board Design Guidelines", PCIe, section 1.3.
  https://www.renesas.com/en/document/oth/tsi384-board-design-guidelines
  Quote: "If board constraints require routing sections of a differential pair uncoupled ... then the width of the
  uncoupled section of trace can be increased to 7 mil ... This applies to uncoupled sections that exceed 100 mil in
  distance." The Tsi381 guide says the same.
- Philips (NXP), AN10373, PCIe. Quote: "if the section is 100 mils or longer."

  Both set a threshold, not a ban: a longer section is allowed there if its tracks are widened. The rule is stricter in
  that it does not make that exception.
- Donald Telian, "Which Discontinuities Are Small Enough to Ignore?", Signal Integrity Journal, April 2022.
  https://www.signalintegrityjournal.com/articles/2548-which-discontinuities-are-small-enough-to-ignore
  The rule of thumb it quotes: "any feature smaller than 0.1 UI can be ignored". As a length that is 1.5 mm at 10 Gb/s,
  2.5 mm at 6 Gb/s and 3.0 mm at 5 Gb/s.
- Howard Johnson, "Breaking Up A Pair", EDN, November 2000. https://www.sigcon.com/Pubs/edn/breakinguppair.htm
  Quote: where the legs separate, "the differential impedance in the separated region reverts to its original, uncoupled
  value".
- Altium, "PCB Routing Rules". https://resources.altium.com/p/pcb-routing-rules-single-ended-and-differential-signals
  Quote: "the uncoupled section will look like an impedance discontinuity, so it must be sufficiently short." No figure.

The figure is the same for a slow pair as for a fast one. A slow signal, such as 100 Mb/s Ethernet, would work with much
longer stretches apart; the rule asks for good practice, and a low speed is no reason for careless routing. For pairs at
10 Gb/s or more 2.5 mm is lenient.

## 6.35 mm at pads and vias

- The same IDT guides. Quote: "The breakout areas should not exceed 250 mil in length".
- Texas Instruments, SLLA414. Quote: "package break-out must occur within 0.25 inches of the package."

## Several short bumps, not one long one

- IBM, US patent 8,595,682 B2 (2013), background. Quote: "'all-in-one-place' correction of phase mismatches worsens mode
  conversion of differential to common-mode energy which also degrades signal quality."
- Altium, "Differential Pair Length Matching".
  https://resources.altium.com/p/differential-pair-length-matching-best-practices-signal-integrity
  Quote: "If, instead of having one long tuning structure, we broke it up into smaller tuning structures at specific
  locations where the delay arises, the reflections and mode conversion would be pushed out to higher frequencies."

## Together along the whole way

- Toradex, "Layout Design Guide". Quote: "High-speed differential pair signals need to be routed in parallel with a
  specific, constant distance between the two traces."
- Texas Instruments, SPRAAR7 and SNLA426. Quote: "Route all high-speed differential pairs together symmetrically and
  parallel to each other."
- STMicroelectronics, AN5122. Quote: "The spacing between N and P must be constant".

## What is our own choice

- "Together" as no more than three times the usual gap, or 0.5 mm. The guides ask for less than two times at the crest of
  a bump (Philips AN10373: "The maximum distance between traces in a serpentine section should be less than two times the
  distance between traces in a non-serpentine section"), and real boards go wider.
- 0.25 mm as the least length together between two bumps.
- That the pad field of a ball-grid part is not judged, and the wider limit where both legs reach a pad of one part.
- The 1.5 mm and the 3%, which rest on the published boards alone. Six good boards are not a standard.

No source was found that says how often a pair must come back together, or for what share of its length. IPC's text on
this could not be read: the standards are sold.
