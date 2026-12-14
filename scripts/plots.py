#!/usr/bin/env python3
"""KiCad's plots of a layout, for the grader. Runs inside the base image, where KiCad is: run_review.py starts it.

    python3 plots.py BOARD.kicad_pcb OUT_FOLDER REF [REF ...]

BOARD is the board to grade, REF the parts of the task. It writes into OUT_FOLDER one picture for each view
(01-all-copper.png, 02-front.png, ...) and a README.md that lists them, and prints one line: RESULT {...}.

Every picture shows the same area: the one the layout takes up on the board, which is the pads of the named parts
and every track and via, with 2 mm around it. KiCad's own Python module is asked for it.

The benchmark's graders were given plots made in the same way by a later KiCad on the machine itself. KiCad 10.0 moves
a plot fitted to the board to 0,0, so here the plot is made on the board's own page (--page-size-mode 0), where it
keeps the board's coordinates, and a mirrored plot is mirrored about the middle of that page instead of about x = 0.
The area cut out is the same. Checked against 30 recorded grades: 206 of 220 pictures came out as the same file, byte
for byte; in the other 14 (mirrored views, and a small area of one board) at most 0.13% of the pixels differ.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

BG = "#001023"            # KiCad's default canvas colour, behind plots that have no background of their own
LONG_SIDE = 3000          # pixels on the longer side of a plot
MAX_SCALE = 90            # and never more pixels per millimetre than this
MARGIN = 2.0              # millimetres around the layout


def layout_region(board: Path, refs: list):
    """The area a layout takes up on a board, in millimetres [x0, y0, x1, y1]: the pads of the named parts and every
    track and via, with a margin around it. None when there is nothing to measure."""
    import pcbnew
    b = pcbnew.LoadBoard(str(board))
    left, box = set(refs), None

    def add(bb):
        nonlocal box
        if box is None:
            box = bb
        else:
            box.Merge(bb)                                           # in place
    for f in b.GetFootprints():
        if f.GetReference() in left:
            left.discard(f.GetReference())
            for p in f.Pads():
                add(p.GetBoundingBox())
    for t in b.GetTracks():                                         # tracks and vias: on a task board they are all the layout's
        add(t.GetBoundingBox())
    if box is None:
        return None
    mm = pcbnew.ToMM
    return [round(mm(box.GetLeft()) - MARGIN, 2), round(mm(box.GetTop()) - MARGIN, 2),
            round(mm(box.GetRight()) + MARGIN, 2), round(mm(box.GetBottom()) + MARGIN, 2)]


def _top_blocks(board: Path):
    """Each top-level element of a .kicad_pcb as (kind, its lines). KiCad writes one element per line, tab-indented."""
    kind, block = None, []
    with open(board, errors="replace") as f:
        for line in f:
            if line.startswith("\t(") and not line.startswith("\t\t"):
                if kind:
                    yield kind, block
                kind = re.match(r"\t\(([A-Za-z_]+)", line).group(1) if re.match(r"\t\(([A-Za-z_]+)", line) else None
                block = [line]
            elif kind:
                block.append(line)
    if kind:
        yield kind, block


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip("\t"))


def board_facts(board: Path) -> dict:
    """What the plots need to know, read from the file's text: the copper layers and their names, which of them
    carry tracks or zones, and how many parts are on the back."""
    copper, names, used, back_parts = [], {}, set(), 0
    for kind, block in _top_blocks(board):
        if kind == "layers":
            for line in block:
                m = re.match(r'\s*\(\d+\s+"([^"]+\.Cu)"\s+\w+(?:\s+"([^"]+)")?', line)
                if m:
                    copper.append(m.group(1))
                    if m.group(2) and m.group(2) != m.group(1):
                        names[m.group(1)] = m.group(2)
        elif kind in ("segment", "arc"):
            for line in block:
                m = re.search(r'\(layer "([^"]+)"\)', line)
                if m:
                    used.add(m.group(1))
        elif kind == "zone":
            skip = None
            for line in block:
                if skip is not None:
                    if _indent(line) > skip:
                        continue
                    skip = None
                    if line.strip() == ")":
                        continue
                if line.strip().startswith("(filled_polygon"):
                    skip = _indent(line)
                    continue
                for m in re.finditer(r'"([^"]+\.Cu)"', line) if re.match(r"\s*\(layers? ", line) else []:
                    used.add(m.group(1))
        elif kind == "footprint":
            layer = ""
            for line in block[1:]:
                if _indent(line) == 2 and line.strip().startswith("(layer ") and not layer:
                    layer = line.strip()
            back_parts += 1 if '"B.Cu"' in layer else 0
    return {"copper": copper, "names": names, "used": sorted(used), "back_parts": back_parts}


def views_of(facts: dict) -> list:
    copper = facts["copper"] or ["F.Cu", "B.Cu"]
    inner = [c for c in copper if c not in ("F.Cu", "B.Cu")]
    stack = (["B.Cu"] if "B.Cu" in copper else []) + list(reversed(inner)) + ["F.Cu"]      # lowest first, front on top
    said = lambda c: c + (f" ({facts['names'][c]})" if facts["names"].get(c) else "")       # noqa: E731
    views = [{"name": "all-copper", "caption": "All copper layers, front on top, with silkscreen", "layers": stack + ["B.SilkS", "F.SilkS", "Edge.Cuts"]},
             {"name": "front", "caption": "Front: F.Cu, front silkscreen and courtyards", "layers": ["F.Cu", "F.SilkS", "F.CrtYd", "Edge.Cuts"]},
             {"name": "back", "caption": "Back: B.Cu, back silkscreen and courtyards, seen from the front (not mirrored)",
              "layers": ["B.Cu", "B.SilkS", "B.CrtYd", "Edge.Cuts"]}]
    if facts.get("back_parts"):
        views.append({"name": "back-mirrored", "caption": "Back, seen from behind: mirrored, so the text of parts on the back reads normally",
                      "layers": ["B.Cu", "B.SilkS", "B.CrtYd", "Edge.Cuts"], "mirror": True})
    for c in inner:
        if c in facts["used"]:
            views.append({"name": c.replace(".", "_"), "caption": f"{said(c)} with the front courtyards", "layers": [c, "F.CrtYd", "Edge.Cuts"]})
    views.append({"name": "parts", "caption": "Parts only: courtyards and silkscreen of both sides, no copper",
                  "layers": ["B.CrtYd", "F.CrtYd", "B.SilkS", "F.SilkS", "Edge.Cuts"]})
    return views


def svg(board: Path, layers: list, out: Path, mirror: bool = False) -> Path:
    """KiCad's plot of these layers stacked in this order (first lowest), on the board's own page."""
    cmd = ["kicad-cli", "pcb", "export", "svg", "-o", str(out), "-l", ",".join(layers), "--mode-single", "--page-size-mode", "0",
           "--exclude-drawing-sheet"] + (["--mirror"] if mirror else []) + [str(board)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600, cwd=str(board.parent))
    if r.returncode or not out.is_file():
        raise SystemExit(f"KiCad could not plot the board: {(r.stderr or r.stdout).strip()[-300:]}")
    return out


def viewbox(svg_file: Path):
    with open(svg_file, errors="replace") as f:
        head = f.read(3000)
    m = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', head)
    return [float(x) for x in m.groups()] if m else None


def rasterize(svg_file: Path, out: Path, px: int, region: list) -> Path:
    """SVG to PNG, cut to an area given in the plot's millimetres (x0, y0, x1, y1)."""
    text = svg_file.read_text(errors="replace")
    w, h = max(region[2] - region[0], 0.5), max(region[3] - region[1], 0.5)
    k = text.find("<svg")
    e = text.find(">", k)
    head = text[k:e]
    head = re.sub(r'viewBox="[^"]*"', f'viewBox="{region[0]:.4f} {region[1]:.4f} {w:.4f} {h:.4f}"', head)
    head = re.sub(r'\swidth="[^"]*"', f' width="{w:.4f}mm"', head, count=1)
    head = re.sub(r'\sheight="[^"]*"', f' height="{h:.4f}mm"', head, count=1)
    cut = svg_file.with_suffix(".cut.svg")
    cut.write_text(text[:k] + head + text[e:])
    r = subprocess.run(["rsvg-convert", "--unlimited", "-w", str(px), "-o", str(out), "-b", BG, str(cut)], capture_output=True, text=True, timeout=300)
    if r.returncode != 0 or not out.exists():
        raise SystemExit(f"could not turn the plot into a picture: {r.stderr.strip()[:300]}")
    return out


def main(argv) -> int:
    board, folder, refs = Path(argv[0]).resolve(), Path(argv[1]).resolve(), argv[2:]
    region = layout_region(board, refs)
    if not region:
        raise SystemExit("no area to plot: the board has none of the task's parts and no tracks")
    folder.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    lines = ["# KiCad's plots of this layout", "",
             "Made with `kicad-cli` from the board file in `project/`, and cut to the area the layout takes up on that board:",
             "the pads of its parts and every track and via, with 2 mm around it.", ""]
    made = []
    # Plot from a private copy: KiCad writes a .kicad_prl beside the board, and the board to review must not change.
    with tempfile.TemporaryDirectory(prefix="plots-") as tmp:
        copy = Path(tmp) / board.name
        shutil.copy2(board, copy)
        for extra in (".kicad_pro", ".kicad_dru"):
            if board.with_suffix(extra).is_file():
                shutil.copy2(board.with_suffix(extra), copy.with_suffix(extra))
        for number, view in enumerate(views_of(board_facts(board)), 1):
            plot = svg(copy, view["layers"], Path(tmp) / f"{view['name']}.svg", mirror=bool(view.get("mirror")))
            box = region
            if view.get("mirror"):                              # KiCad 10.0 mirrors about the middle of the page: x becomes width - x
                width = viewbox(plot)[2]
                box = [width - region[2], region[1], width - region[0], region[3]]
            w, h = max(box[2] - box[0], 0.5), max(box[3] - box[1], 0.5)
            scale = min(LONG_SIDE / max(w, h), MAX_SCALE)
            name = f"{number:02d}-{view['name']}.png"
            rasterize(plot, folder / name, px=max(300, round(w * scale)), region=box)
            with Image.open(folder / name) as im:
                lines.append(f"- `{name}`: {view['caption']} ({im.size[0]} x {im.size[1]} pixels, {im.size[0] / round(w, 2):.1f} pixels to the millimetre)")
            made.append(name)
    lines += ["", f"The area shown, in the board's own millimetres (x to the right, y downward): x from {region[0]:.2f} to {region[2]:.2f},",
              f"y from {region[1]:.2f} to {region[3]:.2f}. The top left corner of each picture is the point ({region[0]:.2f}, {region[1]:.2f})."]
    (folder / "README.md").write_text("\n".join(lines) + "\n")
    print("RESULT " + json.dumps({"region": region, "pictures": made}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
