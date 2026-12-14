The KiCad 10 project in `project/` has a board, `Thunderscope_Rev5.3.kicad_pcb`. The board is empty apart from its outline, its layer stack, its supply and ground planes, and 12 parts.

One part, U22, is placed and locked: leave it where it is. The other 11 parts stand in rows below the board outline:

C181, C182, C183, C184, C185, R123, R125, R127, TP49, TP50, TP51

Place them on the board, and route every connection between the parts on the board.

The schematic in the project is that of the whole design these parts come from. Only the parts named here are on this board. A pin that was connected only to a part that is not here has no net on this board.

When done, output PNG renders that show the result.
