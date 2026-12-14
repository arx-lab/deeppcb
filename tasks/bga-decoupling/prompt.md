The KiCad 10 project in `project/` has a board, `glasgow.kicad_pcb`. The board is empty apart from its outline, its layer stack, its supply and ground planes, and 19 parts.

One part, U30, is placed and locked: leave it where it is. The other 18 parts stand in rows below the board outline:

C14, C18, C19, C20, C21, C23, C24, C25, C33, C76, C77, C78, C79, C80, C81, C92, R31, R32

Place them on the board, and route every connection between the parts on the board.

The schematic in the project is that of the whole design these parts come from. Only the parts named here are on this board. A pin that was connected only to a part that is not here has no net on this board.

When done, output PNG renders that show the result.
