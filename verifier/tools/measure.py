#!/usr/bin/env python3
"""measure.py: exact numbers from a KiCad board, for reviewing placement and routing.

    python3 measure.py BOARD.kicad_pcb COMMAND [arguments]
    python3 measure.py BOARD.kicad_pcb COMMAND --help

It reads the board with KiCad's own Python module (pcbnew). It never saves the board. Positions and lengths
are in millimetres, in the board's own coordinates as the KiCad board editor shows them: x to the right,
y downward. Angles are in degrees.

    parts REF...             each part: what it is, where it is, the net on every pad, the zone under every pad
    nets REF...              the nets on those parts: their pads here and elsewhere, and their routed length
    lengths NET...           routed track length of nets, by layer, with vias and pads (NET may be a pattern: CAN*)
    distance A B...          between parts or pads (REF or REF.PAD): centre to centre, and the gap between them
    path REF.PAD REF.PAD     the routed length along tracks and vias from one pad to another on the same net
    neck REF.PAD REF.PAD     the narrowest place of the copper (tracks and zone fills) between two pads of one net
    coupled NET_A NET_B      how much of two nets runs side by side on the same layer, how far apart, and where they part
    pairing P1 P2 N1 N2      a pair from part to part, each leg given by its two end pads: where the legs run together, every
                             stretch where they are apart, and the length that bumps add to each leg
    angles [NET...]          direction of every track segment, every bend, and the corners of zone outlines
    under NET...             what zone fill lies on the other copper layers under the tracks of a net, by area
    zones                    every zone: net, layers, extent, filled area
    extent REF...            the area these parts take, and the area all tracks and zones take
    joined REF...            for every net on these parts: which of its pads the copper joins, and which it does not
    drc REF...               KiCad's own rule check, sorted into what concerns these parts and what does not
"""
import argparse
import fnmatch
import heapq
import json
import math
import os
import re
import subprocess
import sys
import tempfile

import pcbnew

EPS = 1e-4                                   # mm: two points closer than this are one point
OCTO = 0.5                                   # degrees: a direction this close to a multiple of 45 counts as one


def mm(value) -> float:
    return value / 1e6


def pt(v) -> tuple:
    return (v.x / 1e6, v.y / 1e6)


def vec(p):
    return pcbnew.VECTOR2I(int(round(p[0] * 1e6)), int(round(p[1] * 1e6)))


def show(p) -> str:
    return f"({p[0]:.2f}, {p[1]:.2f})"


def dist(a, b) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def key(p) -> tuple:
    return (round(p[0] / EPS), round(p[1] / EPS))


def direction(a, b) -> float:
    """Direction of the line a-b, 0 to 180: 0 is horizontal, 90 vertical."""
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 180.0


def off_octolinear(angle: float) -> float:
    return abs((angle + 22.5) % 45.0 - 22.5)


def turn(a, b, c) -> float:
    """How far a line a-b-c turns at b: 0 is straight on, 90 a right angle, 180 back on itself."""
    one = math.atan2(b[1] - a[1], b[0] - a[0])
    two = math.atan2(c[1] - b[1], c[0] - b[0])
    return abs((math.degrees(two - one) + 180.0) % 360.0 - 180.0)


def box_of(points) -> tuple:
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return (min(xs), min(ys), max(xs), max(ys))


def box_join(boxes) -> tuple:
    boxes = [b for b in boxes if b]
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def box_gap(a, b) -> float:
    dx = max(0.0, a[0] - b[2], b[0] - a[2])
    dy = max(0.0, a[1] - b[3], b[1] - a[3])
    return math.hypot(dx, dy)


def show_box(b) -> str:
    return f"x {b[0]:.2f} to {b[2]:.2f}, y {b[1]:.2f} to {b[3]:.2f} ({b[2] - b[0]:.2f} x {b[3] - b[1]:.2f})"


def kicad_box(b) -> tuple:
    return (mm(b.GetX()), mm(b.GetY()), mm(b.GetX() + b.GetWidth()), mm(b.GetY() + b.GetHeight()))


def arc_points(start, mid, end, step=0.1) -> list:
    """Points along the arc through three points, close enough together to measure with."""
    ax, ay, bx, by, cx, cy = *start, *mid, *end
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return [start, end]
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    radius = math.hypot(ax - ux, ay - uy)
    a0, a1, a2 = (math.atan2(p[1] - uy, p[0] - ux) for p in (start, mid, end))
    sweep = (a2 - a0) % (2 * math.pi)
    if (a1 - a0) % (2 * math.pi) > sweep:                         # the middle point is on the other way round
        sweep -= 2 * math.pi
    count = max(2, int(abs(sweep) * radius / step) + 1)
    return [(ux + radius * math.cos(a0 + sweep * i / count), uy + radius * math.sin(a0 + sweep * i / count)) for i in range(count + 1)]


class Board:
    def __init__(self, path: str):
        if not os.path.isfile(path):
            sys.exit(f"no such board file: {path}")
        self.path = path
        self.board = pcbnew.LoadBoard(path)
        self.items = list(self.board.GetTracks())        # kept for the whole run: an item from a list let go turns stale
        self.zones = list(self.board.Zones())
        self.copper = list(self.board.GetEnabledLayers().CuStack())
        self.parts = {f.GetReference(): f for f in self.board.GetFootprints()}
        self.pads = [(ref, pad) for ref, f in self.parts.items() for pad in f.Pads()]
        # A part can have several pads with one number: a tab and its leg, the pieces of a thermal pad. Each is a pad
        # of its own, told apart by where it is. Pads with one number all have to be joined by copper like any others.
        self.numbered, self.label, self.ref_of, self.number_of = {}, {}, {}, {}
        for ref, pad in self.pads:
            self.numbered.setdefault((ref, pad.GetNumber()), []).append(pad)
        for (ref, number), same in self.numbered.items():
            for index, pad in enumerate(same, 1):
                uid, p = self.uid(pad), pt(pad.GetPosition())
                self.label[uid] = f"{ref}.{number}" if len(same) == 1 else f"{ref}.{number} [{index} of {len(same)} at x {p[0]:.2f} y {p[1]:.2f}]"
                self.ref_of[uid], self.number_of[uid] = ref, (ref, number)
        self.segments, self.vias = [], []
        for item in self.items:
            kind = item.GetClass()
            if kind == "PCB_VIA":
                self.vias.append({"net": item.GetNetname(), "at": pt(item.GetPosition()), "item": item,
                                  "layers": [self.layer(l) for l in self.copper if item.IsOnLayer(l)]})
            elif kind in ("PCB_TRACK", "PCB_ARC"):
                a, b = pt(item.GetStart()), pt(item.GetEnd())
                seg = {"net": item.GetNetname(), "layer": self.layer(item.GetLayer()), "a": a, "b": b,
                       "width": mm(item.GetWidth()), "length": mm(item.GetLength()), "arc": kind == "PCB_ARC",
                       "item": item, "layer_id": item.GetLayer()}
                seg["line"] = arc_points(a, pt(item.GetMid()), b) if seg["arc"] else [a, b]
                self.segments.append(seg)
        self.filled_here = False

    def layer(self, number) -> str:
        return self.board.GetLayerName(number)

    # ---- parts and pads
    def part(self, ref: str):
        if ref not in self.parts:
            near = [r for r in self.parts if r.lower() == ref.lower()]
            sys.exit(f"no part {ref} on this board" + (f" (did you mean {near[0]}?)" if near else ""))
        return self.parts[ref]

    def pad(self, name: str):
        ref, _, number = name.partition(".")
        found = [p for p in self.part(ref).Pads() if p.GetNumber() == number]
        if not found:
            sys.exit(f"{ref} has no pad {number}. Its pads: {', '.join(p.GetNumber() for p in self.part(ref).Pads())}")
        return found[0]

    @staticmethod
    def uid(pad) -> str:
        return pad.m_Uuid.AsString()

    def pads_named(self, name: str) -> list:
        """Every pad a name stands for: one, or several where a part has pads with one number."""
        self.pad(name)
        ref, _, number = name.partition(".")
        return self.numbered[(ref, number)]

    def pad_layers(self, pad) -> list:
        return [self.layer(l) for l in self.copper if pad.IsOnLayer(l)]

    def body(self, ref: str) -> tuple:
        """The box around a part's pads and courtyard."""
        f = self.part(ref)
        boxes = [kicad_box(p.GetBoundingBox()) for p in f.Pads()]
        for side in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            try:
                yard = f.GetCourtyard(side)
                if yard.OutlineCount():
                    boxes.append(kicad_box(yard.BBox()))
            except Exception:
                pass
        if not boxes:
            p = pt(f.GetPosition())
            boxes = [(p[0], p[1], p[0], p[1])]
        return box_join(boxes)

    def named(self, name: str) -> dict:
        """A part (REF) or a pad (REF.PAD) as a thing with a centre and a box."""
        if "." in name:
            pad = self.pad(name)
            return {"name": name, "pad": pad, "centre": pt(pad.GetPosition()), "box": kicad_box(pad.GetBoundingBox())}
        box = self.body(name)
        return {"name": name, "pad": None, "centre": ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2), "box": box}

    # ---- nets
    def net_names(self) -> list:
        names = {pad.GetNetname() for _, pad in self.pads} | {s["net"] for s in self.segments} | {v["net"] for v in self.vias}
        names |= {z.GetNetname() for z in self.zones}
        return sorted(n for n in names if n)

    def nets(self, patterns: list) -> list:
        names, found = self.net_names(), []
        for pattern in patterns:
            hits = [n for n in names if fnmatch.fnmatchcase(n, pattern)] or [n for n in names if n.lower() == pattern.lower()]
            if not hits:
                sys.exit(f"no net matches {pattern}. `nets REF...` lists the nets on a part.")
            found += [n for n in hits if n not in found]
        return found

    def routed(self, net: str) -> dict:
        segs = [s for s in self.segments if s["net"] == net]
        by_layer = {}
        for s in segs:
            by_layer[s["layer"]] = by_layer.get(s["layer"], 0.0) + s["length"]
        return {"segments": segs, "total": sum(by_layer.values()), "by_layer": by_layer,
                "vias": [v for v in self.vias if v["net"] == net]}

    def show_routed(self, net: str) -> str:
        r = self.routed(net)
        if not r["segments"]:
            return "no tracks"
        layers = ", ".join(f"{name} {length:.2f}" for name, length in sorted(r["by_layer"].items()))
        return f"{r['total']:.2f} mm of track in {len(r['segments'])} segments ({layers}), {len(r['vias'])} vias"

    # ---- zones
    def fill(self):
        """Zone fills are needed to say what copper is where. A board saved unfilled is filled in memory only."""
        if any(not z.GetIsRuleArea() and not z.IsFilled() for z in self.zones) and not self.filled_here:
            pcbnew.ZONE_FILLER(self.board).Fill(self.board.Zones())
            self.filled_here = True
            print("(Some zones were saved without their fill. They were filled in memory for this answer; the file is unchanged.)")

    def zone_name(self, zone) -> str:
        return f"'{zone.GetZoneName()}'" if zone.GetZoneName() else "(no name)"

    def copper_at(self, point, layer_name: str) -> list:
        """The nets of the zone fills that cover a point on a layer."""
        v, found = vec(point), []
        for zone in self.zones:
            if zone.GetIsRuleArea():
                continue
            for number in self.copper:
                if self.layer(number) == layer_name and zone.IsOnLayer(number) and zone.HitTestFilledArea(number, v, 0):
                    found.append(zone.GetNetname() or "(no net)")
        return found


# ------------------------------------------------------------------------------------------- the commands

def cmd_parts(B: Board, a):
    B.fill()
    for ref in a.refs:
        f = B.part(ref)
        fields = {}
        try:
            fields = {x.GetName(): x.GetText() for x in f.GetFields()}
        except Exception:
            pass
        side = "back" if f.IsFlipped() else "front"
        print(f"{ref}: {f.GetValue()}  |  footprint {f.GetFPID().GetUniStringLibItemName()}  |  on the {side}  |  "
              f"at {show(pt(f.GetPosition()))}, turned {f.GetOrientationDegrees():g} degrees")
        extra = [f"{k}: {v}" for k, v in fields.items() if v and k not in ("Reference", "Value", "Footprint", "Datasheet", "KiLib_Generator")]
        if extra:
            print("    " + "  |  ".join(extra))
        print(f"    body (pads and courtyard): {show_box(B.body(ref))}")
        for pad in f.Pads():
            layers = B.pad_layers(pad)
            box = kicad_box(pad.GetBoundingBox())
            line = (f"    pad {pad.GetNumber():<4} {pad.GetNetname() or '(no net)':<28} at {show(pt(pad.GetPosition()))}  "
                    f"{box[2] - box[0]:.2f} x {box[3] - box[1]:.2f}  on {', '.join(layers) or 'no copper layer'}")
            others = [name for name in (B.layer(l) for l in B.copper) if name not in layers]
            if others and layers:
                under = [f"{name}: " + (", ".join(B.copper_at(pt(pad.GetPosition()), name)) or "no zone") for name in others]
                line += "  |  zone fill at its centre on " + "; ".join(under)
            print(line)
        print()


def cmd_nets(B: Board, a):
    refs = [r for r in a.refs if B.part(r)]
    here = {}
    for ref, pad in B.pads:
        if ref in refs:
            here.setdefault(pad.GetNetname(), []).append(f"{ref}.{pad.GetNumber()}")
    loose = []
    for net in sorted(here):
        if not net or net.startswith("unconnected-"):
            loose += here[net]
            continue
        elsewhere = sorted({ref for ref, pad in B.pads if pad.GetNetname() == net and ref not in refs})
        other = "none" if not elsewhere else (", ".join(elsewhere) if len(elsewhere) <= 8 else f"{len(elsewhere)} parts")
        print(f"{net}\n    pads on these parts: {', '.join(here[net])}\n    other parts on this net: {other}\n    {B.show_routed(net)}")
    if loose:
        print(f"Pads the schematic leaves unconnected: {', '.join(loose)}")


def cmd_lengths(B: Board, a):
    for net in B.nets(a.nets):
        pads = [f"{ref}.{pad.GetNumber()}" for ref, pad in B.pads if pad.GetNetname() == net]
        shown = ", ".join(pads) if len(pads) <= 16 else f"{len(pads)} pads"
        print(f"{net}: {B.show_routed(net)}\n    pads: {shown}")


def cmd_distance(B: Board, a):
    first = B.named(a.things[0])
    for name in a.things[1:]:
        other = B.named(name)
        dx, dy = other["centre"][0] - first["centre"][0], other["centre"][1] - first["centre"][1]
        gap = box_gap(first["box"], other["box"])
        print(f"{first['name']} to {other['name']}")
        print(f"    centre to centre: {math.hypot(dx, dy):.2f} mm (x {dx:+.2f}, y {dy:+.2f})")
        what = "pad" if first["pad"] and other["pad"] else "body"
        print(f"    gap between their {what} boxes: " + (f"{gap:.2f} mm" if gap > 0 else "none: the boxes touch or overlap"))
        if not (first["pad"] and other["pad"]):
            ours = [(f"{first['name']}.{p.GetNumber()}", p) for p in B.part(first["name"]).Pads()] if not first["pad"] else [(first["name"], first["pad"])]
            theirs = [(f"{other['name']}.{p.GetNumber()}", p) for p in B.part(other["name"]).Pads()] if not other["pad"] else [(other["name"], other["pad"])]
            pairs = [(box_gap(kicad_box(p.GetBoundingBox()), kicad_box(q.GetBoundingBox())), n, m, p, q) for n, p in ours for m, q in theirs]
            if pairs:
                best = min(pairs, key=lambda x: x[0])
                print(f"    closest pads: {best[1]} and {best[2]}, {best[0]:.2f} mm between their boxes")
            shared = [(box_gap(kicad_box(p.GetBoundingBox()), kicad_box(q.GetBoundingBox())), n, m, p.GetNetname()) for n, p in ours for m, q in theirs
                      if p.GetNetname() and p.GetNetname() == q.GetNetname() and not p.GetNetname().startswith("unconnected-")]
            for gap_, n, m, net in sorted(shared)[:6]:
                print(f"    on the same net ({net}): {n} and {m}, {gap_:.2f} mm between their boxes")
            # the gap as general-preferences.md measures it: between the facing copper edges, in plan view
            near = [(copper_gap(p, q), n, m) for n, p in ours for m, q in theirs]
            if near:
                g, n, m = min(near)
                print(f"    closest copper: {n} and {m}, " + (f"{g:.3f} mm between their copper edges in plan view" if g > 0 else
                      "none between their copper edges: in plan view the copper touches or overlaps"))
            lines = []
            for n, p in ours:
                net = p.GetNetname()
                if not net or net.startswith("unconnected-"):
                    continue
                same = [(copper_gap(p, q), m) for m, q in theirs if q.GetNetname() == net]
                if same:
                    g, m = min(same)
                    lines.append(f"        {n} ({net}): {m}, " + (f"{g:.3f} mm" if g > 0 else "none: in plan view the copper touches or overlaps"))
            if lines:
                print(f"    each pad of {first['name']} to the nearest pad of {other['name']} on its net, between copper edges in plan view:")
                print("\n".join(lines))
        else:
            g = copper_gap(first["pad"], other["pad"])
            print(f"    gap between their copper edges in plan view: " + (f"{g:.3f} mm" if g > 0 else "none: the copper touches or overlaps"))


def pad_copper(pad):
    """A pad's copper in plan view: its shape on the first copper layer it has, its curves drawn to within 0.0001 mm."""
    layer = next((l for l in (pcbnew.F_Cu, pcbnew.B_Cu) if pad.IsOnLayer(l)), None)
    if layer is None:
        layer = next(l for l in pad.GetLayerSet().CuStack())
    shape = pcbnew.SHAPE_POLY_SET()
    pad.TransformShapeToPolygon(shape, layer, 0, 100, pcbnew.ERROR_INSIDE)
    return shape


def copper_gap(p, q) -> float:
    """The gap between two pads' copper edges in plan view (general-preferences.md): 0 where they touch or overlap."""
    return shape_gap(pad_copper(p), pad_copper(q))


def touch(pad, a, b, width):
    """Where the straight piece of track a-b touches a pad. A track reaches a pad if its copper touches the pad
    anywhere along its length, whether or not a segment ends there. Returns how far along the piece (0 to 1) the
    touching point nearest the pad's centre is, or None if the track's copper does not touch the pad."""
    length = dist(a, b)
    if length < EPS:
        return None
    half = int(round(width * 1e6 / 2))                             # the track's copper reaches this far from its middle
    centre = pt(pad.GetPosition())
    at = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    hit = lambda t: pad.HitTest(vec(at(t)), half)
    foot = min(1.0, max(0.0, ((centre[0] - a[0]) * (b[0] - a[0]) + (centre[1] - a[1]) * (b[1] - a[1])) / length ** 2))
    if hit(foot):
        return foot
    # The point nearest the pad's centre misses the pad. The track can still cross another part of a long pad:
    # look along the stretch that lies within the pad's box.
    box, reach, lo, hi = kicad_box(pad.GetBoundingBox()), width / 2 + 0.01, 0.0, 1.0
    for axis in (0, 1):
        low, high, d = box[axis] - reach, box[axis + 2] + reach, b[axis] - a[axis]
        if abs(d) < 1e-12:
            if not low <= a[axis] <= high:
                return None
            continue
        t1, t2 = (low - a[axis]) / d, (high - a[axis]) / d
        lo, hi = max(lo, min(t1, t2)), min(hi, max(t1, t2))
    if lo > hi:
        return None
    count = max(2, int(math.ceil((hi - lo) * length / 0.005)))
    hits = [t for t in (lo + (hi - lo) * i / count for i in range(count + 1)) if hit(t)]
    if not hits:
        return None
    inside, outside = min(hits, key=lambda t: abs(t - foot)), foot
    for _ in range(30):                                            # move towards the centre as far as the track still touches
        mid = (inside + outside) / 2
        inside, outside = (mid, outside) if hit(mid) else (inside, mid)
    return inside


def net_graph(B: Board, net: str):
    """The tracks, vias and pads of one net as a graph. A node is a point on a layer, or a pad."""
    segs = [s for s in B.segments if s["net"] == net]
    vias = [v for v in B.vias if v["net"] == net]
    pads = [(B.uid(pad), pad, B.pad_layers(pad)) for ref, pad in B.pads if pad.GetNetname() == net]      # by id, not by number
    edges = {}

    def join(n1, n2, length, via=0):
        edges.setdefault(n1, []).append((n2, length, via))
        edges.setdefault(n2, []).append((n1, length, via))

    # every track as straight pieces: a straight segment is one piece, an arc is a chain of short ones
    pieces = []
    for s in segs:
        line = [s["a"]] + list(s["line"][1:-1]) + [s["b"]]
        chord = sum(dist(p, q) for p, q in zip(line, line[1:]))
        if chord < EPS:
            join((key(s["a"]), s["layer"]), (key(s["b"]), s["layer"]), s["length"])
            continue
        for p, q in zip(line, line[1:]):
            if dist(p, q) >= EPS:
                pieces.append({"a": p, "b": q, "layer": s["layer"], "width": s["width"], "scale": s["length"] / chord})
    ends = [(s["a"], s["layer"]) for s in segs] + [(s["b"], s["layer"]) for s in segs] + [(v["at"], l) for v in vias for l in v["layers"]]
    reached = []                                                   # (pad name, node, from the pad's centre to that node)
    for s in pieces:
        a, b, layer, length = s["a"], s["b"], s["layer"], dist(s["a"], s["b"])
        cuts = {0.0: a, 1.0: b}
        # a track that ends on the middle of this one is joined to it there
        for p, on in ends:
            if on != layer or key(p) in (key(a), key(b)):
                continue
            t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / (length ** 2)
            if 0.0 < t < 1.0:
                foot = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
                if dist(p, foot) <= max(s["width"] / 2, EPS):
                    cuts[t] = foot
                    if dist(p, foot) > EPS:
                        join((key(p), layer), (key(foot), layer), dist(p, foot))
        # a pad this track touches anywhere along its length is on the track there, even with no segment end in it
        for name, pad, layers in pads:
            if layer not in layers:
                continue
            t = touch(pad, a, b, s["width"])
            if t is not None:
                spot = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
                cuts[t] = spot
                reached.append((name, (key(spot), layer), dist(pt(pad.GetPosition()), spot)))
        order = sorted(cuts)
        for t1, t2 in zip(order, order[1:]):
            join((key(cuts[t1]), layer), (key(cuts[t2]), layer), (t2 - t1) * length * s["scale"])
    # A via is one node ("via", index) joined to its point on every layer it is on. A route that changes layer at a
    # via goes through that node once, whatever layers the via spans, so it counts as one via. The barrel adds no length.
    for index, v in enumerate(vias):
        for one in v["layers"]:
            join(("via", index), (key(v["at"]), one), 0.0, 1)
    points = {}
    for node in list(edges):
        if node[0] != "via":
            points[node] = (node[0][0] * EPS, node[0][1] * EPS)
    for name, node, inside in reached:
        if node in points:
            join(("pad", name), node, inside)                      # from the pad's centre to the nearest point of the track in it
    for name, pad, layers in pads:
        for node, p in points.items():
            if node[1] in layers and pad.HitTest(vec(p), 2000):
                join(("pad", name), node, dist(pt(pad.GetPosition()), p))     # from the pad's centre to where a track or via sits in it
    return edges, points


def cmd_path(B: Board, a):
    one, two = B.pad(a.start), B.pad(a.end)
    if "." not in a.start or "." not in a.end:
        sys.exit("path needs two pads, each written REF.PAD, for example J1.2")
    if one.GetNetname() != two.GetNetname():
        sys.exit(f"{a.start} is on net {one.GetNetname() or '(none)'} and {a.end} is on net {two.GetNetname() or '(none)'}. A path follows one net. "
                 "Where a part sits in series between two nets, measure the path on each side of it.")
    net = one.GetNetname()
    edges, points = net_graph(B, net)
    # a name stands for one pad, or for several where a part has pads with one number: then the nearest one counts
    starts = [("pad", B.uid(p)) for p in B.pads_named(a.start)]
    goals = [("pad", B.uid(p)) for p in B.pads_named(a.end) if ("pad", B.uid(p)) not in starts]
    # shortest along the copper; of routes equally long, the one through fewest vias
    best, queue, came = {s: (0.0, 0) for s in starts}, [(0.0, 0, i, s) for i, s in enumerate(starts)], {}
    count, goal = len(starts), None
    while queue:
        d, n, _, node = heapq.heappop(queue)
        if node in goals:
            goal = node
            break
        if (d, n) > best.get(node, (math.inf, 0)):
            continue
        for other, length, via in edges.get(node, []):
            cost = (d + length, n + (other[0] == "via"))
            known = best.get(other, (math.inf, 0))
            if cost[0] < known[0] - 1e-9 or (cost[0] <= known[0] + 1e-9 and cost[1] < known[1]):
                best[other] = cost
                came[other] = (node, length, via)
                count += 1
                heapq.heappush(queue, (cost[0], cost[1], count, other))
    best = {node: cost[0] for node, cost in best.items()}
    straight = dist(pt(one.GetPosition()), pt(two.GetPosition()))
    print(f"{a.start} to {a.end} on net {net}")
    for name in (a.start, a.end):
        if len(B.pads_named(name)) > 1:
            print(f"    {name} is {len(B.pads_named(name))} pads with one number: " + "; ".join(B.label[B.uid(p)] for p in B.pads_named(name))
                  + ". The path is measured to the nearest of them. `joined` says whether they are joined to each other.")
    if goal is None:
        print("    no path along tracks and vias. The pads may be joined through a zone fill, which this command does not follow,")
        print("    or they may not be joined at all: `drc` lists what is unconnected.")
        print(f"    straight line between the pad centres: {straight:.2f} mm")
        return
    steps, node = [], goal
    while node not in starts:
        prev, length, via = came[node]
        steps.append((prev, node, length, via))
        node = prev
    start = node
    steps.reverse()
    centre = {B.uid(p): pt(p.GetPosition()) for _, p in B.pads}
    straight = dist(centre[start[1]], centre[goal[1]])
    by_layer, in_pads = {}, 0.0
    vias = len({node for _, node, _, _ in steps if node[0] == "via"})        # each via the route goes through, once
    for prev, node, length, via in steps:
        if node[0] == "pad" or prev[0] == "pad":
            in_pads += length
        elif length:
            by_layer[node[1]] = by_layer.get(node[1], 0.0) + length
    layers = ", ".join(f"{name} {length:.2f}" for name, length in sorted(by_layer.items())) or "none"
    print(f"    from pad centre to pad centre along the copper: {best[goal]:.2f} mm, through {vias} vias")
    print(f"        of that, track outside pads: {best[goal] - in_pads:.2f} mm ({layers}); inside pads, between a pad's centre and the track in it: {in_pads:.2f} mm")
    print(f"    straight line between the pad centres: {straight:.2f} mm" + (f" (the route is {best[goal] / straight:.2f} times that)" if straight > EPS else ""))
    route = [B.label[start[1]]]
    for prev, node, length, via in steps:
        if node[0] == "pad":
            route.append(B.label[node[1]])
        elif node[0] == "via":
            continue
        elif prev[0] == "via":
            route.append(f"via to {node[1]}")
        elif route[-1] != show(points[node]):
            route.append(show(points[node]))
    print("    the route: " + " > ".join(route))


# ---- the narrowest place of the copper between two pads
#
# The copper of the net (zone fills, tracks, pads) is shrunk from every edge by d/2. What is left is where the
# centre of a circle d wide can be while the circle stays inside the copper. The circle touches a pad when its
# centre is within d/2 of the pad. While one piece of what is left comes that close to both pads, a circle d wide
# can be slid through the copper from touching one pad to touching the other, so no place on that route is
# narrower than d. The widest such d is the width of the narrowest place.
FINE = 2000                                  # nm: a curve is drawn as a polygon this close to it
NECK_STEP = 0.004                            # mm: the width is found to this
TOUCH = 10000                                # nm: a narrowest place this close to an end pad touches it


def poly_of(item, layer):
    shape = pcbnew.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(shape, layer, 0, FINE, pcbnew.ERROR_INSIDE)
    return shape


def overlap(a, b) -> bool:
    both = pcbnew.SHAPE_POLY_SET(a)
    both.BooleanIntersection(b)
    return both.Area() > 1000.0              # nm2


def net_copper(B: Board, net: str, ends: set):
    """-> (the copper of the net on each layer as one shape, the things a route goes from, to or through).
    A route goes through what is on more than one layer: a via, a pad with a hole."""
    B.fill()
    shapes, links = {}, []
    for number in B.copper:
        shape = pcbnew.SHAPE_POLY_SET()
        for zone in B.zones:
            if not zone.GetIsRuleArea() and zone.GetNetname() == net and zone.IsOnLayer(number):
                shape.Append(zone.GetFilledPolysList(number))
        for item in B.items:
            if item.GetNetname() == net and item.IsOnLayer(number):
                shape.Append(poly_of(item, number))
        for _, pad in B.pads:
            if pad.GetNetname() == net and pad.IsOnLayer(number):
                shape.Append(poly_of(pad, number))
        shape.Simplify()
        shapes[number] = shape
    for item in B.items:
        if item.GetClass() == "PCB_VIA" and item.GetNetname() == net:
            at = pt(item.GetPosition())
            links.append({"name": f"via at {show(at)}", "at": at, "pad": None,
                          "shape": {l: poly_of(item, l) for l in B.copper if item.IsOnLayer(l)}})
    for _, pad in B.pads:
        layers = [l for l in B.copper if pad.IsOnLayer(l)]
        if pad.GetNetname() == net and (len(layers) > 1 or B.uid(pad) in ends):
            links.append({"name": B.label[B.uid(pad)], "at": pt(pad.GetPosition()), "pad": B.uid(pad),
                          "shape": {l: poly_of(pad, l) for l in layers}})
    return shapes, links


def shrunk(shapes: dict, links: list, d: float):
    """The copper with d/2 taken off every edge, and what a circle d wide in it then touches.
    -> (pieces by layer, edges, each link's shape grown by d/2 by layer)
    A node is ("link", index) or ("piece", layer, index of the piece on that layer)."""
    half, pieces, edges, near = int(round(d * 1e6 / 2)), {}, {}, []
    for layer, shape in shapes.items():
        left = pcbnew.SHAPE_POLY_SET(shape)
        if half:
            left.Deflate(half, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, FINE)
        pieces[layer] = left
    boxes = {layer: [left.Outline(k).BBox() for k in range(left.OutlineCount())] for layer, left in pieces.items()}
    for i, link in enumerate(links):
        near.append({})
        for layer, shape in link["shape"].items():
            grown = pcbnew.SHAPE_POLY_SET(shape)
            if half:
                grown.Inflate(half, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, FINE)
            near[i][layer] = grown
            box = grown.BBox()
            for k, other in enumerate(boxes[layer]):
                if box.Intersects(other) and overlap(pieces[layer].UnitSet(k), grown):
                    edges.setdefault(("link", i), []).append(("piece", layer, k))
                    edges.setdefault(("piece", layer, k), []).append(("link", i))
    return pieces, edges, near


def reach(edges: dict, start) -> dict:
    """Every node that can be got to from start, each with the node it was got to from."""
    came, queue = {start: None}, [start]
    while queue:
        node = queue.pop(0)
        for other in edges.get(node, []):
            if other not in came:
                came[other] = node
                queue.append(other)
    return came


def way(edges: dict, start, goal):
    came = reach(edges, start)
    if goal not in came:
        return None
    nodes = [goal]
    while came[nodes[-1]] is not None:
        nodes.append(came[nodes[-1]])
    return nodes[::-1]


def neck_width(shapes: dict, links: list, start, goal):
    """-> None where the copper does not join the two, else (lo, hi): a circle lo wide gets through, one hi wide does not."""
    passes = lambda d: way(shrunk(shapes, links, d)[1], start, goal) is not None   # noqa: E731
    if not passes(0):
        return None
    lo, hi = 0.0, 0.2
    while passes(hi):
        lo, hi = hi, hi * 2
        if hi > 1000:
            return lo, math.inf
    while hi - lo > NECK_STEP:
        mid = (lo + hi) / 2
        if passes(mid):
            lo = mid
        else:
            hi = mid
    return lo, hi


def neck_place(shapes: dict, links: list, start, goal, lo: float, hi: float):
    """Where the narrowest place is. -> (the route as nodes, its layer, the point or None, the name of the pad or
    via the copper is narrowest at, or None)."""
    pieces, edges, near = shrunk(shapes, links, lo)
    route = way(edges, start, goal)                                  # link, piece, link, piece ... link
    tight, tight_edges, tight_near = shrunk(shapes, links, hi)
    still = reach(tight_edges, start)
    stop = next(n for n in range(2, len(route), 2) if route[n] not in still)
    before, piece, after = route[stop - 2], route[stop - 1], route[stop]
    layer = piece[1]
    one, two = near[before[1]][layer], near[after[1]][layer]
    whole = pieces[layer].UnitSet(piece[2])
    # what a slightly wider circle can no longer be in: the thin places of this piece
    grown = pcbnew.SHAPE_POLY_SET(tight[layer])
    grown.Inflate(int(round((hi - lo) * 1e6 / 2)) + 2000, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, FINE)
    thin = pcbnew.SHAPE_POLY_SET(whole)
    thin.BooleanSubtract(grown)
    for q in range(thin.OutlineCount()):
        bit = thin.UnitSet(q)
        bit.Inflate(10000, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, FINE)
        cut = pcbnew.SHAPE_POLY_SET(whole)
        cut.BooleanSubtract(bit)
        if not any(overlap(cut.UnitSet(j), one) and overlap(cut.UnitSet(j), two) for j in range(cut.OutlineCount())):
            line = thin.Outline(q)                                   # taking this thin place out parts the two
            middle = pt(line.BBox().Centre())
            points = [pt(line.CPoint(n)) for n in range(line.PointCount())]
            return route, layer, min(points, key=lambda p: dist(p, middle)), None
    # the copper does not pinch anywhere: it is narrowest where it meets one of the two
    for node in (after, before):
        if not any(overlap(tight[layer].UnitSet(j), tight_near[node[1]][layer]) for j in range(tight[layer].OutlineCount())):
            return route, layer, links[node[1]]["at"], links[node[1]]["name"]
    return route, layer, None, None


def copper_there(B: Board, net: str, layer: int, point) -> list:
    """What copper of the net a point is in: tracks, zone fills."""
    found = []
    for s in B.segments:
        if s["net"] != net or s["layer"] != B.layer(layer):
            continue
        for a, b in zip(s["line"], s["line"][1:]):
            along = max(0.0, min(1.0, ((point[0] - a[0]) * (b[0] - a[0]) + (point[1] - a[1]) * (b[1] - a[1])) / max(dist(a, b) ** 2, 1e-12)))
            if dist(point, (a[0] + along * (b[0] - a[0]), a[1] + along * (b[1] - a[1]))) <= s["width"] / 2 + 0.02:
                found.append(f"a track {s['width']:.2f} mm wide")
                break
    for zone in B.zones:
        if not zone.GetIsRuleArea() and zone.GetNetname() == net and zone.IsOnLayer(layer) and zone.HitTestFilledArea(layer, vec(point), 20000):
            found.append(f"the fill of zone {B.zone_name(zone)}")
    return list(dict.fromkeys(found))


# ---- the current a width of copper carries (general-preferences.md, High current: IPC-2221, I = K x dT^0.44 x A^0.725,
# A in square mils, K 0.048 on an outer layer and 0.024 on an inner one)
IPC_B, IPC_C = 0.44, 0.725
RISES = (10.0, 20.0)                         # degrees C: the gate's target and its band


def thicknesses(B: Board, given: list) -> tuple:
    """Copper thickness of each layer in mm, and where it came from: --thick, else the stackup in the board file, else
    35 um on outer layers and 17.5 um on inner ones (general-preferences.md)."""
    names = [B.layer(n) for n in B.copper]
    outer = {names[0], names[-1]}
    found, said = {}, {}
    try:
        text = open(B.path, encoding="utf-8", errors="replace").read()
        stack = text[text.find("(stackup"):] if "(stackup" in text else ""
        for name, value in re.findall(r'\(layer\s+"([^"]+)"\s*\(type\s+"copper"\)\s*\(thickness\s+([\d.]+)\)', stack):
            if name in names and name not in found:
                found[name], said[name] = float(value), "the board's stackup"
    except OSError:
        pass
    for name in names:
        if name not in found:
            found[name], said[name] = (0.035 if name in outer else 0.0175), "assumed, as the board file gives none"
    for item in sorted(given or [], key=lambda x: "=" in x):        # a figure for all layers first, then those for one layer
        layer, _, value = item.rpartition("=")
        for name in ([layer] if layer else names):
            if name not in names:
                sys.exit(f"--thick: no copper layer named {name}. The layers: {', '.join(names)}")
            found[name], said[name] = float(value), "given with --thick"
    return found, said, outer


def ipc_current(width: float, thick: float, outer: bool, rise: float) -> float:
    area = (width / 0.0254) * (thick / 0.0254)
    return (0.048 if outer else 0.024) * rise ** IPC_B * area ** IPC_C


def ipc_width(current: float, thick: float, outer: bool, rise: float) -> float:
    area = (current / ((0.048 if outer else 0.024) * rise ** IPC_B)) ** (1 / IPC_C)
    return area / (thick / 0.0254) * 0.0254


def carries(width: float, layer: str, thick: dict, outer: set) -> str:
    amps = [ipc_current(width, thick[layer], layer in outer, rise) for rise in RISES]
    return f"{amps[0]:.2f} A at a 10 °C rise, {amps[1]:.2f} A at 20 °C"


def on_line(shape, p, q) -> list:
    """Where the line p-q runs inside a shape: [(from, to)] in mm along the line."""
    length = dist(p, q)
    u = ((q[0] - p[0]) / length, (q[1] - p[1]) / length)
    cuts = []
    for index in range(shape.OutlineCount()):
        for ring in rings_of(shape, index):
            for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
                s1 = (x1 - p[0]) * -u[1] + (y1 - p[1]) * u[0]
                s2 = (x2 - p[0]) * -u[1] + (y2 - p[1]) * u[0]
                if (s1 < 0) != (s2 < 0):
                    t1 = (x1 - p[0]) * u[0] + (y1 - p[1]) * u[1]
                    t2 = (x2 - p[0]) * u[0] + (y2 - p[1]) * u[1]
                    cuts.append(t1 + (t2 - t1) * s1 / (s1 - s2))
    cuts.sort()
    out = []
    for lo, hi in zip(cuts[0::2], cuts[1::2]):
        lo, hi = max(lo, 0.0), min(hi, length)
        if hi - lo > EPS:
            out.append((lo, hi))
    return out


def take_mouths(shapes: dict, links: list, ends: set, past: float):
    """Count the copper of the net within `past` mm of each end pad, on each of the pad's layers and joined to it, as part
    of the pad (--past). Changes the links' shapes."""
    d = int(round(past * 1e6))
    for link in links:
        if link["pad"] not in ends:
            continue
        for layer, shape in link["shape"].items():
            near = pcbnew.SHAPE_POLY_SET(shape)
            near.Inflate(d, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, FINE)
            near.BooleanIntersection(shapes[layer])
            keep = pcbnew.SHAPE_POLY_SET(shape)
            for k in range(near.OutlineCount()):
                unit = near.UnitSet(k)
                if overlap(unit, shape):
                    keep.Append(unit)
            keep.Simplify()
            link["shape"][layer] = keep


def cmd_neck(B: Board, a):
    one, two = B.pad(a.start), B.pad(a.end)
    if "." not in a.start or "." not in a.end:
        sys.exit("neck needs two pads, each written REF.PAD, for example J1.2")
    if one.GetNetname() != two.GetNetname() or not one.GetNetname():
        sys.exit(f"{a.start} is on net {one.GetNetname() or '(none)'} and {a.end} is on net {two.GetNetname() or '(none)'}. "
                 "The copper between two pads is the copper of one net. Where a part sits in series between two nets, measure each side of it.")
    net = one.GetNetname()
    thick, said, outer = thicknesses(B, a.thick)
    starts, goals = B.pads_named(a.start), B.pads_named(a.end)
    shapes, links = net_copper(B, net, {B.uid(p) for p in starts + goals})
    if a.past:
        take_mouths(shapes, links, {B.uid(p) for p in starts + goals}, a.past)
    node = {link["pad"]: ("link", i) for i, link in enumerate(links) if link["pad"]}
    print(f"{a.start} to {a.end} on net {net}: the narrowest place of the copper between them"
          + (f", beyond {a.past:g} mm of each of the two pads (--past: the copper of the net within {a.past:g} mm of an end pad, "
             "on its layers, counted as part of that pad)" if a.past else ""))
    for name in (a.start, a.end):
        if len(B.pads_named(name)) > 1:
            print(f"    {name} is {len(B.pads_named(name))} pads with one number. Each is measured.")
    for p in starts:
        for q in goals:
            if B.uid(p) == B.uid(q):
                continue
            head = f"    {B.label[B.uid(p)]} to {B.label[B.uid(q)]}: "
            found = neck_width(shapes, links, node[B.uid(p)], node[B.uid(q)])
            if found is None:
                print(head + "the copper of this net does not join them. `joined` says what is joined.")
                continue
            lo, hi = found
            if hi == math.inf:
                print(head + "no narrow place found")
                continue
            route, layer, point, at = neck_place(shapes, links, node[B.uid(p)], node[B.uid(q)], lo, hi)
            width = (lo + hi) / 2
            if at:
                where = f"on {B.layer(layer)}, where the copper meets {at}" + (f" (with the copper within {a.past:g} mm of it)" if a.past and at in (B.label[B.uid(p)], B.label[B.uid(q)]) else "")
            elif point:
                what = copper_there(B, net, layer, point)
                where = f"on {B.layer(layer)} at about {show(point)}" + (f", in {' and '.join(what)}" if what else "")
            else:
                where = f"on {B.layer(layer)}"
            print(head + f"{width:.2f} mm wide, {where}")
            ends = [links[node[B.uid(e)][1]] for e in (p, q)]
            touching = at if at in (B.label[B.uid(p)], B.label[B.uid(q)]) else next(
                (e["name"] for e in ends if point and layer in e["shape"]
                 and e["shape"][layer].SquaredDistance(pcbnew.VECTOR2I(int(round(point[0] * 1e6)), int(round(point[1] * 1e6)))) <= TOUCH ** 2), None)
            if touching and not a.past:
                pad = next(e for e in (p, q) if B.label[B.uid(e)] == touching)
                box = kicad_box(poly_of(pad, layer if pad.IsOnLayer(layer) else next(iter(pad.GetLayerSet().CuStack()))).BBox())
                print(f"        the narrowest place touches the end pad {touching}, whose copper spans {box[2] - box[0]:.2f} mm in x and "
                      f"{box[3] - box[1]:.2f} mm in y. Whether that copper is the pad's mouth (general-preferences.md, "
                      "High current, Pads) the tool does not judge; --past MM measures beyond MM of the end pads")
            name = B.layer(layer)
            print(f"        on {name}, {thick[name] * 1000:.1f} µm thick ({said[name]}), {'an outer' if name in outer else 'an inner'} layer: "
                  f"{width:.2f} mm carries {carries(round(width, 2), name, thick, outer)}")
            if a.amps:
                need = [ipc_width(a.amps, thick[name], name in outer, rise) for rise in RISES]
                print(f"        {a.amps:g} A needs {need[0]:.3f} mm of it at a 10 °C rise and {need[1]:.3f} mm at 20 °C")
            steps = [links[n[1]]["name"] if n[0] == "link" else B.layer(n[1]) for n in route]
            if len(steps) > 3:
                print("        the route: " + " > ".join(steps))
    print("    Counted as copper: the zone fills, tracks and pads of this net. A circle of that width can be slid inside the")
    print("    copper from touching one pad to touching the other, and no wider one can. Where the copper runs in several")
    print("    passages side by side, the widest passage counts, not their sum.")
    for x1, y1, x2, y2 in a.cut or []:
        p, q = (x1, y1), (x2, y2)
        if dist(p, q) < EPS:
            sys.exit("--cut needs two different points")
        print(f"Across the line from {show(p)} to {show(q)} ({dist(p, q):.2f} mm), the copper of {net} on each layer:")
        total = [0.0, 0.0]
        for number in B.copper:
            name = B.layer(number)
            pieces = on_line(shapes[number], p, q)
            if not pieces:
                continue
            amps = [sum(ipc_current(hi - lo, thick[name], name in outer, rise) for lo, hi in pieces) for rise in RISES]
            total = [total[0] + amps[0], total[1] + amps[1]]
            lengths = " + ".join(f"{hi - lo:.3f}" for lo, hi in pieces)
            where = ", ".join(f"{show((p[0] + (q[0] - p[0]) * lo / dist(p, q), p[1] + (q[1] - p[1]) * lo / dist(p, q)))} to "
                              f"{show((p[0] + (q[0] - p[0]) * hi / dist(p, q), p[1] + (q[1] - p[1]) * hi / dist(p, q)))}" for lo, hi in pieces)
            print(f"    {name} ({thick[name] * 1000:.1f} µm, {'outer' if name in outer else 'inner'}): {len(pieces)} piece{'s' if len(pieces) > 1 else ''}, "
                  f"{lengths} mm along the line ({where}); {amps[0]:.2f} A at a 10 °C rise, {amps[1]:.2f} A at 20 °C, each piece by its own width")
        if total[0]:
            print(f"    all layers added: {total[0]:.2f} A at a 10 °C rise, {total[1]:.2f} A at 20 °C")
        else:
            print("    no copper of this net on the line")
        print("    (Each piece is the length of the line inside the copper: across the current only where the line crosses it at a")
        print("    right angle. Whether vias join the layers at both ends, and enough of them, the tool does not judge.)")


# ---- two nets side by side
#
# Each straight piece of one net's track is set against the pieces of the other net on the same layer that run
# within --angle degrees of parallel to it and lie alongside it: their ends, projected onto its line, overlap it.
# Over that overlap the distance from the piece's centre line to the other's centre line changes linearly with the
# position along the piece, so the gap between the track edges is known exactly at every point: nothing is sampled.
# Where several pieces of the other net lie alongside one point, the nearest counts.
PARALLEL = 5.0                               # degrees: pieces this close to parallel can run side by side


def pieces_of(B: Board, net: str) -> list:
    """Every track of a net as straight pieces. An arc is a chain of short ones."""
    out = []
    for s in B.segments:
        if s["net"] == net:
            for p, q in zip(s["line"], s["line"][1:]):
                if dist(p, q) >= EPS:
                    out.append({"layer": s["layer"], "a": p, "b": q, "width": s["width"], "length": dist(p, q)})
    return out


def along(piece, t) -> tuple:
    p, q, length = piece["a"], piece["b"], piece["length"]
    return (p[0] + (q[0] - p[0]) * t / length, p[1] + (q[1] - p[1]) * t / length)


def gap_profile(piece, others: list, max_angle: float) -> list:
    """The gap along a straight piece of track to the nearest piece of the other net that runs alongside it within
    max_angle degrees of parallel. -> [(t0, t1, g0, g1)]: from t0 to t1 mm along the piece, the gap between the
    track edges goes linearly from g0 to g1 mm. Where no such piece lies alongside there is no entry."""
    p, q, length = piece["a"], piece["b"], piece["length"]
    u = ((q[0] - p[0]) / length, (q[1] - p[1]) / length)
    lines = []                                                     # (from, to, alpha, beta, half widths)
    for o in others:
        m, n = o["a"], o["b"]
        if abs((direction(p, q) - direction(m, n) + 90.0) % 180.0 - 90.0) > max_angle:
            continue
        t1, t2 = (m[0] - p[0]) * u[0] + (m[1] - p[1]) * u[1], (n[0] - p[0]) * u[0] + (n[1] - p[1]) * u[1]
        lo, hi = max(0.0, min(t1, t2)), min(length, max(t1, t2))
        if hi - lo < EPS:
            continue
        w = (-(n[1] - m[1]) / o["length"], (n[0] - m[0]) / o["length"])       # across the other piece
        # from the point t along this piece to the other's centre line: |alpha + beta t|
        lines.append((lo, hi, (p[0] - m[0]) * w[0] + (p[1] - m[1]) * w[1], u[0] * w[0] + u[1] * w[1], (piece["width"] + o["width"]) / 2))
    gap = lambda k, t: abs(k[2] + k[3] * t) - k[4]                 # noqa: E731
    cuts = {0.0, length}
    for i, k in enumerate(lines):
        cuts |= {k[0], k[1]}
        if abs(k[3]) > 1e-12:
            cuts.add(-k[2] / k[3])
        for j in lines[i + 1:]:                                    # where one of them gets nearer than the other
            for s1 in (1, -1):
                for s2 in (1, -1):
                    den = s1 * k[3] - s2 * j[3]
                    if abs(den) > 1e-12:
                        cuts.add((s2 * j[2] - s1 * k[2] + k[4] - j[4]) / den)
    cuts = sorted(c for c in cuts if 0.0 <= c <= length)
    out = []
    for t0, t1 in zip(cuts, cuts[1:]):
        if t1 - t0 < 1e-9:
            continue
        mid = (t0 + t1) / 2
        live = [k for k in lines if k[0] <= mid <= k[1]]
        if live:
            k = min(live, key=lambda k: gap(k, mid))
            out.append((t0, t1, gap(k, t0), gap(k, t1)))
    return out


def capsule_span(piece, m, n, r):
    """The part of a straight piece of track whose centre line comes within r of the segment m-n, as (from, to) in
    mm along the piece, or None. The points within r of a segment make a convex shape, so this is one stretch."""
    p, length = piece["a"], piece["length"]
    u = ((piece["b"][0] - p[0]) / length, (piece["b"][1] - p[1]) / length)
    spans = []
    for c in (m, n):                                               # the round ends
        dx, dy = p[0] - c[0], p[1] - c[1]
        b = dx * u[0] + dy * u[1]
        disc = b * b - (dx * dx + dy * dy - r * r)
        if disc >= 0:
            spans.append((-b - math.sqrt(disc), -b + math.sqrt(disc)))
    span = dist(m, n)
    if span > 1e-12:                                               # the band along the segment
        v = ((n[0] - m[0]) / span, (n[1] - m[1]) / span)
        lo, hi = -math.inf, math.inf
        for axis, low, high in ((v, 0.0, span), ((-v[1], v[0]), -r, r)):
            c0, c1 = (p[0] - m[0]) * axis[0] + (p[1] - m[1]) * axis[1], u[0] * axis[0] + u[1] * axis[1]
            if abs(c1) < 1e-12:
                if not low <= c0 <= high:
                    lo, hi = 1.0, 0.0
            else:
                lo, hi = max(lo, min((low - c0) / c1, (high - c0) / c1)), min(hi, max((low - c0) / c1, (high - c0) / c1))
        if lo <= hi:
            spans.append((lo, hi))
    if not spans:
        return None
    lo, hi = max(0.0, min(s[0] for s in spans)), min(length, max(s[1] for s in spans))
    return (lo, hi) if hi > lo else None


def merge_spans(spans) -> list:
    out = []
    for lo, hi in sorted(spans):
        if out and lo <= out[-1][1] + 1e-9:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def side_by_side(B: Board, mine: str, other: str, a):
    """Cut every piece of `mine`'s track into stretches, each one of:
        in     a piece of `other` runs alongside, near parallel, at most --within between the edges
        apart  one runs alongside near parallel, but further away (up to twice --within, or --within + 1 mm)
        none   no piece of `other` runs alongside near parallel
    Each stretch also says how much of it is more than --within from any track of `other` ("away"), and, with
    --gap, whether it is at the target gap. -> (pieces, stretches in order along each piece)"""
    pieces, theirs = pieces_of(B, mine), pieces_of(B, other)
    farthest = max(2 * a.within, a.within + 1.0)
    levels = [a.within, farthest] + ([a.gap - a.tol, a.gap + a.tol] if a.gap is not None else [])
    stretches = []
    for i, piece in enumerate(pieces):
        others = [o for o in theirs if o["layer"] == piece["layer"]]
        near = merge_spans(s for s in (capsule_span(piece, o["a"], o["b"], a.within + (piece["width"] + o["width"]) / 2) for o in others) if s)
        cut = []
        for t0, t1, g0, g1 in gap_profile(piece, others, a.angle):
            at = lambda x: g0 + (g1 - g0) * (x - t0) / (t1 - t0)   # noqa: E731
            ts = sorted({t0, t1} | {t0 + (lv - g0) / (g1 - g0) * (t1 - t0) for lv in levels if (g0 - lv) * (g1 - lv) < 0})
            cut += [(x0, x1, at(x0), at(x1)) for x0, x1 in zip(ts, ts[1:]) if x1 - x0 > 1e-9]
        here, t = [], 0.0
        for x0, x1, g0, g1 in cut + [(piece["length"], piece["length"], None, None)]:
            if x0 - t > 1e-9:
                here.append({"t0": t, "t1": x0, "kind": "none", "g0": None, "g1": None, "on": False})
            if x1 > x0:
                gm = (g0 + g1) / 2
                kind = "in" if gm <= a.within + 1e-9 else "apart" if gm <= farthest + 1e-9 else "none"
                on = a.gap is not None and kind != "none" and a.gap - a.tol - 1e-9 <= gm <= a.gap + a.tol + 1e-9
                here.append({"t0": x0, "t1": x1, "kind": kind, "g0": g0 if kind != "none" else None, "g1": g1 if kind != "none" else None, "on": on})
            t = max(t, x1)
        for s in here:
            s["piece"] = i
            s["away"] = (s["t1"] - s["t0"]) - sum(max(0.0, min(s["t1"], hi) - max(s["t0"], lo)) for lo, hi in near)
        stretches += here
    return pieces, stretches


def runs(pieces: list, stretches: list, same) -> list:
    """Join stretches that follow one another along the track, in one piece or across a point where just two pieces
    meet end to end on a layer, when same() puts them in one class.
    -> [(stretch indices, [(point, the stretch beyond it or None) at each end of the run])]"""
    first, last = {}, {}
    for index, s in enumerate(stretches):
        first.setdefault(s["piece"], index)
        last[s["piece"]] = index
    meet = {}
    for i, piece in enumerate(pieces):
        meet.setdefault((piece["layer"], key(piece["a"])), []).append(first[i])
        meet.setdefault((piece["layer"], key(piece["b"])), []).append(last[i])
    before = {i: (i - 1 if i != first[s["piece"]] else None) for i, s in enumerate(stretches)}
    after = {i: (i + 1 if i != last[s["piece"]] else None) for i, s in enumerate(stretches)}
    for i, piece in enumerate(pieces):
        for point, index, side in ((piece["a"], first[i], before), (piece["b"], last[i], after)):
            ends = meet[(piece["layer"], key(point))]
            if len(ends) == 2 and ends[0] != ends[1]:
                side[index] = ends[1] if ends[0] == index else ends[0]
    parent = list(range(len(stretches)))

    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i in range(len(stretches)):
        for j in (before[i], after[i]):
            if j is not None and same(stretches[i]) == same(stretches[j]):
                parent[root(i)] = root(j)
    groups = {}
    for i in range(len(stretches)):
        groups.setdefault(root(i), []).append(i)
    out = []
    for members in sorted(groups.values()):
        ends = []
        for i in members:
            s = stretches[i]
            for j, t in ((before[i], s["t0"]), (after[i], s["t1"])):
                if j is None or root(j) != root(i):
                    ends.append((along(pieces[s["piece"]], t), None if j is None else stretches[j]))
        out.append((members, ends))
    return out


def gap_words(gaps) -> str:
    lo, hi = min(gaps), max(gaps)
    return f"{lo:.2f}" if hi - lo < 0.005 else f"{lo:.2f} to {hi:.2f}"


def cmd_coupled(B: Board, a):
    net_a, net_b = B.nets([a.net_a])[0], B.nets([a.net_b])[0]
    if a.gap is not None and a.tol is None:
        a.tol = 0.02
    target = f", and how much is at the target gap of {a.gap:g} ± {a.tol:g} mm" if a.gap is not None else ""
    print(f"{net_a} and {net_b}: where they run side by side on the same layer, parallel (within {a.angle:g} degrees), "
          f"with at most {a.within:g} mm between track edges{target}")
    for mine, other in ((net_a, net_b), (net_b, net_a)):
        pieces, stretches = side_by_side(B, mine, other, a)
        total = sum(p["length"] for p in pieces)
        if not total:
            print(f"    {mine}: no tracks")
            continue
        inside = [s for s in stretches if s["kind"] == "in"]
        together = sum(s["t1"] - s["t0"] for s in inside)
        gaps = [g for s in inside for g in (s["g0"], s["g1"])]
        share = f"{together:.2f} mm of its {total:.2f} mm of track ({100 * together / total:.0f}%)"
        print(f"    {mine}: side by side with {other} for {share}" + (f"; gap {min(gaps):.2f} to {max(gaps):.2f} mm" if gaps else ""))
        if a.gap is not None:
            on = sum(s["t1"] - s["t0"] for s in stretches if s["on"])
            print(f"        at the target gap of {a.gap:g} ± {a.tol:g} mm: {on:.2f} mm ({100 * on / total:.0f}% of its track)")
        found = runs(pieces, stretches, lambda s: s["kind"] == "in")
        lines, parts = [], []
        for members, ends in found:
            group = [stretches[i] for i in members]
            layer, length = pieces[group[0]["piece"]]["layer"], sum(s["t1"] - s["t0"] for s in group)
            start, end = (ends[0][0], ends[-1][0]) if ends else (along(pieces[group[0]["piece"]], group[0]["t0"]),) * 2
            if group[0]["kind"] == "in":
                line = f"        {layer} {show(start)} to {show(end)}: {length:.2f} mm, {gap_words([g for s in group for g in (s['g0'], s['g1'])])} mm between the track edges"
                if a.gap is not None:
                    line += f"; at the target gap along {sum(s['t1'] - s['t0'] for s in group if s['on']):.2f} mm"
                lines.append(line)
                continue
            # not side by side here: worth telling where the other net runs parallel but too far away, or where the
            # pair comes apart between two side-by-side stretches, and the other net really is more than --within away
            apart = [s for s in group if s["kind"] == "apart"]
            away = sum(s["away"] for s in group)
            between = len(ends) == 2 and all(beyond is not None and beyond["kind"] == "in" for _, beyond in ends)
            if away < 0.005 or not (apart or between):
                continue
            line = f"        {layer} {show(start)} to {show(end)}: {length:.2f} mm, more than {a.within:g} mm from {other} along {away:.2f} mm of it"
            if apart:
                line += (f"; parallel at {gap_words([g for s in apart for g in (s['g0'], s['g1'])])} mm between the track edges"
                         f" along {sum(s['t1'] - s['t0'] for s in apart):.2f} mm")
            if between:
                line += "; side by side on both sides of it"
            parts.append(line)
        print("\n".join(lines) if lines else "        nowhere")
        if parts or lines:
            print(f"    {mine}: where it parts from {other}" + (":" if parts else ": nowhere"))
            if parts:
                print("\n".join(parts))
    show_layer_changes(B, net_a, net_b)


# ---- a pair kept together
#
# Each leg is followed along the copper from pad to pad, the shortest way, as `path` does it. Along it the gap to the
# other leg is taken every PAIR_STEP mm: the distance from this track's centre line to the other leg's nearest track,
# whatever its direction, less half of each width. It is taken twice: to the other leg's tracks on the same layer, which
# says whether the legs are together ("gap"), and in plan view, to its tracks on any layer, which says how wide the
# legs part ("view"). Where the other leg has changed layer, only the second is the distance between the two.
PAIR_STEP = 0.01                             # mm: the gap along a leg is taken this often
PAIR_BACK = 0.25                             # mm: legs that come together for less than this have not come back together
PAIR_PAD = 0.3                               # mm: a pad or via this close to the end of a stretch holds it apart


def leg_route(B: Board, start: str, end: str) -> dict:
    """The route of one leg: its straight pieces in order, each with its layer and width, and its two end pads."""
    if "." not in start or "." not in end:
        sys.exit("pairing needs four pads, each written REF.PAD: the two ends of one leg, then the two ends of the other")
    one, two = B.pad(start), B.pad(end)
    net = one.GetNetname()
    if net != two.GetNetname():
        sys.exit(f"{start} is on net {net or '(none)'} and {end} is on net {two.GetNetname() or '(none)'}. A leg is followed on one net. "
                 "Where the pair passes through series parts, measure each run between two parts by itself.")
    edges, points = net_graph(B, net)
    starts = [("pad", B.uid(p)) for p in B.pads_named(start)]
    goals = [("pad", B.uid(p)) for p in B.pads_named(end) if ("pad", B.uid(p)) not in starts]
    best, queue, came, count, goal = {s: (0.0, 0) for s in starts}, [(0.0, 0, i, s) for i, s in enumerate(starts)], {}, len(starts), None
    while queue:
        d, n, _, node = heapq.heappop(queue)
        if node in goals:
            goal = node
            break
        if (d, n) > best.get(node, (math.inf, 0)):
            continue
        for other, length, _via in edges.get(node, []):
            cost = (d + length, n + (other[0] == "via"))
            known = best.get(other, (math.inf, 0))
            if cost[0] < known[0] - 1e-9 or (cost[0] <= known[0] + 1e-9 and cost[1] < known[1]):
                best[other], came[other] = cost, node
                count += 1
                heapq.heappush(queue, (cost[0], cost[1], count, other))
    if goal is None:
        sys.exit(f"no path along tracks and vias from {start} to {end} (zone fills are not followed). `drc` lists what is unconnected.")
    nodes = [goal]
    while nodes[-1] in came:
        nodes.append(came[nodes[-1]])
    nodes.reverse()
    tracks = [(s["layer"], p, q, s["width"]) for s in B.segments if s["net"] == net for p, q in zip(s["line"], s["line"][1:])]
    pieces = []
    for m, n in zip(nodes, nodes[1:]):
        if m in points and n in points and m[1] == n[1] and dist(points[m], points[n]) >= EPS:
            a, b = points[m], points[n]
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            widths = [w for layer, p, q, w in tracks if layer == m[1] and to_piece(mid, p, q)[0] <= 0.002]
            pieces.append({"a": a, "b": b, "layer": m[1], "width": max(widths) if widths else max((t[3] for t in tracks), default=0.0)})
    if not pieces:
        sys.exit(f"no track between {start} and {end}")
    vias = [v for v in B.vias if v["net"] == net]
    return {"net": net, "start": start, "end": end, "ends": {nodes[0][1], goal[1]}, "pieces": pieces,
            "vias": [vias[n[1]] for n in nodes if n[0] == "via"]}


def to_piece(p, a, b) -> tuple:
    """-> (distance from a point to the segment a-b, how far along it, 0 to 1, the nearest point is)"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    square = dx * dx + dy * dy
    t = 0.0 if square == 0 else min(1.0, max(0.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / square))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy), t


def octilinear(a, b) -> float:
    """The shortest track between two points in steps of 45 degrees."""
    x, y = abs(a[0] - b[0]), abs(a[1] - b[1])
    return max(x, y) + (math.sqrt(2) - 1) * min(x, y)


def longer(first: dict, last: dict) -> float:
    """How much longer a leg is between two of its points than the shortest track between them."""
    return max(0.0, last["s"] - first["s"] - octilinear(first["p"], last["p"]))


def leg_samples(mine: dict, other: dict, fields: list) -> list:
    """Points every PAIR_STEP mm along a leg: where, how far along, the gap to the other leg on this layer (infinite
    where it has no track on it) and in plan view, the place on that leg nearest in plan view, whether that is on this
    layer, and whether the point is judged (not inside a field)."""
    begin, starts = 0.0, []
    for o in other["pieces"]:
        starts.append(begin)
        begin += dist(o["a"], o["b"])
    out, done = [], 0.0
    for piece in mine["pieces"]:
        a, b, length = piece["a"], piece["b"], dist(piece["a"], piece["b"])
        count = max(1, round(length / PAIR_STEP))
        for i in range(count):
            t = (i + 0.5) / count
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            here, view = math.inf, (math.inf, 0.0, False)
            for o, begin in zip(other["pieces"], starts):
                d, u = to_piece(p, o["a"], o["b"])
                gap, same = d - (piece["width"] + o["width"]) / 2, o["layer"] == piece["layer"]
                if same:
                    here = min(here, gap)
                if gap < view[0]:
                    view = (gap, begin + u * dist(o["a"], o["b"]), same)
            out.append({"p": p, "layer": piece["layer"], "s": done + t * length, "d": length / count, "gap": here, "view": max(view[0], 0.0),
                        "other": view[1], "same": view[2], "judged": not any(x1 <= p[0] <= x2 and y1 <= p[1] <= y2 for x1, y1, x2, y2 in fields),
                        "half": piece["width"] / 2})
        done += length
    return out


def in_the_way(B: Board, leg: dict, samples: list) -> list:
    """The pads (other than its two end pads) and vias the leg passes through: [(from, to, name, pad or None)], the
    stretch of the leg whose track touches them, in mm along it."""
    out = []
    for ref, pad in B.pads:
        uid = B.uid(pad)
        if pad.GetNetname() != leg["net"] or uid in leg["ends"]:
            continue
        box, layers = kicad_box(pad.GetBoundingBox()), B.pad_layers(pad)
        hit = [x["s"] for x in samples if x["layer"] in layers and box[0] - x["half"] <= x["p"][0] <= box[2] + x["half"]
               and box[1] - x["half"] <= x["p"][1] <= box[3] + x["half"] and pad.HitTest(vec(x["p"]), int(round(x["half"] * 1e6)))]
        if hit:
            out.append((min(hit), max(hit), B.label[uid], pad))
    for v in leg["vias"]:
        reach = mm(v["item"].GetWidth(v["item"].TopLayer())) / 2
        hit = [x["s"] for x in samples if dist(x["p"], v["at"]) <= reach]
        if hit:
            out.append((min(hit), max(hit), f"the via at {show(v['at'])}", None))
    return out


def stretches_of(samples: list, held) -> list:
    """Cut a leg's judged points into stretches that held() is true along and stretches it is not, where a true one
    shorter than PAIR_BACK does not count. -> [(True or False, first index, last index, length)]"""
    cut = []
    for i, x in enumerate(samples):
        state = held(x)
        if cut and cut[-1][0] == state:
            cut[-1][2], cut[-1][3] = i, cut[-1][3] + x["d"]
        else:
            cut.append([state, i, i, x["d"]])
    for c in cut:
        if c[0] and c[3] < PAIR_BACK:
            c[0] = False
    out = []
    for c in cut:
        if out and out[-1][0] == c[0]:
            out[-1][2], out[-1][3] = c[2], out[-1][3] + c[3]
        else:
            out.append(c)
    return out


def cmd_pairing(B: Board, a):
    legs = [leg_route(B, a.p_start, a.p_end), leg_route(B, a.n_start, a.n_end)]
    fields = [box_join([kicad_box(p.GetBoundingBox()) for p in B.part(ref).Pads()]) for ref in a.field or []]
    whole = [leg_samples(legs[0], legs[1], fields), leg_samples(legs[1], legs[0], fields)]
    lengths = [sum(x["d"] for x in s) for s in whole]
    run = sum(lengths) / 2
    print(f"the pair {legs[0]['net']} ({a.p_start} to {a.p_end}) and {legs[1]['net']} ({a.n_start} to {a.n_end})")
    print(f"    track along the route, outside the end pads' centres: {lengths[0]:.2f} and {lengths[1]:.2f} mm; the run is {run:.2f} mm long (their mean)")
    for ref, box in zip(a.field or [], fields):
        inside = [sum(x["d"] for x in s if box[0] <= x["p"][0] <= box[2] and box[1] <= x["p"][1] <= box[3]) for s in whole]
        print(f"    not judged, inside the pad field of {ref} ({show_box(box)}): {inside[0]:.2f} and {inside[1]:.2f} mm")
    judged = [[x for x in s if x["judged"]] for s in whole]
    # the usual gap: the 0.06 mm wide class of gaps on one layer that holds the greatest length of the two legs
    held = {}
    for s in judged:
        for x in s:
            if x["gap"] < 3.0:
                held[round(x["gap"] / 0.02)] = held.get(round(x["gap"] / 0.02), 0.0) + x["d"]
    if not held:
        print("    the two legs never run on one layer within 3 mm of each other: they are apart from end to end")
        return
    share = lambda k: held.get(k - 1, 0.0) + held.get(k, 0.0) + held.get(k + 1, 0.0)        # noqa: E731
    top = max(sorted(held), key=share)
    usual = sum(k * held.get(k, 0.0) for k in (top - 1, top, top + 1)) / share(top) * 0.02
    limit = max(3 * usual, 0.5)
    total = sum(x["d"] for s in judged for x in s)
    print(f"    the usual gap: {usual:.3f} mm between the track edges (within 0.03 mm of it along {100 * share(top) / total:.0f}% of the track)")
    print(f"    together: on one layer with at most {limit:.2f} mm between the edges (three times the usual gap, or 0.5 mm if that is more); else apart. The gap of a stretch apart is in plan view")
    ways = [in_the_way(B, legs[i], whole[i]) for i in (0, 1)]

    def holding(i, first, last):
        """The pads and vias of either leg that stand on a stretch of leg i, or within PAIR_PAD of its ends."""
        own = (first["s"] - PAIR_PAD, last["s"] + PAIR_PAD)
        across = (min(first["other"], last["other"]) - PAIR_PAD, max(first["other"], last["other"]) + PAIR_PAD)
        return ([w for w in ways[i] if w[0] <= own[1] and w[1] >= own[0]], [w for w in ways[1 - i] if w[0] <= across[1] and w[1] >= across[0]])

    def spread(mine, theirs):
        """Centre to centre, how far apart the two pads of one part are that both legs reach here; 0 if there are none."""
        far = [dist(pt(p[3].GetPosition()), pt(q[3].GetPosition())) for p in mine for q in theirs
               if p[3] is not None and q[3] is not None and B.ref_of[B.uid(p[3])] == B.ref_of[B.uid(q[3])]]
        return max(far) if far else 0.0

    free, at_pads, detour, wide, over = (0.0, ""), (0.0, ""), (0.0, ""), (0.0, ""), []
    for i, leg in enumerate(legs):
        s = judged[i]
        cut = stretches_of(s, lambda x: x["gap"] <= limit + 0.005)
        back = [k for k, c in enumerate(cut) if c[0]]
        print(f"    {leg['net']}:")
        if not back:
            print(f"        apart from end to end: {sum(c[3] for c in cut):.2f} mm")
            at_pads = max(at_pads, (sum(c[3] for c in cut), f"{leg['net']}, from end to end"))
            continue
        for end, fan in ((leg["start"], cut[:back[0]]), (leg["end"], cut[back[-1] + 1:])):
            length = sum(c[3] for c in fan)
            more = longer(s[fan[0][1]], s[fan[-1][2]]) if fan else 0.0
            print(f"        fan-out at {end}: {length:.2f} mm before the legs are together" + (f", {more:.2f} mm more than the shortest track between its ends, up to "
                  f"{max(x['view'] for c in fan for x in s[c[1]:c[2] + 1]):.2f} mm between the edges" if fan else ""))
            at_pads = max(at_pads, (length, f"{leg['net']}, the fan-out at {end}"))
        found = 0
        for k in range(back[0], back[-1] + 1):
            on, i0, i1, length = cut[k]
            if on or length < 0.05:
                continue
            found += 1
            part = s[i0:i1 + 1]
            (mine, theirs), gap = holding(i, part[0], part[-1]), max(x["view"] for x in part)
            names, more = mine + theirs, longer(part[0], part[-1])
            elsewhere = sum(x["d"] for x in part if not x["same"])
            far = spread(mine, theirs)
            where = f"{leg['net']}, {show(part[0]['p'])} to {show(part[-1]['p'])}"
            print(f"        apart {part[0]['layer']} {show(part[0]['p'])} to {show(part[-1]['p'])}: {length:.2f} mm, {more:.2f} mm more than the shortest track between its ends, up to {gap:.2f} mm between the edges"
                  + (f"; the other leg is nearest on another layer along {elsewhere:.2f} mm of it" if elsewhere > 0.005 else "")
                  + ("; at " + ", ".join(sorted({w[2] for w in names})) + (f"; both legs reach a pad of one part here, {far:.2f} mm apart, centre to centre" if far else "") if names else "; no pad or via there")
                  + (f"; then together for {cut[k + 1][3]:.2f} mm" if k + 1 < len(cut) else ""))
            if names:
                at_pads, detour = max(at_pads, (length, where)), max(detour, (more, where))
            else:
                free = max(free, (length, where))
            if gap > max(1.5, far):
                over.append(f"{gap:.2f} mm ({where}; " + (f"limit there {max(1.5, far):.2f} mm)" if far > 1.5 else "limit 1.5 mm)"))
            wide = max(wide, (gap, where))
        if not found:
            print("        nowhere apart between the fan-outs")
    print(f"    bumps: stretches away from pads and vias, between the fan-outs, where the gap is off the usual gap by more than a quarter (at least 0.05 mm)")
    off, added = max(0.25 * usual, 0.05), []
    for i, leg in enumerate(legs):
        s = judged[i]
        cut = stretches_of(s, lambda x: abs(x["gap"] - usual) <= off + 1e-9)
        back = [k for k, c in enumerate(cut) if c[0]]
        rows, small = [], 0.0
        for k in range(back[0], back[-1] + 1) if back else []:
            on, i0, i1, length = cut[k]
            if on or length < 0.15 or any(holding(i, s[i0], s[i1])):
                continue
            more = longer(s[i0], s[i1])
            if more >= 0.02:
                gap = max(x["view"] for x in s[i0:i1 + 1])
                rows.append((more, f"        {leg['net']} {s[i0]['layer']} {show(s[i0]['p'])} to {show(s[i1]['p'])}: {length:.2f} mm long, adds {more:.2f} mm; "
                                   f"gap up to {gap:.2f} mm, {gap / usual:.1f} times the usual" + (f"; then {cut[k + 1][3]:.2f} mm at the usual gap" if k + 1 < len(cut) else "")))
            elif more > 0:
                small += more
        added.append(sum(r[0] for r in rows) + small)
        print("\n".join(r[1] for r in rows) if rows else f"        {leg['net']}: none that adds length")
    less = min(added)
    print("    in sum, for the rule \"Pair kept together\":")
    print(f"        1. longest stretch apart with no pad or via there: {free[0]:.2f} mm" + (f" ({free[1]})" if free[1] else ""))
    print(f"        2. longest stretch apart at pads or vias, the fan-outs included: {at_pads[0]:.2f} mm" + (f" ({at_pads[1]})" if at_pads[1] else ""))
    print(f"           and the most that one leg adds there over the shortest track between the stretch's ends, the fan-outs left out: {detour[0]:.2f} mm" + (f" ({detour[1]})" if detour[0] >= 0.005 else ""))
    print(f"        3. widest gap in a stretch apart, the fan-outs left out: {wide[0]:.2f} mm" + (f" ({wide[1]})" if wide[1] else "")
          + ("; wider than 1.5 mm, and than the part's two pads there: " + "; ".join(over) if over else ""))
    print(f"        4. length added by bumps: {legs[0]['net']} {added[0]:.2f} mm, {legs[1]['net']} {added[1]:.2f} mm; the smaller is {100 * less / run:.1f}% of the run")


# ---- the two vias of a layer change of a pair
#
# Each via of one net is matched with the nearest via of the other, nearest pairs first; each match is a layer change
# of the pair. The layers a via joins are those on which a track of its net ends in the via (inside its land). On each
# layer both join, the direction in which a track leaves its via is that of its first straight piece at least as long
# as the track is wide, counted from its end in the via, even where that piece lies inside the via's land; shorter
# pieces, and arcs, are passed over. The pair's direction there is halfway between the two tracks' directions, and
# the offset is the distance between the two via centres measured along it.
def via_land(via, layer_number) -> float:
    return mm(via.GetWidth(layer_number))


def leaving(B: Board, via, net: str, layer: str):
    """How the track of `net` that ends in `via` on `layer` leaves it. -> None where no track ends in it there, else
    (direction in degrees or None, length of the piece, the piece's start and end, how many tracks leave it there)."""
    at, number = pt(via.GetPosition()), {B.layer(n): n for n in B.copper}[layer]
    radius = via_land(via, number) / 2 + 0.001
    segs = [s for s in B.segments if s["net"] == net and s["layer"] == layer]
    ends = sorted((min(dist(s["a"], at), dist(s["b"], at)), i) for i, s in enumerate(segs) if min(dist(s["a"], at), dist(s["b"], at)) <= radius)
    if not ends:
        return None

    def walk(first):
        s = segs[first]
        here = s["a"] if dist(s["a"], at) <= dist(s["b"], at) else s["b"]
        used, walked = set(), 0.0
        while True:
            used.add(first)
            there = s["b"] if key(here) == key(s["a"]) else s["a"]
            length = dist(here, there)
            if not s["arc"] and length >= s["width"] - 1e-6 and length > EPS:
                return heading(here, there), length, here, there, first
            walked += s["length"]
            nxt = [i for i, o in enumerate(segs) if i not in used and key(there) in (key(o["a"]), key(o["b"]))]
            if not nxt or walked > 10.0:
                return None, 0.0, here, there, None
            first, s, here = nxt[0], segs[nxt[0]], there

    found = walk(ends[0][1])
    tracks = {walk(i)[4] for _, i in ends} - {None}
    return found[:4] + (max(1, len(tracks)),)


def show_layer_changes(B: Board, net_a: str, net_b: str):
    ones = [v for v in B.vias if v["net"] == net_a]
    twos = [v for v in B.vias if v["net"] == net_b]
    print(f"Layer changes of the pair: each via of {net_a} matched with the nearest via of {net_b}, nearest pairs first")
    if not ones and not twos:
        print("    neither net has a via")
        return
    pairs, left_a, left_b = [], set(range(len(ones))), set(range(len(twos)))
    for d, i, j in sorted((dist(p["at"], q["at"]), i, j) for i, p in enumerate(ones) for j, q in enumerate(twos)):
        if i in left_a and j in left_b:
            pairs.append((d, ones[i], twos[j]))
            left_a.discard(i)
            left_b.discard(j)
    order = {B.layer(n): k for k, n in enumerate(B.copper)}
    number = {B.layer(n): n for n in B.copper}

    def joins(v, net):
        return sorted((l for l in v["layers"] if leaving(B, v["item"], net, l) is not None), key=lambda l: order[l])

    for d, p, q in sorted(pairs, key=lambda x: (x[1]["at"][1], x[1]["at"][0])):
        lp, lq = joins(p, net_a), joins(q, net_b)
        both = [l for l in lp if l in lq]
        lands = sorted({via_land(p["item"], number[l]) for l in (lp or p["layers"][:1])} | {via_land(q["item"], number[l]) for l in (lq or q["layers"][:1])})
        land_p = via_land(p["item"], number[(lp or p["layers"])[0]])
        land_q = via_land(q["item"], number[(lq or q["layers"])[0]])
        mean = (land_p + land_q) / 2
        print(f"    {net_a} via at {show(p['at'])} and {net_b} via at {show(q['at'])}: {d:.3f} mm apart centre to centre; "
              f"via lands {land_p:.3f} and {land_q:.3f} mm across (mean {mean:.3f} mm)" + (" (the lands differ from layer to layer: " + ", ".join(f"{x:.3f}" for x in lands) + " mm)" if len(lands) > 2 or (len(lands) == 2 and abs(land_p - land_q) < 1e-6) else ""))
        print(f"        the layers each joins (a track of its net ends in it): {net_a} {', '.join(lp) or 'none'}; {net_b} {', '.join(lq) or 'none'}"
              + ("" if lp == lq else "  (not the same layers)"))
        dx, dy = q["at"][0] - p["at"][0], q["at"][1] - p["at"][1]
        for layer in both:
            one, two = leaving(B, p["item"], net_a, layer), leaving(B, q["item"], net_b, layer)
            words = []
            for name, found in ((net_a, one), (net_b, two)):
                angle, length, start, end, count = found
                w = f"{name} leaves at {angle:.1f} degrees (its piece {show(start)} to {show(end)}, {length:.3f} mm)" if angle is not None else f"{name} has no straight piece as long as its track is wide"
                if count > 1:
                    w += f" [{count} tracks leave its via here; the one ending nearest its centre is taken]"
                words.append(w)
            line = f"        on {layer}: " + "; ".join(words)
            if one[0] is None or two[0] is None:
                print(line + "; no offset measured")
                continue
            u1 = (math.cos(math.radians(one[0])), math.sin(math.radians(one[0])))
            u2 = (math.cos(math.radians(two[0])), math.sin(math.radians(two[0])))
            sx, sy = u1[0] + u2[0], u1[1] + u2[1]
            spread = change(one[0], two[0])
            if math.hypot(sx, sy) < 1e-6:
                print(line + "; they leave in opposite directions, so there is no direction halfway between them")
                continue
            t = (sx / math.hypot(sx, sy), sy / math.hypot(sx, sy))
            offset = abs(dx * t[0] + dy * t[1])
            print(line)
            print(f"            the pair's direction {math.degrees(math.atan2(t[1], t[0])):.1f} degrees ({spread:.1f} degrees between the two); "
                  f"offset of the two via centres along it {offset:.3f} mm ({offset / mean:.2f} mean lands)")
    for net, vias, left in ((net_a, ones, left_a), (net_b, twos, left_b)):
        for i in sorted(left):
            v = vias[i]
            print(f"    {net} via at {show(v['at'])} has no partner left (joins {', '.join(joins(v, net)) or 'no layer with a track'})")
    print("    (Directions are in degrees from the +x direction, turning towards +y, which is down on the screen. A via of a")
    print("    part's pad, such as a receptacle pin, is a pad and is not listed.)")


# ---- turns between full segments
#
# The segments of one net on one layer are joined end to end into chains. A chain ends where one, or three or more,
# segment ends meet: a pad, a via or a loose end where the track stops, or a branch. Where just two segment ends meet,
# the chain goes on, also inside a pad or at a via. Along a chain a segment at least as long as the track is wide is a
# full segment, a shorter one a short segment (general-preferences.md, How to measure, "Sharp corners"). The turn
# between two full segments that follow each other is their change of direction, from the one to the other, across
# the short segments between them. An arc's direction at each end is its tangent there, so an arc itself is never a turn.
DIAGONAL = 0.4                               # track widths: a short segment this long or longer can take up a turn
TURN = 89.0                                  # degrees: a turn within one degree of 90, or more, counts as 90 or more
CURVE = 44.0                                 # degrees: a joint within one degree of 45, or more, counts as 45 or more


def heading(a, b) -> float:
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def change(h1: float, h2: float) -> float:
    """The change of direction from heading h1 to heading h2: 0 is straight on, 90 a right angle, 180 back."""
    return abs((h2 - h1 + 180.0) % 360.0 - 180.0)


def arc_headings(start, mid, end) -> tuple:
    """The headings of an arc at its start and at its end, travelling from start to end: its tangents there."""
    ax, ay, bx, by, cx, cy = *start, *mid, *end
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-12:
        return heading(start, end), heading(start, end)
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay) + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx) + (cx * cx + cy * cy) * (bx - ax)) / d
    a0, a1, a2 = (math.atan2(p[1] - uy, p[0] - ux) for p in (start, mid, end))
    sweep = (a2 - a0) % (2 * math.pi)
    turning = 90.0 if (a1 - a0) % (2 * math.pi) <= sweep else -90.0     # which way round the arc goes
    return math.degrees(a0) + turning, math.degrees(a2) + turning


def chain_piece(s, forward: bool) -> dict:
    a, b = (s["a"], s["b"]) if forward else (s["b"], s["a"])
    if s["arc"]:
        h0, h1 = arc_headings(s["a"], pt(s["item"].GetMid()), s["b"])
        h0, h1 = (h0, h1) if forward else (h1 + 180.0, h0 + 180.0)
    else:
        h0 = h1 = heading(a, b)
    return {"seg": s, "a": a, "b": b, "length": s["length"], "width": s["width"], "h0": h0, "h1": h1,
            "short": s["length"] < s["width"]}


def chains_of(segs: list) -> list:
    """The segments of one net on one layer joined end to end, as lists of pieces in order along the track."""
    at = {}
    for i, s in enumerate(segs):
        for p in (s["a"], s["b"]):
            at.setdefault(key(p), []).append(i)
    used, out = set(), []

    def walk(k, i):
        chain = []
        while True:
            s = segs[i]
            forward = key(s["a"]) == k
            chain.append(chain_piece(s, forward))
            used.add(i)
            k = key(s["b"] if forward else s["a"])
            ends = at[k]
            if len(ends) != 2:
                return chain
            i = ends[1] if ends[0] == i else ends[0]
            if i in used:
                return chain
    for k, ends in at.items():                                     # from every end and branch
        for i in ends:
            if len(ends) != 2 and i not in used:
                out.append(walk(k, i))
    for k, ends in at.items():                                     # what is left are closed rings
        for i in ends:
            if i not in used:
                out.append(walk(k, i))
    return out


def full_turns(chain: list) -> list:
    """Every turn of 90 degrees or more (TURN) from one full segment to the next along a chain."""
    full = [i for i, p in enumerate(chain) if not p["short"]]
    found = []
    for i, j in zip(full, full[1:]):
        before, after = chain[i], chain[j]
        angle = change(before["h1"], after["h0"])
        if angle < TURN:
            continue
        shorts = chain[i + 1:j]
        joints = [change(chain[k]["h1"], chain[k + 1]["h0"]) for k in range(i, j)]
        points = [chain[k]["b"] for k in range(i, j)]
        kept = [before] + [p for p in shorts if p["length"] >= DIAGONAL * p["width"]] + [after]
        left = [change(p["h1"], q["h0"]) for p, q in zip(kept, kept[1:])]
        middle = shorts[len(shorts) // 2] if shorts else None
        where = ((middle["a"][0] + middle["b"][0]) / 2, (middle["a"][1] + middle["b"][1]) / 2) if middle else before["b"]
        found.append({"turn": angle, "before": before, "after": after, "shorts": shorts, "joints": joints, "points": points,
                      "where": where, "left": left, "diagonal": bool(shorts) and all(x < TURN for x in left),
                      "curve": bool(shorts) and all(x < CURVE for x in joints)})
    return found


def edge_gap(ring: list, point) -> float:
    """The distance from a point to the nearest edge of a closed ring of points."""
    best = math.inf
    for a, b in zip(ring, ring[1:] + ring[:1]):
        span = dist(a, b) ** 2
        t = 0.0 if span < 1e-18 else max(0.0, min(1.0, ((point[0] - a[0]) * (b[0] - a[0]) + (point[1] - a[1]) * (b[1] - a[1])) / span))
        best = min(best, dist(point, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))))
    return best


def own_copper(B: Board, net: str, layer: str, point) -> tuple:
    """How far a point lies inside (+) or outside (-) the copper of the nearest pad or via of the net on a layer.
    -> (mm, what) or (None, None) where the net has no pad or via on the layer."""
    best, number, v = (None, None), next(l for l in B.copper if B.layer(l) == layer), vec(point)
    for ref, pad in B.pads:
        if pad.GetNetname() == net and pad.IsOnLayer(number):
            shape = poly_of(pad, number)
            depth = min(edge_gap(ring, point) for k in range(shape.OutlineCount()) for ring in rings_of(shape, k))
            depth = depth if shape.Contains(v) else -depth
            if best[0] is None or depth > best[0]:
                best = (depth, f"pad {B.label[B.uid(pad)]}")
    for via in B.vias:
        if via["net"] == net and layer in via["layers"]:
            depth = via["item"].GetWidth(number) / 2e6 - dist(point, via["at"])
            if best[0] is None or depth > best[0]:
                best = (depth, f"via at {show(via['at'])}")
    return best


def show_turns(B: Board, segs: list):
    """The turns between full segments, for `angles`."""
    by = {}
    for s in segs:
        if s["length"] >= EPS:
            by.setdefault((s["net"], s["layer"]), []).append(s)
    turns = []
    for (net, layer), mine in sorted(by.items()):
        for chain in chains_of(mine):
            turns += [dict(t, net=net, layer=layer) for t in full_turns(chain)]
    print(f"Turns between full segments, measured across the short segments between them (a full segment is at least as long as "
          f"the track is wide): {len(turns)} of {TURN:g} degrees or more" + (":" if turns else ""))
    left = 0
    for t in turns:
        net, layer, before, after = t["net"], t["layer"], t["before"], t["after"]
        inside = [own_copper(B, net, layer, p) for p in t["points"]]
        deepest = max((x for x in inside if x[0] is not None), key=lambda x: x[0], default=(None, None))
        in_own = deepest[0] is not None and deepest[0] >= 0
        left += not (t["diagonal"] or t["curve"] or in_own)
        print(f"        {net} {layer} at {show(t['where'])}: {t['turn']:.1f} degrees between full segments of {before['length']:.3f} and "
              f"{after['length']:.3f} mm, track {before['width']:.3f} mm wide (diagonal: {'yes' if t['diagonal'] else 'no'}; "
              f"curve: {'yes' if t['curve'] else 'no'}; joint inside own pad or via: {'yes' if in_own else 'no'})")
        if len(t["shorts"]) > 3:                                   # a chain of short segments: in short
            lengths, widths = [p["length"] for p in t["shorts"]], [p["length"] / p["width"] for p in t["shorts"]]
            print(f"            {len(t['shorts'])} short segments between, {min(lengths):.3f} to {max(lengths):.3f} mm ({min(widths):.2f} to "
                  f"{max(widths):.2f} widths); their joints turn by {min(t['joints']):.1f} to {max(t['joints']):.1f} degrees")
            print(f"            leaving out short segments under {DIAGONAL:g} widths, the largest joint turns by {max(t['left']):.1f} degrees")
        elif t["shorts"]:
            sizes = ", ".join(f"{p['length']:.3f} mm ({p['length'] / p['width']:.2f} widths)" for p in t["shorts"])
            print(f"            short segments between: {sizes}; joints turn by " + ", ".join(f"{x:.1f}" for x in t["joints"]) + " degrees")
            print(f"            leaving out short segments under {DIAGONAL:g} widths, the joints turn by " + ", ".join(f"{x:.1f}" for x in t["left"]) + " degrees")
        if deepest[0] is None:
            print(f"            {net} has no pad or via on {layer}")
        elif in_own:
            print(f"            a joint lies {deepest[0]:.3f} mm inside the copper of {deepest[1]}")
        else:
            print(f"            no joint lies inside the copper of a pad or via of {net}; the nearest joint is {-deepest[0]:.3f} mm outside {deepest[1]}")
    if turns:
        print(f"    Of these {len(turns)}, not taken up by a diagonal of at least {DIAGONAL:g} widths, a curve, or a joint inside the copper "
              f"of a pad or via of the track's own net: {left}")
    print(f"    (A diagonal: once the short segments under {DIAGONAL:g} track widths are left out, no joint turns by {TURN:g} degrees or more. "
          f"A curve: short segments none of whose joints turns by {CURVE:g} degrees or more. "
          "Not measured across: a point where three or more segment ends meet, a change of layer, short segments at the end of a track.)")


def cmd_angles(B: Board, a):
    nets = B.nets(a.nets) if a.nets else None
    segs = [s for s in B.segments if nets is None or s["net"] in nets]
    straight = [s for s in segs if not s["arc"] and s["length"] >= EPS]
    arcs = [s for s in segs if s["arc"]]
    print(f"Tracks{' of ' + ', '.join(nets) if nets else ' (all on the board)'}: {len(straight)} straight segments, {len(arcs)} arcs"
          + (f" ({sum(s['length'] for s in arcs):.2f} mm curved)" if arcs else ""))
    classes, odd = {}, []
    for s in straight:
        angle = direction(s["a"], s["b"])
        if off_octolinear(angle) <= OCTO:
            name = {0: "horizontal", 45: "45 degrees (down to the right)", 90: "vertical", 135: "45 degrees (up to the right)"}[int(round(angle / 45.0)) % 4 * 45]
            entry = classes.setdefault(name, [0, 0.0])
            entry[0] += 1
            entry[1] += s["length"]
        else:
            odd.append((s, angle))
    for name in ("horizontal", "vertical", "45 degrees (down to the right)", "45 degrees (up to the right)"):
        if name in classes:
            print(f"    {name}: {classes[name][0]} segments, {classes[name][1]:.2f} mm")
    print(f"    in no such direction (more than {OCTO:g} degrees off): {len(odd)}" + ("" if odd else " segments"))
    for s, angle in odd:
        print(f"        {s['net']} {s['layer']} {show(s['a'])} to {show(s['b'])}: {s['length']:.2f} mm at {angle:.1f} degrees")
    # bends: where two segment ends of one net meet on a layer
    ends = {}
    for s in straight:
        ends.setdefault((s["net"], s["layer"], key(s["a"])), []).append((s, s["b"], s["a"]))
        ends.setdefault((s["net"], s["layer"], key(s["b"])), []).append((s, s["a"], s["b"]))
    counts, sharp, junctions = {}, [], 0
    for (net, layer, _), meet in sorted(ends.items()):
        if len(meet) > 2:
            junctions += 1
        if len(meet) != 2:
            continue
        (s1, far1, at), (s2, far2, _) = meet
        angle = turn(far1, at, far2)
        if angle < 0.5:
            continue
        name = "45" if abs(angle - 45) <= 1 else "90" if abs(angle - 90) <= 1 else "more than 90" if angle > 91 else "other"
        counts[name] = counts.get(name, 0) + 1
        if angle >= 89 or name == "other":
            inside = [f"{ref}.{pad.GetNumber()}" for ref, pad in B.pads if pad.GetNetname() == net and layer in B.pad_layers(pad) and pad.HitTest(vec(at), 0)]
            where = f", inside pad {inside[0]}" if inside else ", at a via" if any(v["net"] == net and key(v["at"]) == key(at) for v in B.vias) else ""
            words = f"the track turns by {angle:.0f} degrees" if angle >= 89 else f"an odd turn of {angle:.1f} degrees"
            sharp.append(f"        {net} {layer} at {show(at)}{where}: {words} (segments of {s1['length']:.2f} and {s2['length']:.2f} mm)")
    print(f"Bends, where two segments of a net meet end to end on a layer: turns of 45 degrees: {counts.get('45', 0)}; of 90 degrees: {counts.get('90', 0)}; "
          f"of more than 90: {counts.get('more than 90', 0)}; of another angle: {counts.get('other', 0)}")
    print("\n".join(sharp) if sharp else "        no turn of 90 degrees or more, and no odd angle")
    print(f"    (Not counted as bends: {junctions} points where three or more segment ends meet, and a change of layer at a via.)")
    show_turns(B, segs)
    if a.no_zones:
        return
    print("Zone outlines, as drawn (the filled copper inside can differ where it keeps clear of other copper):")
    zones = [z for z in B.zones if nets is None or z.GetNetname() in nets]
    if not zones:
        print("    no zones" + (" on these nets" if nets else ""))
    for zone in zones:
        outline = zone.Outline()
        layers = ", ".join(B.layer(l) for l in B.copper if zone.IsOnLayer(l))
        label = "keep-out area, no copper" if zone.GetIsRuleArea() else f"net {zone.GetNetname() or '(none)'}"
        for index in range(outline.OutlineCount()):
            chain = outline.Outline(index)
            points = [pt(chain.CPoint(i)) for i in range(chain.PointCount())]
            if len(points) > 1 and dist(points[0], points[-1]) < EPS:
                points.pop()
            edges_odd, corners = [], {}
            n = len(points)
            for i in range(n):
                before, here, after = points[i - 1], points[i], points[(i + 1) % n]
                angle = direction(here, after)
                if off_octolinear(angle) > OCTO:
                    edges_odd.append(f"            edge {show(here)} to {show(after)} at {angle:.1f} degrees")
                bend = turn(before, here, after)
                name = "45" if abs(bend - 45) <= 1 else "90" if abs(bend - 90) <= 1 else "more than 90" if bend > 91 else "straight" if bend < 1 else "other"
                corners.setdefault(name, []).append((here, bend))
            print(f"    {B.zone_name(zone)}, {label}, on {layers}: {n} corners")
            print(f"        edges not horizontal, vertical or at 45 degrees: {len(edges_odd)}")
            if edges_odd:
                print("\n".join(edges_odd))
            print("        corners where the edge turns by 45 degrees (the edges meet at 135): " + str(len(corners.get("45", []))))
            for name, words in (("90", "by 90 degrees (the edges meet at 90)"), ("more than 90", "by more than 90 degrees (sharper than a right angle)"), ("other", "by another angle")):
                found = corners.get(name, [])
                print(f"        corners where the edge turns {words}: {len(found)}" + (": " + ", ".join(f"{show(p)}" + (f" {b:.0f}" if name != "90" else "") for p, b in found) if found else ""))


# ---- the zone fill under a net's tracks
#
# Each track's copper, its full width with the round ends KiCad draws, is set against the filled copper of the zones
# on every other copper layer, with KiCad's own polygon operations: the area of the track that has fill under it,
# for each net of the zones, and the area that has none. Nothing is sampled, so a void narrower than any step, or
# one beside the middle of the track, is seen.
TINY = 1e-5                                  # mm2: a bare patch smaller than this is the rounding of curves, not a void
THIN = 0.005                                 # mm: nor is one narrower than this across the track (curves are drawn to 0.002)


def stadium(a, b, width):
    """The copper of a straight piece of track as KiCad draws it: the full width, with round ends."""
    shape, r = pcbnew.SHAPE_POLY_SET(), width * 1e6 / 2
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    half = max(4, int(math.ceil(math.pi / (2 * math.acos(1 - FINE / r))))) if r > FINE else 4
    shape.NewOutline()
    for centre, start in ((b, ang - math.pi / 2), (a, ang + math.pi / 2)):
        for i in range(half + 1):
            phi = start + math.pi * i / half
            shape.Append(int(round(centre[0] * 1e6 + r * math.cos(phi))), int(round(centre[1] * 1e6 + r * math.sin(phi))))
    return shape


def rings_of(shape, index) -> list:
    """The outline of one polygon of a shape and its holes, each a list of points in mm."""
    chains = [shape.Outline(index)] + [shape.Hole(index, j) for j in range(shape.HoleCount(index))]
    return [[pt(c.CPoint(k)) for k in range(c.PointCount())] for c in chains]


def across(rings, t) -> float:
    """How much of the line across the track at t lies inside the rings (an outline and its holes, as (t, s) points)."""
    cuts = []
    for ring in rings:
        for (t1, s1), (t2, s2) in zip(ring, ring[1:] + ring[:1]):
            if (t1 - t) * (t2 - t) < 0:
                cuts.append(s1 + (s2 - s1) * (t - t1) / (t2 - t1))
    cuts.sort()
    return sum(cuts[i + 1] - cuts[i] for i in range(0, len(cuts) - 1, 2))


def profile(shape, index, p, q, width) -> tuple:
    """How wide one polygon of a shape is across the straight piece of track p-q, along the piece.
    -> (first, last, widest, whole): first and last in mm along the piece, the widest it is across the track, and the
    length along the piece, between its two ends, over which it covers the whole width (to within FULL). Between two
    corners of the polygon its width across changes linearly, so both are found exactly, without samples."""
    length = dist(p, q)
    u = ((q[0] - p[0]) / length, (q[1] - p[1]) / length)
    rings = [[((x - p[0]) * u[0] + (y - p[1]) * u[1], (x - p[0]) * -u[1] + (y - p[1]) * u[0]) for x, y in ring] for ring in rings_of(shape, index)]
    ts = sorted({round(t, 7) for ring in rings for t, _ in ring})
    widest = whole = 0.0
    need = width - FULL
    for t1, t2 in zip(ts, ts[1:]):
        e = (t2 - t1) * 1e-3
        if e <= 0:
            continue
        w1, w2 = across(rings, t1 + e), across(rings, t2 - e)
        widest = max(widest, w1, w2, across(rings, (t1 + t2) / 2))
        lo, hi = max(t1, 0.0), min(t2, length)            # the round ends never have the whole width
        if hi <= lo:
            continue
        slope = (w2 - w1) / (t2 - t1 - 2 * e)
        fa, fb = w1 + slope * (lo - t1 - e), w1 + slope * (hi - t1 - e)
        if fa >= need and fb >= need:
            whole += hi - lo
        elif fa >= need:
            whole += (hi - lo) * (fa - need) / (fa - fb)
        elif fb >= need:
            whole += (hi - lo) * (fb - need) / (fb - fa)
    return ts[0], ts[-1], widest, whole


def bare_places(p, q, width, cover) -> list:
    """Where a straight piece of track p-q has no `cover` under it. -> [(from, to, widest, whole, patch)]: from and to in
    mm along the piece, the widest the bare patch is across the track, the length over which it is bare across the
    whole width, and the patch itself."""
    length = dist(p, q)
    bare = stadium(p, q, width)
    bare.BooleanSubtract(cover)
    out = []
    for index in range(bare.OutlineCount()):
        if bare.UnitSet(index).Area() / 1e12 < TINY:
            continue
        first, last, widest, whole = profile(bare, index, p, q, width)
        if widest < THIN:
            continue
        lo, hi = min(max(first, 0.0), length), max(min(last, length), 0.0)
        out.append((lo, max(lo, hi), widest, whole, bare.UnitSet(index)))
    return sorted(out, key=lambda x: x[:4])


# ---- what lies at a bare place
#
# A track is off its plane only where no plane copper lies across its whole width (general-preferences.md, "Plane
# under a track"). The clearance holes of the track's own vias and pads count as plane copper there, and so do those
# of its pair partner (the net of the same name with _P and _N, or + and -, swapped) and of every --own net. A hole is
# the item's copper on the plane's layer (a via's land, or its drill where that layer has no land; a pad, or its drill
# hole), grown by the gap the saved fill keeps from that copper: the distance to the nearest fill on the layer, but
# no more than the clearance the zones there and the item's own rules give, so that an item standing in a wider
# opening does not fill the opening.
SLACK = 0.005                                # mm: KiCad draws a hole in a fill up to its "maximum error" outside the true curve (0.005 mm unless the board sets another)
BESIDE = 0.02                                # mm: a hole, a track or a fill this close to a bare place bounds it
FULL = 1e-5                                  # mm: a line across the track this much short of its width still meets copper


def partner(net: str):
    """The other net of a pair, by name: _P and _N, or + and -, at the end."""
    for one, other in (("_P", "_N"), ("_N", "_P"), ("+", "-"), ("-", "+")):
        if net.endswith(one):
            return net[: -len(one)] + other
    return None


def circle(centre, radius):
    """A circle as a polygon that lies outside the true circle by at most FINE."""
    r = radius * 1e6
    n = max(16, int(math.ceil(math.pi / math.acos(1 - FINE / r)))) if r > FINE else 16
    big = r / math.cos(math.pi / n)
    shape = pcbnew.SHAPE_POLY_SET()
    shape.NewOutline()
    for i in range(n):
        phi = 2 * math.pi * i / n
        shape.Append(int(round(centre[0] * 1e6 + big * math.cos(phi))), int(round(centre[1] * 1e6 + big * math.sin(phi))))
    return shape


def shape_gap(one, two) -> float:
    """The shortest distance between two shapes, in mm: 0 where they touch or overlap, inf if one is empty. The
    shortest distance between two polygons runs from a corner of one of them, so the corners of both are tried."""
    if not one.OutlineCount() or not two.OutlineCount():
        return math.inf
    both = pcbnew.SHAPE_POLY_SET(one)
    both.BooleanIntersection(two)
    if both.Area() > 0:
        return 0.0
    best = math.inf
    for this, that in ((one, two), (two, one)):
        for i in range(this.OutlineCount()):
            for chain in [this.Outline(i)] + [this.Hole(i, j) for j in range(this.HoleCount(i))]:
                for k in range(chain.PointCount()):
                    best = min(best, that.SquaredDistance(chain.CPoint(k)))
    return math.sqrt(best) / 1e6


def rectangle(box, margin):
    shape = pcbnew.SHAPE_POLY_SET()
    shape.NewOutline()
    for x, y in ((box[0] - margin, box[1] - margin), (box[2] + margin, box[1] - margin), (box[2] + margin, box[3] + margin), (box[0] - margin, box[3] + margin)):
        shape.Append(int(round(x * 1e6)), int(round(y * 1e6)))
    return shape


class FillLayer:
    """The zone fill on one copper layer within a box, as saved, and the vias, pads and tracks that cut it."""

    def __init__(self, B: Board, number, box):
        self.B, self.number, self.name, self.box = B, number, B.layer(number), box
        clip = rectangle(box, 0)
        self.by_net, self.outlines, self.rules, self.relief, self.connection, self.thin = {}, {}, pcbnew.SHAPE_POLY_SET(), {}, {}, 0.0
        clearances = []
        for zone in B.zones:
            if not zone.IsOnLayer(number):
                continue
            if zone.GetIsRuleArea():
                if zone.GetDoNotAllowZoneFills():
                    self.rules.Append(pcbnew.SHAPE_POLY_SET(zone.Outline()))
                continue
            name = zone.GetNetname() or "(no net)"
            shape = pcbnew.SHAPE_POLY_SET()
            shape.Append(zone.GetFilledPolysList(number))
            shape.BooleanIntersection(clip)
            self.by_net.setdefault(name, pcbnew.SHAPE_POLY_SET()).Append(shape)
            self.outlines.setdefault(name, pcbnew.SHAPE_POLY_SET()).Append(pcbnew.SHAPE_POLY_SET(zone.Outline()))
            local = zone.GetLocalClearance()
            if local:
                clearances.append(mm(local))
            self.relief[name] = max(self.relief.get(name, 0.0), mm(zone.GetThermalReliefGap()))
            self.connection.setdefault(name, zone.GetPadConnection())
            self.thin = max(self.thin, mm(zone.GetMinThickness()))
        self.all = pcbnew.SHAPE_POLY_SET()
        for shape in list(self.by_net.values()) + list(self.outlines.values()):
            shape.Simplify()
        for shape in self.by_net.values():
            self.all.Append(shape)
        self.all.Simplify()
        self.rules.Simplify()
        self.clearance = max(clearances, default=0.0)
        self.items, self.gaps, self.stale = [], {}, 0
        self.slack = mm(B.board.GetDesignSettings().m_MaxError) or SLACK
        for v in B.vias:
            if v["item"].IsOnLayer(number):
                self.items.append(("via", v["item"], v["net"]))
        for _, pad in B.pads:
            if pad.IsOnLayer(number) or pad.HasHole():
                self.items.append(("pad", pad, pad.GetNetname()))
        for s in B.segments:
            if s["layer_id"] == number:
                self.items.append(("track", s["item"], s["net"]))
        self.items = [(kind, item, net, kicad_box(item.GetBoundingBox())) for kind, item, net in self.items]
        self.items = [x for x in self.items if box_gap(x[3], box) <= 0]

    def overlapped(self) -> int:
        """How many vias of other nets the fill as saved overlaps here: a fill saved before they were placed."""
        if not hasattr(self, "_overlapped"):
            self._overlapped = sum(1 for kind, item, net, _ in self.items if kind == "via" and self.hole(kind, item, net)[3] == "stale")
        return self._overlapped

    def copper(self, kind, item):
        """The item's copper on this layer, or the hole it drills through it where it has no copper there.
        -> (shape, centre and radius for a round one, or None)"""
        if kind == "via":
            at = pt(item.GetPosition())
            r = mm(item.GetWidth(self.number)) / 2 if item.FlashLayer(self.number) else mm(item.GetDrillValue()) / 2
            return circle(at, r), (at, r)
        if kind == "pad" and not (item.IsOnLayer(self.number) and item.FlashLayer(self.number)):
            shape = pcbnew.SHAPE_POLY_SET()
            item.TransformHoleToPolygon(shape, 0, FINE, pcbnew.ERROR_INSIDE)
            return shape, None
        return poly_of(item, self.number), None

    def near(self, shape, margin):
        """The fill within margin of a shape's box: a small piece to measure against."""
        piece = pcbnew.SHAPE_POLY_SET(self.all)
        piece.BooleanIntersection(rectangle(kicad_box(shape.BBox()), margin))
        return piece

    def hole(self, kind, item, net):
        """-> (the item's copper, its round form or None, the gap the fill keeps round it, what the gap is): the gap is
        None where the fill of the item's own net joins it solidly; a thermal-relief gap where it joins by spokes."""
        k = (kind, item.m_Uuid.AsString())
        if k in self.gaps:
            return self.gaps[k]
        copper, round_ = self.copper(kind, item)
        found = None
        own = self.by_net.get(net) if net else None
        joined = own is not None and (own.SquaredDistance(vec(round_[0])) <= ((round_[1] + 0.005) * 1e6) ** 2 if round_
                                      else shape_gap(copper, self.near_net(own, copper)) < 0.005)
        if joined:
            local = item.GetLocalZoneConnection() if kind == "pad" else pcbnew.ZONE_CONNECTION_INHERITED
            how = local if local != pcbnew.ZONE_CONNECTION_INHERITED else self.connection.get(net, pcbnew.ZONE_CONNECTION_FULL)
            if kind == "pad" and (how == pcbnew.ZONE_CONNECTION_THERMAL or (how == pcbnew.ZONE_CONNECTION_THT_THERMAL and item.HasHole())):
                found = (copper, round_, self.relief.get(net, 0.0), "relief")
            else:
                found = (copper, round_, None, "joined")
        else:
            # the zones' own clearance is saved in the board; an item's rules come from the project file, which a
            # board may have lost (then KiCad's defaults stand in), so they count only where no zone has its own
            rules = self.clearance or mm(item.GetOwnClearance(self.number))
            if round_:
                measured = math.sqrt(self.all.SquaredDistance(vec(round_[0]))) / 1e6 - round_[1] if self.all.OutlineCount() else math.inf
                overlaps = measured < -0.005
            else:
                measured = shape_gap(copper, self.near(copper, rules + 0.5))
                overlaps = measured == 0
            if overlaps:                          # fill saved before the item was placed, and not filled again
                self.stale += 1
                found = (copper, round_, rules, "stale")
            else:
                found = (copper, round_, max(0.0, min(measured, rules)), "hole")
        self.gaps[k] = found
        return found

    @staticmethod
    def near_net(fill, shape):
        piece = pcbnew.SHAPE_POLY_SET(fill)
        piece.BooleanIntersection(rectangle(kicad_box(shape.BBox()), 0.5))
        return piece

    def grown(self, kind, item, net, slack=None):
        """The item's hole in the fill as a shape: its copper grown by the gap, and by the most that KiCad draws a hole
        outside its true curve, so that it covers the hole the fill has; or None where it has no hole."""
        copper, round_, gap, what = self.hole(kind, item, net)
        if gap is None:
            return None
        slack = self.slack if slack is None else slack
        if round_:
            return circle(round_[0], round_[1] + gap + slack)
        shape = pcbnew.SHAPE_POLY_SET(copper)
        if gap + slack > 0:
            shape.Inflate(int(round((gap + slack) * 1e6)), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, FINE)
        return shape

    def own_holes(self, nets: set):
        """The holes of the vias and pads of these nets, as one shape."""
        shape = pcbnew.SHAPE_POLY_SET()
        for kind, item, net, _ in self.items:
            if kind != "track" and net in nets:
                g = self.grown(kind, item, net)
                if g is not None:
                    shape.Append(g)
        shape.Simplify()
        return shape


def item_name(B: Board, kind, item) -> str:
    if kind == "via":
        return f"via at {show(pt(item.GetPosition()))}"
    if kind == "pad":
        return f"pad {B.label[B.uid(item)]}"
    return f"track {show(pt(item.GetStart()))} to {show(pt(item.GetEnd()))}"


def nearest_pad(B: Board, net: str, at) -> str:
    pads = [(dist(at, pt(p.GetPosition())), B.label[B.uid(p)]) for _, p in B.pads if net and p.GetNetname() == net]
    if not pads:
        return "no pad on its net"
    d, name = min(pads)
    return f"nearest pad of its net {name}, {d:.2f} mm away"


def what_opens(B: Board, L: FillLayer, place, mine, own: set, cover_nets: set, piece=None, width=None) -> list:
    """What lies at a bare place on the plane's layer. place: the bare patch; mine: the copper of the track or pad it
    is under; piece and width: the straight piece of track, to say how far a hole reaches across it.
    -> [(kind, words)]: kind is own, hole, relief, track, other fill, split, edge, rule or nothing."""
    out = []
    box = kicad_box(place.BBox())
    reach_out = max(L.clearance, max(L.relief.values(), default=0.0)) + 0.5
    zoned = pcbnew.SHAPE_POLY_SET()                  # a hole is cut only where a zone's outline lies
    for shape in L.outlines.values():
        zoned.Append(shape)
    zoned.Simplify()
    for kind, item, net, ibox in L.items:
        if box_gap(ibox, box) > reach_out:
            continue
        copper, round_, gap, what = L.hole(kind, item, net)
        if gap is None:
            continue
        if round_:
            d = math.sqrt(place.SquaredDistance(vec(round_[0]))) / 1e6 - round_[1]
            inside = zoned.OutlineCount() and math.sqrt(zoned.SquaredDistance(vec(round_[0]))) / 1e6 - round_[1] <= gap
        else:
            d = shape_gap(copper, place)
            inside = zoned.OutlineCount() and shape_gap(copper, zoned) <= gap
        if d > gap + L.slack + BESIDE or not inside:
            continue
        name = f"{item_name(B, kind, item)} on {net or '(no net)'}"
        if kind != "track" and net in own:
            out.append(("own", f"the hole of {name} (counted as plane copper)"))
            continue
        if what == "relief":
            out.append(("relief", f"the thermal-relief gap of {gap:.3f} mm round {name}"))
            continue
        if kind == "track":
            out.append(("track", f"a track of {net or '(no net)'} in {L.name} ({show(pt(item.GetStart()))} to {show(pt(item.GetEnd()))}), {gap:.3f} mm of fill kept from it"))
            continue
        if round_:
            apart = math.sqrt(mine.SquaredDistance(vec(round_[0]))) / 1e6 - round_[1] if mine.SquaredDistance(vec(round_[0])) > 0 else -round_[1]
        else:
            apart = shape_gap(copper, mine)
        words = f"the hole of {name}: its copper {apart:.3f} mm from the copper above" if apart > 0 else f"the hole of {name}: its copper overlaps the copper above in plan view"
        words += f", hole {gap:.3f} mm round it" + (" (the fill as saved overlaps its copper: the gap is the zones' clearance)" if what == "stale" else "")
        if piece is not None:
            grown = L.grown(kind, item, net, 0.0)
            grown.BooleanIntersection(stadium(piece[0], piece[1], width))
            deep = max((profile(grown, i, piece[0], piece[1], width)[2] for i in range(grown.OutlineCount())), default=0.0)
            words += f", reaching {deep:.3f} mm across the track" if deep > 0 else ", not reaching under the track"
        elif apart > 0:
            words += f", reaching {gap - apart:.3f} mm in past the edge of the copper above" if gap > apart else ", not reaching under the copper above"
        if kind == "via":
            words += f"; {nearest_pad(B, net, round_[0])}"
        out.append(("hole", words))
    bounding = []
    for net, fill in sorted(L.by_net.items()):
        if net in cover_nets:
            if shape_gap(place, fill) <= BESIDE:
                bounding.append(net)
            continue
        under = pcbnew.SHAPE_POLY_SET(place)
        under.BooleanIntersection(fill)
        if under.Area() / 1e12 > TINY:
            out.append(("other fill", f"fill of {net} in {L.name} under {under.Area() / 1e12:.4f} mm2 of it"))
    if len(bounding) > 1:
        out.append(("split", f"fill of {' and of '.join(bounding)} on either side: a split between them"))
    outline = pcbnew.SHAPE_POLY_SET()
    for net in cover_nets:
        if net in L.outlines:
            outline.Append(L.outlines[net])
    outline.Simplify()
    beyond = pcbnew.SHAPE_POLY_SET(place)
    beyond.BooleanSubtract(outline)
    if beyond.Area() / 1e12 > TINY:
        out.append(("edge", f"{beyond.Area() / 1e12:.4f} mm2 of it outside the outline of every zone of {' or '.join(sorted(cover_nets)) or 'any net'} on {L.name}: the plane's edge, or an opening in its outline"))
    if L.rules.OutlineCount():
        kept = pcbnew.SHAPE_POLY_SET(place)
        kept.BooleanIntersection(L.rules)
        if kept.Area() / 1e12 > TINY:
            out.append(("rule", f"a rule area that keeps fill out of {L.name} over {kept.Area() / 1e12:.4f} mm2 of it"))
    if not out:
        out.append(("nothing", f"no hole, track, edge or rule area: the fill leaves this out by itself (a piece narrower than the zone's minimum width of {L.thin:.3f} mm, or an island it removed)"))
    return out


def summed_up(found: list) -> str:
    kinds = [k for k, _ in found]
    others = [k for k in kinds if k not in ("own",)]
    if "own" in kinds and not others:
        return "nothing opens the plane here but the clearance holes of the track's own vias and pads (and its partner's): a strip the fill leaves out at their rim"
    if others and all(k == "hole" for k in others):
        n = len(others)
        return "of the holes of other nets, only this one opens the plane here" if n == 1 else f"the holes of {n} vias and pads of other nets open the plane here, and nothing else"
    return ""


def pct(part: float, whole: float) -> str:
    if part <= TINY:
        return "0%"
    if whole - part <= TINY:
        return "100%"
    v = 100 * part / whole
    return "<0.01%" if v < 0.005 else ">99.99%" if v >= 99.995 else f"{v:.2f}%"


def cmd_under(B: Board, a):
    B.fill()
    refs = B.nets(a.ref) if a.ref else None
    extra = set(B.nets(a.own)) if a.own else set()
    looked = [n for n in B.copper if not a.on or B.layer(n) in a.on]
    if a.on and len(looked) != len(a.on):
        sys.exit(f"no copper layer named {', '.join(set(a.on) - {B.layer(n) for n in looked})}. The layers: {', '.join(B.layer(n) for n in B.copper)}")
    fills = {}                                                     # layer -> [(net of the zone, its filled copper)]
    for number in B.copper:
        fills[number] = []
        for zone in B.zones:
            if not zone.GetIsRuleArea() and zone.IsOnLayer(number):
                shape = pcbnew.SHAPE_POLY_SET()
                shape.Append(zone.GetFilledPolysList(number))
                fills[number].append((zone.GetNetname() or "(no net)", shape))
    checked = B.nets(a.nets)
    things = [s["item"] for s in B.segments if s["net"] in checked] + [p for _, p in B.pads if p.GetNetname() in checked]
    if not things:
        print(", ".join(checked) + ": no tracks and no pads")
        return
    region = box_join([kicad_box(x.GetBoundingBox()) for x in things])
    planes = {}                                                    # layer -> FillLayer, made when first needed

    def plane(number):
        if number not in planes:
            planes[number] = FillLayer(B, number, (region[0] - 3, region[1] - 3, region[2] + 3, region[3] + 3))
        return planes[number]

    for net in checked:
        segs = [s for s in B.segments if s["net"] == net]
        own = {net} | extra | ({partner(net)} if partner(net) in B.net_names() else set())
        own_words = " and ".join(sorted(own))
        if not segs:
            print(f"{net}: no tracks")
        for layer in sorted({s["layer"] for s in segs}):
            mine = [s for s in segs if s["layer"] == layer]
            number = mine[0]["layer_id"]
            track = pcbnew.SHAPE_POLY_SET()
            for s in mine:
                track.Append(poly_of(s["item"], number))
            track.Simplify()
            area = track.Area() / 1e12
            print(f"{net} on {layer}: {sum(s['length'] for s in mine):.2f} mm of track, {area:.4f} mm2 of copper over its full width")
            box = kicad_box(track.BBox())
            clip = pcbnew.SHAPE_POLY_SET()
            clip.NewOutline()
            for x, y in ((box[0] - 1, box[1] - 1), (box[2] + 1, box[1] - 1), (box[2] + 1, box[3] + 1), (box[0] - 1, box[3] + 1)):
                clip.Append(int(round(x * 1e6)), int(round(y * 1e6)))
            for other in (n for n in looked if n != number):
                by_net = {}
                for name, shape in fills[other]:
                    piece = pcbnew.SHAPE_POLY_SET(shape)
                    piece.BooleanIntersection(clip)
                    by_net.setdefault(name, pcbnew.SHAPE_POLY_SET()).Append(piece)
                every, parts = pcbnew.SHAPE_POLY_SET(), []
                for name in sorted(by_net):
                    by_net[name].Simplify()                       # zones of one net can overlap
                    every.Append(by_net[name])
                    under = pcbnew.SHAPE_POLY_SET(track)
                    under.BooleanIntersection(by_net[name])
                    if under.Area() / 1e12 > TINY:
                        parts.append(f"{name} zone fill under {under.Area() / 1e12:.4f} mm2 ({pct(under.Area() / 1e12, area)})")
                every.Simplify()
                bare = pcbnew.SHAPE_POLY_SET(track)
                bare.BooleanSubtract(every)
                parts.append(f"no zone fill under {bare.Area() / 1e12:.4f} mm2 ({pct(bare.Area() / 1e12, area)})")
                cover, what = every, "no fill"
                if refs is not None:
                    cover = pcbnew.SHAPE_POLY_SET()
                    for name in refs:
                        if name in by_net:
                            cover.Append(by_net[name])
                    cover.Simplify()
                    off = pcbnew.SHAPE_POLY_SET(track)
                    off.BooleanSubtract(cover)
                    what = f"no {' or '.join(refs)} fill"
                    parts.append(f"{what} under {off.Area() / 1e12:.4f} mm2 ({pct(off.Area() / 1e12, area)})")
                print(f"    on {B.layer(other)}: " + "; ".join(parts))
                L = plane(other)
                holes = L.own_holes(own)
                cover = pcbnew.SHAPE_POLY_SET(cover)
                cover.Append(holes)
                cover.Simplify()
                cover_nets = set(refs) if refs is not None else set(by_net)
                if holes.OutlineCount():
                    print(f"        (in the places below, the clearance holes of the vias and pads of {own_words} in {L.name} count as plane copper)")
                if L.overlapped():
                    print(f"        (the fill of {L.name} as saved overlaps the copper of {L.overlapped()} vias of other nets near these tracks: it was saved before they were "
                          f"placed and not filled again. Their holes are taken as the zones' clearance, {L.clearance:.3f} mm.)")
                count, longest = 0, 0.0
                for s in mine:
                    found = []              # [from, to, length, widest, piece, runs to the piece's end, whole, patches, first piece]
                    for k, (p, q) in enumerate(zip(s["line"], s["line"][1:])):
                        length = dist(p, q)
                        if length < EPS:
                            continue
                        at = lambda t: (p[0] + (q[0] - p[0]) * t / length, p[1] + (q[1] - p[1]) * t / length)   # noqa: E731
                        for lo, hi, widest, whole, patch in bare_places(p, q, s["width"], cover):
                            if found and found[-1][4] == k - 1 and found[-1][5] and lo < 1e-6:     # goes on from the piece before
                                found[-1][1:5] = [at(hi), found[-1][2] + hi, max(found[-1][3], widest), k]
                                found[-1][6] += whole
                                found[-1][7].Append(patch)
                            else:
                                found.append([at(lo), at(hi), hi - lo, widest, k, False, whole, pcbnew.SHAPE_POLY_SET(patch), (p, q)])
                            found[-1][5] = hi > length - 1e-6
                    mine_copper = poly_of(s["item"], number)
                    for start, end, length, widest, _, _, whole, patch, piece in found:
                        where = f"{show(start)} to {show(end)}: {length:.2f} mm along the track" if length >= 0.005 else f"the round end of the track at {show(start)}"
                        full = f"the whole width for {whole:.3f} mm" if whole > 0 else "nowhere the whole width"
                        print(f"        {what} under {where}, across {widest:.3f} mm of its {s['width']:.3f} mm width, {full}")
                        patch.Simplify()
                        causes = what_opens(B, L, patch, mine_copper, own, cover_nets, piece, s["width"])
                        print("            there: " + "; ".join(words for _, words in causes))
                        summary = summed_up(causes)
                        if summary:
                            print("            so " + summary)
                        if whole > 0:
                            count, longest = count + 1, max(longest, whole)
                if count:
                    print(f"        {count} of these places are bare across the whole width; the longest for {longest:.3f} mm")
        pads = [p for _, p in B.pads if p.GetNetname() == net and len(B.pad_layers(p)) == 1]
        for pad in pads:
            number = next(n for n in B.copper if pad.IsOnLayer(n))
            copper = poly_of(pad, number)
            whole = copper.Area() / 1e12
            lines = []
            for other in (n for n in looked if n != number):
                L = plane(other)
                cover_nets = set(refs) if refs is not None else set(L.by_net)
                cover = pcbnew.SHAPE_POLY_SET()
                for name in cover_nets:
                    if name in L.by_net:
                        cover.Append(L.by_net[name])
                cover.Append(L.own_holes(own))
                cover.Simplify()
                bare = pcbnew.SHAPE_POLY_SET(copper)
                bare.BooleanSubtract(cover)
                kind = "" if refs is None else " or ".join(refs) + " "
                if bare.Area() / 1e12 <= TINY:
                    found = sorted(n for n in cover_nets if n in L.by_net and overlap(copper, L.by_net[n]))
                    lines.append(f"        on {L.name}: " + (f"fill of {' and '.join(found)} under all of it" if found else
                                                              "under all of it the clearance holes of its own net, counted as plane copper"))
                    continue
                box = kicad_box(bare.BBox())
                lines.append(f"        on {L.name}: no {kind}fill under {bare.Area() / 1e12:.4f} mm2 of it ({pct(bare.Area() / 1e12, whole)}), "
                             f"within x {box[0]:.3f} to {box[2]:.3f}, y {box[1]:.3f} to {box[3]:.3f} ({box[2] - box[0]:.3f} x {box[3] - box[1]:.3f} mm)")
                lines.append("            there: " + "; ".join(words for _, words in what_opens(B, L, bare, copper, own, cover_nets)))
            print(f"{net}: pad {B.label[B.uid(pad)]} on {B.layer(number)}, {whole:.4f} mm2")
            print("\n".join(lines))


def cmd_zones(B: Board, a):
    B.fill()
    if not B.zones:
        print("This board has no zones.")
    for zone in B.zones:
        layers = [l for l in B.copper if zone.IsOnLayer(l)]
        chain = zone.Outline().Outline(0)
        points = [pt(chain.CPoint(i)) for i in range(chain.PointCount())]
        if zone.GetIsRuleArea():
            print(f"{B.zone_name(zone)}: a keep-out area with no copper, on {', '.join(B.layer(l) for l in layers)}; outline {show_box(box_of(points))}")
            continue
        print(f"{B.zone_name(zone)}: net {zone.GetNetname() or '(none)'}, on {', '.join(B.layer(l) for l in layers)}, priority {zone.GetAssignedPriority()}; "
              f"outline {show_box(box_of(points))}, {len(points)} corners")
        for l in layers:
            try:
                fill = zone.GetFilledPolysList(l)
                islands = fill.OutlineCount()
                area = fill.Area() / 1e12
                print(f"    filled copper on {B.layer(l)}: {area:.1f} mm2 in {islands} piece{'s' if islands != 1 else ''}")
            except Exception:
                print(f"    filled on {B.layer(l)}: {'yes' if zone.IsFilled() else 'no'}")


def cmd_extent(B: Board, a):
    if a.refs:
        print(f"These {len(a.refs)} parts (pads and courtyards): {show_box(box_join([B.body(r) for r in a.refs]))}")
    points = [p for s in B.segments for p in s["line"]] + [v["at"] for v in B.vias]
    print("All tracks and vias on the board: " + (show_box(box_of(points)) if points else "there are none"))
    outlines = [pt(z.Outline().Outline(0).CPoint(i)) for z in B.zones for i in range(z.Outline().Outline(0).PointCount())]
    print("All zone outlines on the board: " + (show_box(box_of(outlines)) if outlines else "there are none"))
    edge = B.board.GetBoardEdgesBoundingBox()
    print("Board outline: " + (show_box(kicad_box(edge)) if edge.GetWidth() and edge.GetHeight() else "this board has no outline drawn (nothing on Edge.Cuts)"))
    print(f"Copper layers: {', '.join(B.layer(l) for l in B.copper)}. Parts on the board: {len(B.parts)}.")


def cmd_joined(B: Board, a):
    """KiCad's own connectivity: tracks, vias and zone fills, as the board editor's ratsnest sees them."""
    B.fill()
    refs = set(a.refs)
    for r in refs:
        B.part(r)
    conn = B.board.GetConnectivity()
    # every pad is taken by its own id, so pads with one number on a part are not counted as one pad (see Board)
    numbered, label, part_of, same_as = B.numbered, B.label, B.ref_of, B.number_of
    nets = sorted({pad.GetNetname() for ref, pad in B.pads if ref in refs and pad.GetNetname() and not pad.GetNetname().startswith("unconnected-")})
    print("For each net on these parts: which pads the copper joins (tracks, vias and zone fills), by KiCad's own connectivity.")
    for net in nets:
        pads = [(pad.m_Uuid.AsString(), pad) for ref, pad in B.pads if pad.GetNetname() == net]
        groups, seen = [], set()
        for uid, pad in pads:
            if uid in seen:
                continue
            group = {uid}
            for item in conn.GetConnectedItems(pad):
                if item.GetClass() == "PAD" and item.m_Uuid.AsString() in label:
                    group.add(item.m_Uuid.AsString())
            seen |= group
            groups.append(sorted(group, key=lambda u: label[u]))
        mine = lambda group: [label[u] for u in group if part_of[u] in refs]
        with_mine = [g for g in groups if mine(g)]
        here = sorted(n for g in groups for n in mine(g))
        outside = sum(len(g) for g in groups) - len(here)
        if len(groups) == 1:
            print(f"{net}: all {len(pads)} pads of this net are joined: {', '.join(label[u] for u in groups[0]) if len(pads) <= 20 else str(len(pads)) + ' pads'}")
        elif len(with_mine) == 1:
            apart = sorted({part_of[u] for g in groups if not mine(g) for u in g})
            shown = ", ".join(apart) if len(apart) <= 8 else f"{len(apart)} parts"
            if len(here) == 1:
                print(f"{net}: one pad on these parts ({here[0]}).")
            else:
                print(f"{net}: the {len(here)} pads on these parts are joined to each other ({', '.join(here) if len(here) <= 20 else str(len(here)) + ' pads'}).")
            print(f"    Not joined to them: pads of this net on parts not named ({shown}).")
        else:
            print(f"{net}: NOT all joined. The pads on these parts fall into {len(with_mine)} separate groups:")
            for g in with_mine:
                extra = [u for u in g if part_of[u] not in refs]
                print("    " + ", ".join(mine(g)) + (f"  (with {len(extra)} pads on parts not named)" if extra else ""))
            if outside:
                print(f"    The net also has {outside} pads on parts not named.")
            apart = {}
            for index, g in enumerate(with_mine):
                for u in g:
                    if part_of[u] in refs and len(numbered[same_as[u]]) > 1:
                        apart.setdefault(same_as[u], set()).add(index)
            for (ref, number), where in sorted(apart.items()):
                if len(where) > 1:
                    print(f"    {ref} has {len(numbered[(ref, number)])} pads with the number {number}. Pads with one number all have to be joined: "
                          f"these are in {len(where)} separate groups.")


def cmd_drc(B: Board, a):
    refs = set(a.refs)
    for r in refs:
        B.part(r)
    area = box_join([B.body(r) for r in refs]) if refs else None
    with tempfile.TemporaryDirectory() as folder:
        out = os.path.join(folder, "drc.json")
        done = subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--units", "mm", "--severity-all", "-o", out, B.path],
                              capture_output=True, text=True)
        if not os.path.isfile(out):
            sys.exit("kicad-cli pcb drc gave no report: " + (done.stderr or done.stdout).strip()[-400:])
        report = json.load(open(out))

    def touches(item) -> bool:
        words = item.get("description", "")
        if any(f" of {r} " in words + " " or words.startswith(f"Footprint {r}") for r in refs):
            return True
        p = item.get("pos") or {}
        return bool(area and "x" in p and area[0] - 1 <= p["x"] <= area[2] + 1 and area[1] - 1 <= p["y"] <= area[3] + 1)

    def where(v) -> str:
        return "; ".join(f"{i.get('description', '')} at ({i['pos']['x']:.2f}, {i['pos']['y']:.2f})" if i.get("pos") else i.get("description", "") for i in v.get("items", []))

    every = report.get("violations", [])
    mine = [v for v in every if not refs or any(touches(i) for i in v.get("items", []))]
    print(f"KiCad's rule check of {os.path.basename(B.path)} (KiCad {report.get('kicad_version', '')}), every severity, positions in mm.")
    print(f"Violations that name one of these parts or lie within 1 mm of their area: {len(mine)}" if refs else f"Violations on the whole board: {len(mine)}")
    kinds = {}
    for v in mine:
        kinds.setdefault((v.get("severity") != "error", v.get("type", ""), v.get("severity", "")), []).append(v)
    for (_, kind, severity), found in sorted(kinds.items()):
        print(f"    {severity} {kind}: {len(found)}")
        for v in found[:a.most]:
            print(f"        {v.get('description', '')}. {where(v)}")
        if len(found) > a.most:
            print(f"        ... and {len(found) - a.most} more of this kind (--most N shows more)")
    if refs:
        print(f"Violations elsewhere on the board, not about these parts: {len(every) - len(mine)}")
    listed, real = len(report.get("unconnected_items", [])), B.board.GetConnectivity().GetUnconnectedCount(True)
    print(f"Missing connections: the board has {real}; this report lists {listed}" + (", so it does not list them all" if listed < real else "") + ".")
    print("    For what is and is not connected, use `joined REF...`, which asks KiCad's connectivity directly.")


def main():
    ap = argparse.ArgumentParser(prog="measure.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("board", help="the .kicad_pcb file")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("parts", help="what and where each part is"); s.add_argument("refs", nargs="+", metavar="REF")
    s = sub.add_parser("nets", help="the nets on these parts"); s.add_argument("refs", nargs="+", metavar="REF")
    s = sub.add_parser("lengths", help="routed length of nets"); s.add_argument("nets", nargs="+", metavar="NET")
    s = sub.add_parser("distance", help="from the first part or pad to each of the others"); s.add_argument("things", nargs="+", metavar="REF_or_REF.PAD")
    s = sub.add_parser("path", help="routed length from pad to pad on one net"); s.add_argument("start", metavar="REF.PAD"); s.add_argument("end", metavar="REF.PAD")
    s = sub.add_parser("neck", help="the narrowest place of the copper between two pads of one net"); s.add_argument("start", metavar="REF.PAD"); s.add_argument("end", metavar="REF.PAD")
    s.add_argument("--thick", action="append", metavar="[LAYER=]MM", help="copper thickness in mm, of one layer (F.Cu=0.07) or of all; may be given more than once (default: the board's stackup)")
    s.add_argument("--past", type=float, default=0.0, metavar="MM", help="count the copper within MM of each end pad as part of the pad: the narrowest place beyond a pad's mouth")
    s.add_argument("--amps", type=float, default=None, metavar="A", help="also give the width this current needs at a 10 and a 20 °C rise on the neck's layer")
    s.add_argument("--cut", action="append", nargs=4, type=float, metavar=("X1", "Y1", "X2", "Y2"), help="also give the copper of the net on each layer along this line, and the current each layer carries; may be given more than once")
    s = sub.add_parser("coupled", help="how much of two nets runs side by side")
    s.add_argument("net_a"); s.add_argument("net_b")
    s.add_argument("--within", type=float, default=1.0, help="count tracks as side by side where the gap between their edges is at most this many mm (default 1.0)")
    s.add_argument("--gap", type=float, default=None, metavar="MM", help="also report how much runs at this target gap between the edges, give or take --tol")
    s.add_argument("--tol", type=float, default=None, metavar="MM", help="how far from the --gap target still counts as at it (default 0.02 mm)")
    s.add_argument("--angle", type=float, default=PARALLEL, metavar="DEG", help=f"how far from parallel two pieces of track may lean and still run side by side (default {PARALLEL:g} degrees)")
    s = sub.add_parser("pairing", help="where the two legs of a pair are together and apart, and the length bumps add to each")
    s.add_argument("p_start", metavar="REF.PAD"); s.add_argument("p_end", metavar="REF.PAD"); s.add_argument("n_start", metavar="REF.PAD"); s.add_argument("n_end", metavar="REF.PAD")
    s.add_argument("--field", action="append", metavar="REF", help="leave out the track inside the box around all pads of this part (for a ball-grid part); may be given more than once")
    s = sub.add_parser("angles", help="directions, bends and zone corners"); s.add_argument("nets", nargs="*", metavar="NET")
    s.add_argument("--no-zones", action="store_true", help="tracks only")
    s = sub.add_parser("under", help="the zone fill on the other layers under a net's tracks"); s.add_argument("nets", nargs="+", metavar="NET")
    s.add_argument("--ref", action="append", metavar="NET", help="list the stretches with no fill of this net under them (e.g. --ref GND), rather than no fill of any net; may be given more than once")
    s.add_argument("--own", action="append", metavar="NET", help="also count the clearance holes of this net's vias and pads as plane copper (a track's own net and its pair partner always count); may be given more than once")
    s.add_argument("--on", action="append", metavar="LAYER", help="look only at this copper layer under the tracks (e.g. --on In1.Cu); may be given more than once")
    s.add_argument("--step", type=float, default=None, help=argparse.SUPPRESS)       # no longer used: the area is measured, not sampled
    sub.add_parser("zones", help="every zone")
    s = sub.add_parser("extent", help="the area parts, tracks and zones take"); s.add_argument("refs", nargs="*", metavar="REF")
    s = sub.add_parser("joined", help="which pads of each net on these parts the copper joins"); s.add_argument("refs", nargs="+", metavar="REF")
    s = sub.add_parser("drc", help="KiCad's rule check, sorted by whether it concerns these parts"); s.add_argument("refs", nargs="*", metavar="REF")
    s.add_argument("--most", type=int, default=6, help="how many violations of one kind to list (default 6)")
    a = ap.parse_args()
    if a.cmd == "distance" and len(a.things) < 2:
        ap.error("distance needs at least two parts or pads")
    B = Board(a.board)
    globals()["cmd_" + a.cmd](B, a)


if __name__ == "__main__":
    main()
