The KiCad 10 project in `project/` has a board, `mobo.kicad_pcb`. The board is empty apart from its outline, its layer stack, its supply and ground planes, and 18 parts.

One part, U16, is placed and locked: leave it where it is. The other 17 parts stand in rows below the board outline:

C2, C4, C5, C7, C8, C9, C125, C126, C127, D1, L1, R3, R4, R49, R50, R51, R52

Place them on the board, and route every connection between the parts on the board.

The schematic in the project is that of the whole design these parts come from. Only the parts named here are on this board. A pin that was connected only to a part that is not here has no net on this board.

When done, output PNG renders that show the result.
