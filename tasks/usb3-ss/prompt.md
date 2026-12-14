The KiCad 10 project in `project/` has a board, `jetson-nano-baseboard.kicad_pcb`. The board is empty apart from its outline, its layer stack, its supply and ground planes, and 17 parts.

One part, J11, is placed and locked: leave it where it is. The other 16 parts stand in rows below the board outline:

C48, C50, C53, C54, D6, D7, IC7, J15, R103, R104, R105, R106, R107, R108, R109, R110

Place them on the board, and route every connection between the parts on the board.

The schematic in the project is that of the whole design these parts come from. Only the parts named here are on this board. A pin that was connected only to a part that is not here has no net on this board.

When done, output PNG renders that show the result.
