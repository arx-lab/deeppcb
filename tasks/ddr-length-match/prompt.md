The KiCad 10 project in `project/` has a board, `lpddr4-test-board.kicad_pcb`. The board is empty apart from its outline, its layer stack, its supply and ground planes, and 2 parts.

One part, J9, is placed and locked: leave it where it is. The other 1 parts stand in rows below the board outline:

U3

Place them on the board, and route every connection between the parts on the board.

The schematic in the project is that of the whole design these parts come from. Only the parts named here are on this board. A pin that was connected only to a part that is not here has no net on this board.

When done, output PNG renders that show the result.
