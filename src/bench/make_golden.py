"""Write the golden data from the approved PhD shapes, and each track's data from the golden files.

Reads src/data/raw/PhDdata (never writes there) with the corrections in midcurve_fixes.py, and writes
src/data/golden/:

  shapes/<name>.dat    profile, "x y" per line; loops are closed implicitly and separated by a blank line
  shapes/<name>.mid    midcurve points, "x y" per line
  shapes/<name>.edges  midcurve edges, "i j" per line, 0-based into .mid
  image/<name>_profile.png, <name>_midcurve.png   paired images, black on white
  text/<name>.json     the B-rep layout of src/text_based/data/brep
  geometry/<name>.json points and lines; every profile loop is closed (last point joined to the first)

Everything except shapes/ is generated from shapes/ only.

Run: conda run -n genai python src/bench/make_golden.py
"""
import json
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from midcurve_fixes import APPROVED, FIXES
from picture_sheet import DATA, MID_SUFFIX, distance_to_edge, read_loops, read_midcurve

GOLDEN = DATA.parent.parent / "golden"
SIZE = 256
MARGIN = 12


def build_graph(midcurve, tol):
    """Polylines -> (points, edges): shared points merged, segments cut where another one meets them."""
    points = []

    def index(p):
        for i, q in enumerate(points):
            if math.dist(p, q) <= tol:
                return i
        points.append(p)
        return len(points) - 1

    segments = [(index(a), index(b)) for line in midcurve for a, b in zip(line, line[1:])]
    edges = []
    for i, j in segments:
        a, b = points[i], points[j]
        on = [k for k, p in enumerate(points) if distance_to_edge(p, a, b) <= tol]
        on.sort(key=lambda k: math.dist(a, points[k]))
        for u, v in zip(on, on[1:]):
            if (u, v) not in edges and (v, u) not in edges:
                edges.append((u, v))
    used = sorted({k for e in edges for k in e})
    renumber = {old: new for new, old in enumerate(used)}
    return [points[k] for k in used], [(renumber[i], renumber[j]) for i, j in edges]


def pieces(count, edges):
    parent = list(range(count))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in edges:
        parent[find(i)] = find(j)
    return len({find(i) for i in range(count)})


def number(value):
    return "%.10g" % value


def write_shape(name, loops, points, edges):
    folder = GOLDEN / "shapes"
    dat = "\n\n".join("\n".join("%s %s" % (number(x), number(y)) for x, y in loop) for loop in loops)
    (folder / (name + ".dat")).write_text(dat + "\n", encoding="ascii")
    (folder / (name + ".mid")).write_text("".join("%s %s\n" % (number(x), number(y)) for x, y in points),
                                          encoding="ascii")
    (folder / (name + ".edges")).write_text("".join("%d %d\n" % e for e in edges), encoding="ascii")


def read_shape(name):
    folder = GOLDEN / "shapes"

    def rows(suffix, kind):
        lines = (folder / (name + suffix)).read_text(encoding="ascii").splitlines()
        return [tuple(kind(v) for v in line.split()) for line in lines if line.strip()]

    blocks = (folder / (name + ".dat")).read_text(encoding="ascii").strip().split("\n\n")
    loops = [[tuple(float(v) for v in line.split()) for line in block.splitlines()] for block in blocks]
    return loops, rows(".mid", float), rows(".edges", int)


def closed_profile(loops):
    """(points, lines, one list of line numbers per loop)."""
    points, lines, segments = [], [], []
    for loop in loops:
        start = len(points)
        points.extend(loop)
        first = len(lines)
        lines.extend([start + i, start + (i + 1) % len(loop)] for i in range(len(loop)))
        segments.append(list(range(first, len(lines))))
    return points, lines, segments


def write_images(name, loops, points, edges, folder=None):
    folder = folder or GOLDEN / "image"
    xs, ys = zip(*[p for loop in loops for p in loop])
    scale = (SIZE - 2 * MARGIN) / max(max(xs) - min(xs), max(ys) - min(ys))

    def pixel(p):
        return (SIZE / 2 + (p[0] - (max(xs) + min(xs)) / 2) * scale,
                SIZE / 2 - (p[1] - (max(ys) + min(ys)) / 2) * scale)

    filled = Image.new("1", (SIZE, SIZE), 0)
    for loop in loops:  # even-odd: a loop inside another is a hole
        layer = Image.new("1", (SIZE, SIZE), 0)
        ImageDraw.Draw(layer).polygon([pixel(p) for p in loop], fill=1)
        filled = ImageChops.logical_xor(filled, layer)
    ImageChops.invert(filled.convert("L")).save(folder / (name + "_profile.png"))
    target = Image.new("L", (SIZE, SIZE), 255)
    for i, j in edges:
        ImageDraw.Draw(target).line([pixel(points[i]), pixel(points[j])], fill=0, width=1)
    target.save(folder / (name + "_midcurve.png"))


def write_json(name, loops, points, edges):
    profile, lines, segments = closed_profile(loops)
    profile = [list(p) for p in profile]
    mid = [list(p) for p in points]
    mid_lines = [list(e) for e in edges]
    text = {"ShapeName": name, "Profile": profile, "Midcurve": mid,
            "Profile_brep": {"Points": profile, "Lines": lines, "Segments": segments},
            "Midcurve_brep": {"Points": mid, "Lines": mid_lines, "Segments": [[i] for i in range(len(edges))]}}
    geometry = {"name": name, "profile": {"points": profile, "lines": lines},
                "midcurve": {"points": mid, "lines": mid_lines}}
    for folder, data in (("text", text), ("geometry", geometry)):
        (GOLDEN / folder / (name + ".json")).write_text(json.dumps(data, indent=1), encoding="ascii")


def main():
    for folder in ("shapes", "image", "text", "geometry"):
        (GOLDEN / folder).mkdir(parents=True, exist_ok=True)
    names = sorted((p.stem for p in DATA.glob("*.dat")), key=str.lower)
    missing = APPROVED - set(names)
    assert not missing, "unknown approved names: %s" % missing
    seen, notes = {}, []
    written = 0
    for name in names:
        loops = read_loops(DATA / (name + ".dat"))
        midcurve, _ = read_midcurve(DATA / (name + MID_SUFFIX))
        if name in FIXES:
            if name not in APPROVED:
                notes.append("%s: left out, its correction is not approved yet" % name)
                continue
            midcurve = FIXES[name](loops, midcurve)
        written += 1
        coords = [p for loop in loops for p in loop]
        size = max(max(c) - min(c) for c in zip(*coords))
        points, edges = build_graph(midcurve, 0.002 * size)
        write_shape(name, loops, points, edges)

        loops, points, edges = read_shape(name)  # everything below comes from the golden files
        write_images(name, loops, points, edges)
        write_json(name, loops, points, edges)
        count = pieces(len(points), edges)
        if count > 1:
            notes.append("%s: midcurve graph has %d separate pieces" % (name, count))
        if len(loops) > 1:
            notes.append("%s: %d profile loops" % (name, len(loops)))
        key = frozenset((round(x, 3), round(y, 3)) for x, y in [p for loop in loops for p in loop])
        if key in seen:
            notes.append("%s: same profile points as %s" % (name, seen[key]))
        seen.setdefault(key, name)
    print("shapes written: %d of %d" % (written, len(names)))
    for note in notes:
        print("  " + note)


if __name__ == "__main__":
    main()
