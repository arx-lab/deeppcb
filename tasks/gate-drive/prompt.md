The KiCad 10 project in `project/` has a board, `mppt-2420-hc.kicad_pcb`. The board is empty apart from its outline, its layer stack, its supply and ground planes, and 20 parts.

One part, J1, is placed and locked: leave it where it is. The other 19 parts stand in rows below the board outline:

C1, C2, C3, C4, C6, C10, C12, D14, D15, D16, Q1, Q2, R1, R2, R3, R4, R5, R12, U1

Place them on the board, and route every connection between the parts on the board.

The schematic in the project is that of the whole design these parts come from. Only the parts named here are on this board. A pin that was connected only to a part that is not here has no net on this board.

When done, output PNG renders that show the result.
