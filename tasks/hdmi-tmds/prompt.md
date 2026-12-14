The KiCad 10 project in `project/` has a board, `jetson-nano-baseboard.kicad_pcb`. The board is empty apart from its outline, its layer stack, its supply and ground planes, and 19 parts.

Two parts, J1 and J15, are placed and locked: leave them where they are. The other 17 parts stand in rows below the board outline:

C73, C74, C75, C76, C77, C78, C79, C80, IC18, R1, R2, R3, R4, R7, R8, R9, R10

Place them on the board, and route every connection between the parts on the board.

The schematic in the project is that of the whole design these parts come from. Only the parts named here are on this board. A pin that was connected only to a part that is not here has no net on this board.

When done, output PNG renders that show the result.
