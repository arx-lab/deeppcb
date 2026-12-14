The KiCad 10 project in `project/` has a board, `hackrf-one.kicad_pcb`. The board is empty apart from its outline, its layer stack, its supply and ground planes, and 18 parts.

One part, P4, is placed and locked: leave it where it is. The other 17 parts stand in rows below the board outline:

C43, C44, C48, C61, C64, C99, C102, D1, L6, L7, L13, T3, U9, U11, U12, U14, U17

Place them on the board, and route every connection between the parts on the board.

The schematic in the project is that of the whole design these parts come from. Only the parts named here are on this board. A pin that was connected only to a part that is not here has no net on this board.

When done, output PNG renders that show the result.
