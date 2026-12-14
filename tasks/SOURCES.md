# Where the tasks come from

Every task is cut out of a real, open-source board: the starting board holds the board's outline, layer stack
and planes, the parts of one section, and the schematic of the whole design. Each board's licence applies to
the task made from it, to its answer key, and to every layout in `rollouts/` that a model made of it. The licence is what
the repository's own licence file or README says for its hardware, at the commit named. The text of each is in
`licences/`.

| Task | Cut from | Commit | Licence | Board |
|---|---|---|---|---|
| `bga-decoupling` | https://github.com/GlasgowEmbedded/glasgow | `fe84050f28` of 2026-12-04 | 0BSD or Apache 2.0 | `glasgow.kicad_pcb` |
| `buck-converter` | https://github.com/opulo-inc/lumenpnp | `64cf68d5b7` of 2026-10-14 | CERN-OHL-W v2 (hardware) | `mobo.kicad_pcb` |
| `crystal-osc` | https://source.mnt.re/reform/reform.git | `73c561875a54` | CERN-OHL-S v2 | `reform2-motherboard30.kicad_pcb` |
| `ddr-length-match` | https://github.com/antmicro/lpddr4-test-board | `5c8b5d3c27` of 2025-11-06 | Apache 2.0 | `lpddr4-test-board.kicad_pcb` |
| `esd-protection` | https://github.com/GlasgowEmbedded/glasgow | `fe84050f28` of 2026-12-04 | 0BSD or Apache 2.0 | `glasgow.kicad_pcb` |
| `ethernet-phy` | https://github.com/OLIMEX/ESP32-POE | `deb38a377d` of 2026-09-16 | Apache 2.0 | `ESP32-PoE_Rev_M2.kicad_pcb` |
| `exposed-pad-thermal` | https://github.com/EEVengers/ThunderScope | `df2b845927` of 2026-10-18 | CERN-OHL-P v2 (hardware) | `Thunderscope_Rev5.3.kicad_pcb` |
| `gate-drive` | https://github.com/LibreSolar/mppt-2420-hc | `b1c11fee82` of 2021-05-03 | CERN-OHL-W v2 | `mppt-2420-hc.kicad_pcb` |
| `hdmi-tmds` | https://github.com/antmicro/jetson-nano-baseboard | `d8d0b2d71a` of 2025-12-31 | Apache 2.0 | `jetson-nano-baseboard.kicad_pcb` |
| `high-current` | https://github.com/LibreSolar/bms-c1 | `7c2dcc1c4f` of 2026-11-12 | CERN-OHL-W v2 | `bms-c1.kicad_pcb` |
| `isolation-barrier` | https://github.com/OLIMEX/ESP32-POE-ISO | `c19307ecd8` of 2026-10-07 | CERN OHL v1.2 | `ESP32-PoE-ISO_Rev_O.kicad_pcb` |
| `kelvin-sense` | https://github.com/LibreSolar/bms-c1 | `7c2dcc1c4f` of 2026-11-12 | CERN-OHL-W v2 | `bms-c1.kicad_pcb` |
| `rf-50ohm` | https://github.com/greatscottgadgets/hackrf | `6166455ade` of 2026-11-24 | CERN-OHL-P v2 (this board) | `hackrf-one.kicad_pcb` |
| `usb3-ss` | https://github.com/antmicro/jetson-nano-baseboard | `d8d0b2d71a` of 2025-12-31 | Apache 2.0 | `jetson-nano-baseboard.kicad_pcb` |
