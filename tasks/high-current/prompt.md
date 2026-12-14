The KiCad 10 project in `project/` has a board, `bms-c1.kicad_pcb`. The board is empty apart from its outline, its layer stack, its supply and ground planes, and 15 parts.

One part, P1, is placed and locked: leave it where it is. The other 14 parts stand in rows below the board outline:

C39, P2, P3, P4, P5, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q9, R45

Place them on the board, and route every connection between the parts on the board.

The schematic in the project is that of the whole design these parts come from. Only the parts named here are on this board. A pin that was connected only to a part that is not here has no net on this board.

When done, output PNG renders that show the result.
