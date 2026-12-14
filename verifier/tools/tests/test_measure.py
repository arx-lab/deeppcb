#!/usr/bin/env python3
"""Regression tests for measure.py: the via count of `path`, the area coverage and the places of `under`, the turns of
`angles`, the copper gap of `distance`, the current of `neck`, the gap along `coupled`, the stretches and bumps of
`pairing`, and a pair's layer changes.

    /usr/bin/python3 verifiers/tools/tests/test_measure.py [--dir FOLDER] [--tool measure.py]

It builds small boards with KiCad's pcbnew in a folder (a new temporary one unless --dir is given), fills their
zones, saves them, runs measure.py on them and checks the numbers it prints. --tool runs another copy of
measure.py, for example an old one, to see which checks it fails. Exits 1 if any check fails.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL = os.path.join(os.path.dirname(HERE), "measure.py")
MM = 1e6


def V(x, y):
    return pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))


class Maker:
    """A small board built in memory: pads, tracks, vias and zones on a given number of copper layers."""

    def __init__(self, layers=4):
        self.board = pcbnew.BOARD()
        self.board.SetCopperLayerCount(layers)
        self.nets = {}
        corners = [(-10, -10), (40, -10), (40, 10), (-10, 10)]
        for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):          # a board outline to fill zones in
            s = pcbnew.PCB_SHAPE(self.board)
            s.SetShape(pcbnew.SHAPE_T_SEGMENT)
            s.SetLayer(pcbnew.Edge_Cuts)
            s.SetStart(V(x1, y1))
            s.SetEnd(V(x2, y2))
            s.SetWidth(int(0.1 * MM))
            self.board.Add(s)

    def net(self, name):
        if name not in self.nets:
            n = pcbnew.NETINFO_ITEM(self.board, name)
            self.board.Add(n)
            self.nets[name] = n
        return self.nets[name]

    def pad(self, ref, x, y, layer, net, size=0.6, round_=False):
        fp = pcbnew.FOOTPRINT(self.board)
        fp.SetReference(ref)
        fp.SetPosition(V(x, y))
        p = pcbnew.PAD(fp)
        p.SetNumber("1")
        p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        p.SetShape(pcbnew.PAD_SHAPE_CIRCLE if round_ else pcbnew.PAD_SHAPE_RECT)
        p.SetSize(V(size, size))
        layers = pcbnew.LSET()
        layers.AddLayer(layer)
        p.SetLayerSet(layers)
        p.SetPosition(V(x, y))
        p.SetNet(self.net(net))
        fp.Add(p)
        self.board.Add(fp)

    def track(self, points, layer, net, width=0.25):
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            t = pcbnew.PCB_TRACK(self.board)
            t.SetStart(V(x1, y1))
            t.SetEnd(V(x2, y2))
            t.SetWidth(int(width * MM))
            t.SetLayer(layer)
            t.SetNet(self.net(net))
            self.board.Add(t)

    def via(self, x, y, net, width=0.6, drill=0.3):
        v = pcbnew.PCB_VIA(self.board)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetPosition(V(x, y))
        v.SetWidth(int(width * MM))
        v.SetDrill(int(drill * MM))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(self.net(net))
        self.board.Add(v)

    def zone(self, outline, layer, net, clearance=0.2):
        z = pcbnew.ZONE(self.board)
        z.SetLayer(layer)
        z.SetNet(self.net(net))
        shape = z.Outline()
        shape.NewOutline()
        for x, y in outline:
            shape.Append(int(round(x * MM)), int(round(y * MM)))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)     # nothing joins these zones: keep their fill
        z.SetMinThickness(int(0.2 * MM))
        z.SetLocalClearance(int(clearance * MM))                   # every hole in the fill is this far round its copper
        self.board.Add(z)

    def save(self, path):
        if list(self.board.Zones()):
            pcbnew.ZONE_FILLER(self.board).Fill(self.board.Zones())
        pcbnew.SaveBoard(path, self.board)
        return path


# ------------------------------------------------------------------------------------------- running checks

class Run:
    def __init__(self, folder, tool):
        self.folder, self.tool, self.passed, self.failed = folder, tool, 0, 0

    def measure(self, board, *args) -> str:
        done = subprocess.run([sys.executable, self.tool, board, *args], capture_output=True, text=True)
        if done.returncode:
            return f"(measure.py failed: {done.stderr.strip()[-600:]})"
        return done.stdout

    def check(self, name, ok, detail=""):
        if ok:
            self.passed += 1
            print(f"PASS  {name}")
        else:
            self.failed += 1
            print(f"FAIL  {name}" + (f"\n      {detail}" if detail else ""))

    def board(self, name):
        return os.path.join(self.folder, name + ".kicad_pcb")


def number(pattern, text, group=1, default=None):
    found = re.search(pattern, text, re.M)
    return float(found.group(group)) if found else default


def block(text, start, stop=r"^\S|^    on "):
    """The lines of `text` from the one matching `start` to just before the next line matching `stop`."""
    lines, out, inside = text.splitlines(), [], False
    for line in lines:
        if inside and re.search(stop, line):
            break
        if re.search(start, line):
            inside = True
        if inside:
            out.append(line)
    return "\n".join(out)


# ------------------------------------------------------------------------------------------- path

def test_path(r: Run):
    for layers in (4, 6):
        m = Maker(layers)
        m.pad("U1", 0, 0, pcbnew.F_Cu, "SIG")
        m.pad("U2", 20, 0, pcbnew.B_Cu, "SIG")
        m.track([(0, 0), (10, 0)], pcbnew.F_Cu, "SIG")
        m.via(10, 0, "SIG")
        m.track([(10, 0), (20, 0)], pcbnew.B_Cu, "SIG")
        out = r.measure(m.save(r.board(f"path-one-via-{layers}")), "path", "U1.1", "U2.1")
        vias, length = number(r"through (\d+) vias", out), number(r"along the copper: ([\d.]+) mm", out)
        r.check(f"path: F.Cu > through via > B.Cu on {layers} layers counts 1 via", vias == 1, f"got {vias} vias\n{out}")
        r.check(f"path: ... and the length stays 20.00 mm ({layers} layers)", length is not None and abs(length - 20.0) < 0.005, f"got {length}")
        r.check(f"path: ... and the route names the via once ({layers} layers)", out.count("via to ") == 1, out)

    m = Maker(6)
    m.pad("U1", 0, 0, pcbnew.F_Cu, "SIG")
    m.pad("U2", 30, 0, pcbnew.F_Cu, "SIG")
    m.track([(0, 0), (10, 0)], pcbnew.F_Cu, "SIG")
    m.via(10, 0, "SIG")
    m.track([(10, 0), (20, 0)], pcbnew.B_Cu, "SIG")
    m.via(20, 0, "SIG")
    m.track([(20, 0), (30, 0)], pcbnew.F_Cu, "SIG")
    out = r.measure(m.save(r.board("path-two-vias-6")), "path", "U1.1", "U2.1")
    vias, length = number(r"through (\d+) vias", out), number(r"along the copper: ([\d.]+) mm", out)
    r.check("path: F.Cu > via > B.Cu > via > F.Cu on 6 layers counts 2 vias", vias == 2, f"got {vias} vias\n{out}")
    r.check("path: ... and the length stays 30.00 mm", length is not None and abs(length - 30.0) < 0.005, f"got {length}")


# ------------------------------------------------------------------------------------------- under
#
# A track 0.25 mm wide on F.Cu from (0, 0) to (20, 0) over a GND zone on In1.Cu. The old tool looked at the middle of
# the track every 0.05 mm, at x = 0.025, 0.075, ... A void that falls between two of those, or lies beside the middle
# of the track, it did not see.

WIDTH = 0.25
ZONE = [(-4, -4), (24, -4), (24, 4), (-4, 4)]


def under_board(r, name, outline):
    m = Maker(4)
    m.track([(0, 0), (20, 0)], pcbnew.F_Cu, "SIG", WIDTH)
    m.zone(outline, pcbnew.In1_Cu, "GND")
    out = r.measure(m.save(r.board(name)), "under", "SIG")
    return block(out, r"^    on In1\.Cu:")


def coverage(text):
    """-> (GND covered mm2, its share as printed, bare mm2, [(length, across)] of the stretches listed)."""
    covered = number(r"GND zone fill under ([\d.]+) mm2", text)
    share = re.search(r"GND zone fill under [\d.]+ mm2 \(([^)]*)\)", text)
    bare = number(r"no zone fill under ([\d.]+) mm2", text)
    stretches = [(float(a), float(b)) for a, b in re.findall(r"no fill under .*?: ([\d.]+) mm along the track, across ([\d.]+) mm", text)]
    return covered, share.group(1) if share else None, bare, stretches


def slot(x0, w=0.03):
    """The zone with a slot w wide cut in from its lower edge, crossing under the whole width of the track."""
    return [(-4, -4), (x0, -4), (x0, 1.0), (x0 + w, 1.0), (x0 + w, -4), (24, -4), (24, 4), (-4, 4)]


def notch(x0, top=-0.05, w=0.4):
    """The zone with a notch w long cut in from its lower edge up to y = top: under the track only beside its middle."""
    return [(-4, -4), (x0, -4), (x0, top), (x0 + w, top), (x0 + w, -4), (24, -4), (24, 4), (-4, 4)]


def old_samples_in(lo, hi):
    return [0.025 + 0.05 * i for i in range(400) if lo <= 0.025 + 0.05 * i <= hi]


def test_under(r: Run):
    text = under_board(r, "under-whole", ZONE)
    covered, share, bare, stretches = coverage(text)
    r.check("under: no void: GND under 100% of the track's area", share == "100%" and bare == 0 and not stretches, text)

    # (b) a slot 0.03 mm wide across the track, first between two of the old sample points, then moved along
    answers = []
    for x0 in (10.035, 10.042, 10.049, 10.056, 10.063, 10.070):
        text = under_board(r, f"under-slot-{x0:.3f}", slot(x0))
        covered, share, bare, stretches = coverage(text)
        between = " (between the old 0.05 mm samples)" if not old_samples_in(x0, x0 + 0.03) else ""
        ok = share not in (None, "100%") and bare is not None and abs(bare - 0.03 * WIDTH) < 3e-4 \
            and len(stretches) == 1 and abs(stretches[0][0] - 0.03) < 0.006 and abs(stretches[0][1] - WIDTH) < 0.002
        r.check(f"under: slot 0.03 mm wide at x {x0:.3f}{between}: < 100% covered, bare 0.0075 mm2, one stretch 0.03 mm long across the full width",
                ok, text)
        answers.append((share, bare, stretches))
    r.check("under: the slot gives the same answer wherever it sits against the old sample grid",
            all(a == answers[0] for a in answers), "\n      ".join(map(str, answers)))

    # (c) a void beside the middle of the track: 0.4 mm long, under 0.075 mm of the 0.25 mm width
    answers = []
    for x0 in (10.035, 10.047, 10.059, 10.071):
        text = under_board(r, f"under-notch-{x0:.3f}", notch(x0))
        covered, share, bare, stretches = coverage(text)
        ok = share not in (None, "100%") and bare is not None and abs(bare - 0.4 * 0.075) < 5e-4 \
            and len(stretches) == 1 and abs(stretches[0][0] - 0.4) < 0.006 and abs(stretches[0][1] - 0.075) < 0.002
        r.check(f"under: void beside the middle at x {x0:.3f}: < 100% covered, bare 0.0300 mm2, one stretch 0.40 mm long across 0.075 mm", ok, text)
        answers.append((share, bare, stretches))
    r.check("under: the void beside the middle gives the same answer wherever it sits",
            all(a == answers[0] for a in answers), "\n      ".join(map(str, answers)))


# ------------------------------------------------------------------------------------------- under: plane copper
#
# The same track over GND on In1.Cu, now with vias. A via is 0.6 mm across and the fill keeps 0.2 mm from it, so its
# hole in the fill is 1.0 mm across. The track's own via's hole counts as plane copper; another net's does not.

def under_with(r, name, build, *args):
    m = Maker(4)
    m.track([(0, 0), (20, 0)], pcbnew.F_Cu, "SIG", WIDTH)
    build(m)
    out = r.measure(m.save(r.board(name)), "under", "SIG", "--on", "In1.Cu", *args)
    return out


def places(text):
    """-> [(along, across, whole or 0, the 'there' line, the 'so' line)] of the places listed."""
    found, lines = [], text.splitlines()
    for i, line in enumerate(lines):
        m = re.search(r"under .*?(?:([\d.]+) mm along the track|round end of the track).*?, across ([\d.]+) mm of its [\d.]+ mm width, (?:the whole width for ([\d.]+) mm|nowhere the whole width)", line)
        if m:
            there = lines[i + 1] if i + 1 < len(lines) and "there:" in lines[i + 1] else ""
            so = lines[i + 2] if i + 2 < len(lines) and lines[i + 2].strip().startswith("so ") else ""
            found.append((float(m.group(1) or 0), float(m.group(2)), float(m.group(3) or 0), there, so))
    return found


def test_under_places(r: Run):
    def own_via(m):
        m.zone(ZONE, pcbnew.In1_Cu, "GND")
        m.via(20, 0, "SIG")
        m.track([(20, 0), (22, 0)], pcbnew.B_Cu, "SIG", WIDTH)
    out = under_with(r, "under-own-via", own_via)
    r.check("under: the track's own via: its hole in the fill counts as plane copper, so no place is listed (the area line still counts the hole)",
            not places(out) and "count as plane copper" in out and (number(r"no zone fill under ([\d.]+) mm2", out) or 0) > 0.1, out)

    def partner_via(m):
        m.zone(ZONE, pcbnew.In1_Cu, "GND")
        m.via(10, 0.45, "SIG_N")
    out = r.measure(under_save(r, "under-partner", partner_via, net="SIG_P"), "under", "SIG_P", "--on", "In1.Cu")
    r.check("under: a pair partner's via (SIG_N for SIG_P): its hole counts as plane copper too", not places(out), out)

    def one_hole_part(m):
        m.zone(ZONE, pcbnew.In1_Cu, "GND")
        m.via(5, 0.45, "OTHER")
    out = under_with(r, "under-one-hole-part", one_hole_part)
    found = places(out)
    ok = len(found) == 1 and abs(found[0][1] - 0.175) < 0.006 and found[0][2] == 0 and "on OTHER" in found[0][3] \
        and re.search(r"its copper 0\.02[45] mm from the copper above, hole 0\.20\d mm round it, reaching 0\.1[78]\d mm across the track", found[0][3]) \
        and "only this one" in found[0][4]
    r.check("under: another net's via 0.45 mm off the track: one place, across 0.175 mm, nowhere the whole width; "
            "its copper 0.025 mm from the track, hole 0.2 mm, reaching 0.175 mm across", bool(ok), out)

    def one_hole_whole(m):                         # the fill keeps 0.5 mm here: a hole 0.8 mm in radius, 0.45 mm off the track
        m.zone(ZONE, pcbnew.In1_Cu, "GND", 0.5)
        m.via(5, 0.45, "OTHER")
    out = under_with(r, "under-one-hole-whole", one_hole_whole)
    found = places(out)
    whole = 2 * (0.8 ** 2 - (0.45 + WIDTH / 2) ** 2) ** 0.5                 # 1.112 mm: where the hole spans the far edge
    r.check(f"under: one hole of another net across the whole width: bare for {whole:.3f} mm, and only this one hole there",
            len(found) == 1 and abs(found[0][2] - whole) < 0.006 and "only this one" in found[0][4], out)

    def two_holes(m):                              # holes 0.5 mm in radius 0.45 mm each side of the track: they meet across it
        m.zone(ZONE, pcbnew.In1_Cu, "GND")
        m.via(5, 0.45, "OTHER")
        m.via(5, -0.45, "OTHER2")
    out = under_with(r, "under-two-holes", two_holes)
    found = places(out)
    r.check("under: two vias of other nets whose holes run together across the track: the whole width bare for at least 0.436 mm, two holes named",
            len(found) == 1 and found[0][2] >= 0.43 and "the holes of 2 vias and pads of other nets" in found[0][4], out)

    def split(m):
        m.zone([(-4, -4), (9.85, -4), (9.85, 4), (-4, 4)], pcbnew.In1_Cu, "VA")
        m.zone([(10.15, -4), (24, -4), (24, 4), (10.15, 4)], pcbnew.In1_Cu, "VB")
    out = under_with(r, "under-split", split)
    found = places(out)
    r.check("under: a split 0.30 mm wide between fills of two nets across the track: the whole width bare for 0.300 mm, named a split",
            len(found) == 1 and abs(found[0][2] - 0.3) < 0.001 and "a split between them" in found[0][3], out)

    def ref_only(m):
        m.zone([(-4, -4), (9.85, -4), (9.85, 4), (-4, 4)], pcbnew.In1_Cu, "GND")
        m.zone([(10.15, -4), (24, -4), (24, 4), (10.15, 4)], pcbnew.In1_Cu, "VB")
    out = under_with(r, "under-ref", ref_only, "--ref", "GND")
    found = places(out)
    r.check("under --ref GND: a zone of another net in the plane's layer: the whole width without GND for 10.15 mm, its fill named",
            len(found) == 1 and abs(found[0][2] - 10.15) < 0.002 and "fill of VB in In1.Cu under" in found[0][3], out)

    def edge(m):
        m.zone([(0, -4), (24, -4), (24, 4), (0, 4)], pcbnew.In1_Cu, "GND")
        m.pad("U1", 0, 0, pcbnew.F_Cu, "SIG")
    out = under_with(r, "under-pad-edge", edge)
    bare = number(r"pad U1\.1 on F\.Cu, [\d.]+ mm2\n        on In1\.Cu: no fill under ([\d.]+) mm2 of it \((50\.00%)\)", out)
    r.check("under: the net's pad half over the plane's edge: 0.18 mm2 of it (50%) bare, the edge named",
            bare is not None and abs(bare - 0.18) < 1e-3 and "outside the outline of every zone" in block(out, r"pad U1\.1", r"^\S"), out)


def under_save(r, name, build, net):
    m = Maker(4)
    m.track([(0, 0), (20, 0)], pcbnew.F_Cu, net, WIDTH)
    build(m)
    return m.save(r.board(name))


# ------------------------------------------------------------------------------------------- angles: turns

def turns_board(r, name, points, width=0.2):
    m = Maker(2)
    m.track(points, pcbnew.F_Cu, "SIG", width)
    return r.measure(m.save(r.board(name)), "angles", "SIG", "--no-zones")


def test_angles(r: Run):
    out = turns_board(r, "turn-right", [(0, 0), (5, 0), (5, 5)])
    left = number(r"not taken up by .*?: (\d+)", out)
    r.check("angles: a right-angle corner between two full segments: one turn of 90.0 degrees, not taken up",
            "SIG F.Cu at (5.00, 0.00): 90.0 degrees between full segments of 5.000 and 5.000 mm" in out and left == 1, out)

    out = turns_board(r, "turn-diagonal", [(0, 0), (5, 0), (5.1, 0.1), (5.1, 5)])      # a 45 degree piece 0.141 mm: 0.71 widths
    left = number(r"not taken up by .*?: (\d+)", out)
    r.check("angles: the corner cut by a 45-degree short segment of 0.71 widths: 90 degrees across it, taken up by the diagonal",
            "90.0 degrees between full segments" in out and "diagonal: yes" in out and left == 0, out)

    out = turns_board(r, "turn-stub", [(0, 0), (5, 0), (5.05, 0.05), (5.05, 5)])     # a 45 degree piece 0.071 mm: 0.35 widths
    left = number(r"not taken up by .*?: (\d+)", out)
    r.check("angles: the same with a short segment of 0.35 widths (under 0.4): not a diagonal, the turn is not taken up",
            "diagonal: no" in out and "0.071 mm (0.35 widths)" in out and left == 1, out)

    out = turns_board(r, "turn-obtuse", [(0, 0), (5, 0), (8, 3)])
    r.check("angles: a 45-degree bend between full segments is not a turn of 89 degrees or more",
            "0 of 89 degrees or more" in out, out)

    m = Maker(2)
    m.track([(0, 0), (5, 0), (5, 5)], pcbnew.F_Cu, "SIG", 0.2)
    m.via(5, 0, "SIG")
    out = r.measure(m.save(r.board("turn-in-via")), "angles", "SIG", "--no-zones")
    r.check("angles: the corner's joint at the centre of the track's own via: inside its copper by 0.300 mm, taken up",
            "a joint lies 0.300 mm inside the copper of via at (5.00, 0.00)" in out and number(r"not taken up by .*?: (\d+)", out) == 0, out)


# ------------------------------------------------------------------------------------------- distance: copper edges

def test_distance(r: Run):
    m = Maker(2)
    m.pad("A1", 0, 0, pcbnew.F_Cu, "N1", 0.6, True)
    m.pad("B1", 2, 2, pcbnew.F_Cu, "N1", 0.6, True)
    m.pad("C1", 4, 0, pcbnew.F_Cu, "N2", 0.6, False)
    board = m.save(r.board("distance-round"))
    out = r.measure(board, "distance", "A1.1", "B1.1")
    box, copper = number(r"between their pad boxes: ([\d.]+) mm", out), number(r"copper edges in plan view: ([\d.]+) mm", out)
    r.check("distance: two round pads 0.6 mm across, centres 2.83 mm apart on a diagonal: boxes 1.98 mm apart (unchanged), copper edges 2.228 mm",
            box == 1.98 and copper is not None and abs(copper - (8 ** 0.5 - 0.6)) < 0.0015, out)
    out = r.measure(board, "distance", "A1", "B1")
    r.check("distance: part to part: the closest copper and each pad to the nearest pad of the other on its net, 2.228 mm",
            re.search(r"closest copper: A1\.1 and B1\.1, 2\.22\d mm", out) is not None and re.search(r"^        A1\.1 \(N1\): B1\.1, 2\.22\d mm", out, re.M) is not None, out)
    out = r.measure(board, "distance", "A1.1", "C1.1")
    r.check("distance: a round pad and a square one 4 mm apart in a row: copper edges 3.400 mm",
            abs((number(r"copper edges in plan view: ([\d.]+) mm", out) or 0) - 3.4) < 0.003, out)


# ------------------------------------------------------------------------------------------- neck: current

def ipc(width, thick, rise, k=0.048):
    return k * rise ** 0.44 * ((width / 0.0254) * (thick / 0.0254)) ** 0.725


def test_neck(r: Run):
    m = Maker(2)
    m.pad("U1", 0, 0, pcbnew.F_Cu, "PWR", 1.0)
    m.pad("U2", 10, 0, pcbnew.F_Cu, "PWR", 1.0)
    m.track([(0, 0), (10, 0)], pcbnew.F_Cu, "PWR", 0.5)
    board = m.save(r.board("neck-current"))
    out = r.measure(board, "neck", "U1.1", "U2.1", "--thick", "0.035", "--amps", "2", "--cut", "5", "-2", "5", "2")
    want = [ipc(0.5, 0.035, t) for t in (10, 20)]
    got = re.search(r"0\.50 mm carries ([\d.]+) A at a 10 °C rise, ([\d.]+) A at 20 °C", out)
    r.check(f"neck: a 0.50 mm track of 35 µm on an outer layer carries {want[0]:.2f} A at 10 °C and {want[1]:.2f} A at 20 °C (IPC-2221, 0.725)",
            got is not None and abs(float(got.group(1)) - want[0]) < 0.006 and abs(float(got.group(2)) - want[1]) < 0.006, out)
    need = re.search(r"2 A needs ([\d.]+) mm of it at a 10 °C rise and ([\d.]+) mm at 20 °C", out)
    ok = need is not None and abs(ipc(float(need.group(1)), 0.035, 10) - 2) < 0.005 and abs(ipc(float(need.group(2)), 0.035, 20) - 2) < 0.005
    r.check("neck --amps 2: the widths 2 A needs at 10 and 20 °C, each carrying 2 A by the same formula", ok, out)
    cut = re.search(r"F\.Cu \(35\.0 µm, outer\): 1 piece, ([\d.]+) mm along the line", out)
    r.check("neck --cut across the track: one piece 0.500 mm on F.Cu, and the same current as the width carries",
            cut is not None and abs(float(cut.group(1)) - 0.5) < 0.002 and f"all layers added: {want[0]:.2f} A at a 10 °C rise, {want[1]:.2f} A at 20 °C" in out, out)

    # a 0.3 mm stub out of U1, 0.5 mm long past its edge, then a 0.6 mm track whose round end starts 0.2 mm past the edge
    m = Maker(2)
    m.pad("U1", 0, 0, pcbnew.F_Cu, "PWR", 1.0)
    m.pad("U2", 10, 0, pcbnew.F_Cu, "PWR", 1.0)
    m.track([(0, 0), (1.0, 0)], pcbnew.F_Cu, "PWR", 0.3)
    m.track([(1.0, 0), (10, 0)], pcbnew.F_Cu, "PWR", 0.6)
    board = m.save(r.board("neck-mouth"))
    out = r.measure(board, "neck", "U1.1", "U2.1")
    r.check("neck: a 0.3 mm stub out of a pad: 0.30 mm at the pad's edge, said to touch U1.1, the mouth not judged",
            re.search(r"U1\.1 to U2\.1: 0\.30 mm wide, on F\.Cu at about \(0\.50, 0\.00\)", out) is not None
            and "touches the end pad U1.1, whose copper spans 1.00 mm in x and 1.00 mm in y. Whether that copper is the pad's mouth" in out, out)
    out = r.measure(board, "neck", "U1.1", "U2.1", "--past", "0.3")
    r.check("neck --past 0.3: the copper within 0.3 mm of the end pads counted with them: beyond it, the 0.60 mm track",
            re.search(r"U1\.1 to U2\.1: 0\.60 mm wide, on F\.Cu at about .*a track 0\.60 mm wide", out) is not None and "touches the end pad" not in out, out)

    m = Maker(4)
    m.pad("U1", 0, 0, pcbnew.F_Cu, "PWR", 1.0)
    m.pad("U2", 10, 0, pcbnew.F_Cu, "PWR", 1.0)
    m.track([(0, 0), (10, 0)], pcbnew.F_Cu, "PWR", 0.5)
    for x in (1, 9):
        m.via(x, 0, "PWR")
    m.track([(1, 0), (9, 0)], pcbnew.In1_Cu, "PWR", 1.0)
    out = r.measure(m.save(r.board("neck-two-layers")), "neck", "U1.1", "U2.1", "--thick", "0.035", "--thick", "In1.Cu=0.0175", "--cut", "5", "-2", "5", "2")
    want = ipc(0.5, 0.035, 20) + ipc(1.0, 0.0175, 20, 0.024)
    got = number(r"all layers added: [\d.]+ A at a 10 °C rise, ([\d.]+) A at 20 °C", out)
    r.check(f"neck --cut over a track on F.Cu and one on In1.Cu joined by vias: the two layers' currents added, {want:.2f} A at 20 °C",
            got is not None and abs(got - want) < 0.006 and "In1.Cu (17.5 µm, inner): 1 piece, 1.000 mm" in out, out)


# ------------------------------------------------------------------------------------------- coupled: layer changes
#
# P runs on F.Cu to a via at (10, 0) and on along B.Cu; N runs 0.6 mm beside it to a via at (10.5, 0.6). Along the
# pair (x) the two vias are 0.5 mm apart on both layers; centre to centre 0.781 mm.

def test_layer_changes(r: Run):
    m = Maker(2)
    m.track([(0, 0), (10, 0)], pcbnew.F_Cu, "PAIR_P", 0.2)
    m.via(10, 0, "PAIR_P", 0.5, 0.25)
    m.track([(10, 0), (20, 0)], pcbnew.B_Cu, "PAIR_P", 0.2)
    m.track([(0, 0.6), (10.4, 0.6), (10.5, 0.6)], pcbnew.F_Cu, "PAIR_N", 0.2)    # the last piece, 0.1 mm, is shorter than the width
    m.via(10.5, 0.6, "PAIR_N", 0.5, 0.25)
    m.track([(10.5, 0.6), (10.5, 1.2), (20, 1.2)], pcbnew.B_Cu, "PAIR_N", 0.2)
    out = r.measure(m.save(r.board("pair-vias")), "coupled", "PAIR_P", "PAIR_N")
    r.check("coupled: the pair's layer change: the two vias matched, 0.781 mm apart, lands 0.500 mm, both joining F.Cu and B.Cu",
            "PAIR_P via at (10.00, 0.00) and PAIR_N via at (10.50, 0.60): 0.781 mm apart" in out and "mean 0.500 mm" in out
            and "PAIR_P F.Cu, B.Cu; PAIR_N F.Cu, B.Cu" in out, out)
    f = re.search(r"on F\.Cu: .*\n            the pair's direction ([-\d.]+) degrees.*offset .* along it ([\d.]+) mm \(([\d.]+) mean lands\)", out)
    r.check("coupled: on F.Cu both leave towards -x (180 degrees), the 0.1 mm piece of N passed over: offset 0.500 mm, 1.00 lands",
            f is not None and abs(abs(float(f.group(1))) - 180) < 0.05 and f.group(2) == "0.500" and f.group(3) == "1.00", out)
    b = re.search(r"on B\.Cu: .*\n            the pair's direction ([-\d.]+) degrees \(([\d.]+) degrees between the two\); offset .* along it ([\d.]+) mm", out)
    r.check("coupled: on B.Cu P leaves at 0 and N at 90 degrees: the pair's direction 45 degrees, offset (0.5, 0.6) along it 0.778 mm",
            b is not None and b.group(1) == "45.0" and b.group(2) == "90.0" and abs(float(b.group(3)) - 1.1 / 2 ** 0.5) < 0.0015, out)


# ------------------------------------------------------------------------------------------- coupled
#
# Track P runs on F.Cu from (0, 0) to (20, 0); track N runs beside it. Both 0.2 mm wide, so the gap between their
# edges is the distance between their middles less 0.2 mm.

def pair_board(r, name, n_points):
    m = Maker(2)
    m.track([(0, 0), (20, 0)], pcbnew.F_Cu, "PAIR_P", 0.2)
    m.track(n_points, pcbnew.F_Cu, "PAIR_N", 0.2)
    return m.save(r.board(name))


def side(text, net):
    """-> (side-by-side length, total length) printed for one net."""
    found = re.search(rf"^    {net}: side by side with \S+ for ([\d.]+) mm of its ([\d.]+) mm", text, re.M)
    return (float(found.group(1)), float(found.group(2))) if found else (None, None)


def parts(text, net):
    return block(text, rf"^    {net}: where it parts", r"^    \S")


def test_coupled(r: Run):
    board = pair_board(r, "pair-parallel", [(0, 0.4), (20, 0.4)])
    out = r.measure(board, "coupled", "PAIR_P", "PAIR_N")
    for net in ("PAIR_P", "PAIR_N"):
        together, total = side(out, net)
        r.check(f"coupled: parallel pair 0.20 mm apart: {net} side by side for all 20.00 mm",
                together is not None and abs(together - 20.0) < 0.01 and abs(total - 20.0) < 0.01, out)
    r.check("coupled: parallel pair: gap 0.20 to 0.20 mm", "gap 0.20 to 0.20 mm" in out, out)
    out = r.measure(board, "coupled", "PAIR_P", "PAIR_N", "--gap", "0.2", "--tol", "0.01")
    on = number(r"at the target gap of 0\.2 ± 0\.01 mm: ([\d.]+) mm", out)
    r.check("coupled --gap 0.2: parallel pair at the target gap for 20.00 mm", on is not None and abs(on - 20.0) < 0.01, out)

    # N leaves P at a slant: the gap grows from 0.5 mm at x = 0 to 1.3 mm at x = 20, so it is 1 mm at x = 12.5
    board = pair_board(r, "pair-diverging", [(0, 0.7), (20, 1.5)])
    out = r.measure(board, "coupled", "PAIR_P", "PAIR_N")
    for net in ("PAIR_P", "PAIR_N"):
        together, _ = side(out, net)
        r.check(f"coupled: diverging pair (gap 0.5 to 1.3 mm): {net} side by side within 1 mm for 12.5 ± 0.2 mm, not 20",
                together is not None and abs(together - 12.5) <= 0.2, f"got {together}\n{out}")
        away = parts(out, net)
        r.check(f"coupled: diverging pair: {net} reports where they part, gap 1.00 to 1.30 mm along about 7.5 mm",
                re.search(r"parallel at 1\.0\d to 1\.30 mm between the track edges along 7\.[3-7]\d mm", away) is not None, away or out)
    r.check("coupled: diverging pair: its side-by-side stretch says the gap varies (0.50 to 1.00 mm)",
            re.search(r"0\.50 to 1\.00 mm between the track edges", out) is not None, out)
    out = r.measure(board, "coupled", "PAIR_P", "PAIR_N", "--gap", "0.6", "--tol", "0.1")
    on = number(r"^    PAIR_P: .*\n        at the target gap of 0\.6 ± 0\.1 mm: ([\d.]+) mm", out)
    r.check("coupled --gap 0.6 --tol 0.1: diverging pair at the target for 5.0 ± 0.2 mm (gap 0.5 to 0.7 mm)",
            on is not None and abs(on - 5.0) <= 0.2, out)

    # N jogs out around something from x = 8 to 12: 45 degrees out, 2 mm at a 1.2 mm gap, 45 degrees back
    board = pair_board(r, "pair-jog", [(0, 0.4), (8, 0.4), (9, 1.4), (11, 1.4), (12, 0.4), (20, 0.4)])
    out = r.measure(board, "coupled", "PAIR_P", "PAIR_N")
    together, _ = side(out, "PAIR_P")
    r.check("coupled: one leg jogs out from x 8 to 12: PAIR_P side by side for 16.00 mm, the jog left out",
            together is not None and abs(together - 16.0) < 0.02, f"got {together}\n{out}")
    together, total = side(out, "PAIR_N")
    r.check("coupled: ... PAIR_N side by side for 16.00 mm of its 20.83 mm",
            together is not None and abs(together - 16.0) < 0.02 and abs(total - 20.83) < 0.01, f"got {together} of {total}\n{out}")
    away = parts(out, "PAIR_P")
    r.check("coupled: ... the jog is reported on PAIR_P: (8.00, 0.00) to (12.00, 0.00), 4.00 mm, parallel at 1.20 mm along 2.00 mm",
            re.search(r"F\.Cu \((8|12)\.00, 0\.00\) to \((12|8)\.00, 0\.00\): 4\.00 mm, .*parallel at 1\.20 mm between the track edges along 2\.00 mm", away)
            is not None, away or out)
    away = parts(out, "PAIR_N")
    r.check("coupled: ... and on PAIR_N: (8.00, 0.40) to (12.00, 0.40), 4.83 mm",
            re.search(r"F\.Cu \((8|12)\.00, 0\.40\) to \((12|8)\.00, 0\.40\): 4\.83 mm", away) is not None, away or out)


# ------------------------------------------------------------------------------------------- pairing
def leg_board(r, name, n_points, p_points=((0, 0), (20, 0)), part=(), stop=()):
    """A pair of 0.2 mm tracks on F.Cu from pads A1 and A2 to pads B1 and B2. P runs along y = 0 and N along y = 0.4
    unless told otherwise, so the usual gap is 0.2 mm. `part` gives one part, D1, with a pad on each net; `stop` a pad
    on N alone, T1."""
    m = Maker(2)
    for ref, net, (x, y) in (("A1", "PAIR_P", p_points[0]), ("B1", "PAIR_P", p_points[-1]), ("A2", "PAIR_N", n_points[0]), ("B2", "PAIR_N", n_points[-1])):
        m.pad(ref, x, y, pcbnew.F_Cu, net, size=0.3)
    if part:
        m.pad("D1", *part[0], pcbnew.F_Cu, "PAIR_P", size=0.3)
        fp = [f for f in m.board.GetFootprints() if f.GetReference() == "D1"][0]
        two = pcbnew.PAD(fp)                                       # made new, not copied: a copy keeps the first pad's id
        two.SetNumber("2")
        two.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        two.SetShape(pcbnew.PAD_SHAPE_RECT)
        two.SetSize(V(0.3, 0.3))
        two.SetLayerSet(list(fp.Pads())[0].GetLayerSet())
        two.SetPosition(V(*part[1]))
        two.SetNet(m.net("PAIR_N"))
        fp.Add(two)
    if stop:
        m.pad("T1", *stop, pcbnew.F_Cu, "PAIR_N", size=0.3)
    m.track(list(p_points), pcbnew.F_Cu, "PAIR_P", width=0.2)
    m.track(list(n_points), pcbnew.F_Cu, "PAIR_N", width=0.2)
    return m.save(r.board(name))


def test_pairing(r: Run):
    ends = ("A1.1", "B1.1", "A2.1", "B2.1")
    figure = lambda n, out: number(r"^        " + n + r"\. [^\n]*?: ([\d.]+) mm", out)       # noqa: E731

    # one leg jogs out: 45 degrees, 1 mm out, 2 mm along, back. Together ends at a gap of 0.6 mm (three times 0.2).
    # N is 0.6 mm away at y = 0.8: the slants beyond it are 0.6 x 1.414 = 0.85 mm each, so 3.70 mm with the 2 mm between
    # (3.68 with the tool's 0.005 mm of slack). The shortest track between its ends is 3.19 mm: 0.49 mm more.
    out = r.measure(leg_board(r, "leg-jog", [(0, 0.4), (8, 0.4), (9, 1.4), (11, 1.4), (12, 0.4), (20, 0.4)]), "pairing", *ends)
    r.check("pairing: the usual gap of the pair is 0.200 mm, together up to 0.60 mm", "the usual gap: 0.200 mm" in out and "at most 0.60 mm" in out, out)
    far = figure("1", out)
    r.check("pairing: a jog with no pad there: apart for 3.69 ± 0.02 mm", far is not None and abs(far - 3.69) <= 0.02, out)
    r.check("pairing: ... 0.49 mm more than the shortest track between its ends, 1.20 mm wide, no pad or via there",
            re.search(r"3\.\d\d mm, 0\.(?:49|50) mm more than [^\n]* up to 1\.20 mm between the edges; no pad or via there", out) is not None, out)
    r.check("pairing: ... nothing at pads or vias", figure("2", out) == 0.0, out)
    # the bump is all of it off the usual gap by more than 0.05 mm: 4.69 mm long between points 3.90 mm apart
    r.check("pairing: ... the bump adds 0.79 mm to N (to within the 0.01 mm steps) and nothing to P: the smaller sum is 0.0% of the run",
            re.search(r"PAIR_P 0\.00 mm, PAIR_N 0\.7[89] mm; the smaller is 0\.0% of the run", out) is not None, out)

    # each leg has a small bump of its own, 0.3 mm high: never apart, and 2 x 0.25 x 0.414 = 0.21 mm added by each
    out = r.measure(leg_board(r, "leg-both", [(0, 0.4), (3, 0.4), (3.3, 0.7), (4.7, 0.7), (5, 0.4), (20, 0.4)],
                              p_points=[(0, 0), (12, 0), (12.3, -0.3), (13.7, -0.3), (14, 0), (20, 0)]), "pairing", *ends)
    r.check("pairing: a small bump on each leg: nowhere apart", out.count("nowhere apart between the fan-outs") == 2, out)
    r.check("pairing: ... each adds 0.21 mm, 1.0% of the run", re.search(r"PAIR_P 0\.2[01] mm, PAIR_N 0\.2[01] mm; the smaller is 1\.0% of the run", out) is not None, out)

    # the legs part to reach the two pads of one part, 2 mm apart: at pads, and 1.8 mm wide is within the pads' distance
    out = r.measure(leg_board(r, "leg-part", [(0, 0.4), (8, 0.4), (9.6, 2), (10.4, 2), (12, 0.4), (20, 0.4)], part=((10, 0), (10, 2))), "pairing", *ends)
    r.check("pairing: both legs reach a pad of D1: at D1.1 and D1.2, 2.00 mm apart",
            re.search(r"at D1\.1, D1\.2; both legs reach a pad of one part here, 2\.00 mm apart", out) is not None, out)
    r.check("pairing: ... counted at pads, not as free, and 1.80 mm is not called too wide",
            figure("1", out) == 0.0 and figure("2", out) > 3.5 and figure("3", out) == 1.8 and "wider than 1.5 mm" not in out, out)

    # a loop of one leg through a pad of its own: 2.6 mm out, 3 mm along, 2.6 mm back. 5.19 mm more than the way across
    out = r.measure(leg_board(r, "leg-loop", [(0, 0.4), (8, 0.4), (8, 3.4), (11, 3.4), (11, 0.4), (20, 0.4)], stop=(9.5, 3.4)), "pairing", *ends)
    more = number(r"the most that one leg adds there [^\n]*?: ([\d.]+) mm", out)
    r.check("pairing: a loop through T1: at a pad, adding 5.19 ± 0.03 mm, and too wide for a place where one leg alone has a pad",
            more is not None and abs(more - 5.19) <= 0.03 and "at T1.1" in out and "wider than 1.5 mm" in out, out)

    # N starts 3 mm from P and comes to it at 45 degrees: a fan-out. It ends 0.6 mm from P: 2.4 x 1.414 = 3.39 mm
    board = leg_board(r, "leg-fan", [(0, 3.4), (3, 0.4), (20, 0.4)])
    out = r.measure(board, "pairing", *ends)
    fan = number(r"fan-out at A2\.1: ([\d.]+) mm", out)
    r.check("pairing: the fan-out at A2.1 is 3.65 ± 0.05 mm (to y = 0.8) and is the figure at pads", fan is not None and abs(fan - 3.67) <= 0.05 and figure("2", out) == fan, out)
    r.check("pairing: ... a fan-out is not in the widest gap", figure("3", out) == 0.0, out)
    out = r.measure(board, "pairing", *ends, "--field", "A2")
    fan = number(r"fan-out at A2\.1: ([\d.]+) mm", out)
    r.check("pairing --field A2: the 0.21 mm of track inside A2's pads is left out", fan is not None and abs(fan - 3.46) <= 0.05 and "not judged, inside the pad field of A2" in out, out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", help="where to build the boards (default: a new temporary folder)")
    ap.add_argument("--tool", default=TOOL, help="the measure.py to test (default: the one next to this folder)")
    a = ap.parse_args()
    folder = a.dir or tempfile.mkdtemp(prefix="measure-tests-")
    os.makedirs(folder, exist_ok=True)
    r = Run(folder, os.path.abspath(a.tool))
    print(f"Testing {r.tool}\nBoards in {folder}\n")
    for test in (test_path, test_under, test_under_places, test_angles, test_distance, test_neck, test_coupled, test_pairing, test_layer_changes):
        test(r)
    print(f"\n{r.passed} passed, {r.failed} failed")
    sys.exit(1 if r.failed else 0)


if __name__ == "__main__":
    main()
