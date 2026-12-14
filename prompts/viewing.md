
## Viewing the board

You can look at pictures of the board. Make a PNG file, then open it with your file-reading tool: it is shown
to you as a picture.

One picture for each copper layer, with the board outline on each. Use your board's file name and list the
copper layers it has:

    kicad-cli pcb export svg --mode-multi --layers F.Cu,B.Cu --common-layers Edge.Cuts \
        --page-size-mode 2 --exclude-drawing-sheet -o layers/ BOARD.kicad_pcb
    for f in layers/*.svg; do rsvg-convert -h 1500 -b white "$f" -o "${f%.svg}.png"; done

For several layers in one picture, use `--mode-single` and give a file name: `-o all.svg`. In this mode there
is no `--common-layers`: put every layer you want in `--layers`.

For a closer look at one area, make a larger picture and cut the area out of it. The picture covers the board
from edge to edge. The four numbers are pixels in the larger picture: left, top, right, bottom.

    rsvg-convert -h 6000 -b white layers/BOARD-F_Cu.svg -o big.png
    python3 -c "from PIL import Image; Image.open('big.png').crop((1000, 2000, 2500, 3200)).save('area.png')"
