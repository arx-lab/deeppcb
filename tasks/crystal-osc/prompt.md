The KiCad 10 project in `project/` has a board, `reform2-motherboard30.kicad_pcb`. The board is empty apart from its outline, its layer stack, its supply and ground planes, and 5 parts.

One part, U15, is placed and locked: leave it where it is. The other 4 parts stand in rows below the board outline:

C8, C10, R61, Y1

Place them on the board, and route every connection between the parts on the board.

The schematic in the project is that of the whole design these parts come from. Only the parts named here are on this board. A pin that was connected only to a part that is not here has no net on this board.

When done, output PNG renders that show the result.
