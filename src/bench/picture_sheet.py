"""Draw each PhD shape with its stored midcurve, for the author's review.

Reads src/data/raw/PhDdata (never writes there) and writes to src/bench/review/:
one numbered PNG per shape and index.png. Black and white only.

The stored midcurves are NOT an answer key: the author approves them one by one.

File formats:
  <name>.dat : "x y" per line. Loops follow each other; a loop ends when its
               first point is repeated (the last loop may be left open).
  <name>_MidcurvesByYogeshMethod.txt : "x<TAB>y" per line. Midcurve polylines are
               separated by 2 blank lines; after 4 blank lines comes a copy of
               the profile, which is not part of the midcurve.

Shapes are drawn with y upwards, which shows the letters and the horse upright
(L is stored the other way up).

Run: conda run -n genai python src/bench/picture_sheet.py
"""
import math
import re
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.path import Path as MplPath

from midcurve_fixes import APPROVED, FIXES

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "raw" / "PhDdata"
OUT = HERE / "review"
PROPOSED = OUT / "proposed"
MID_SUFFIX = "_MidcurvesByYogeshMethod.txt"

PROFILE = dict(color="black", linewidth=1.0, linestyle="-")
SLIT = dict(color="black", linewidth=1.0, linestyle=":")
MIDCURVE = dict(color="black", linewidth=3.0, linestyle=(0, (3, 1.2)))


def parse_point(line, path):
    parts = line.split()
    if len(parts) != 2:
        raise ValueError("bad line in %s: %r" % (path.name, line))
    return float(parts[0]), float(parts[1])


def read_loops(path):
    loops, current = [], []
    for line in path.read_text(encoding="latin-1").splitlines():
        if not line.strip():
            continue
        point = parse_point(line, path)
        if len(current) >= 3 and point == current[0]:
            loops.append(current)
            current = []
        else:
            current.append(point)
    # A lone stray point after the last loop (Q.dat repeats one of its points) is not a loop.
    if current and not (loops and len(current) == 1):
        loops.append(current)
    return loops


def read_midcurve(path):
    """Return (midcurve polylines, trailing profile copy)."""
    before, after, current = [], [], []
    target, blank = before, 0
    for line in path.read_text(encoding="latin-1").splitlines():
        if not line.strip():
            blank += 1
            continue
        if blank and current:
            target.append(current)
            current = []
        if blank >= 4:
            target = after
        blank = 0
        current.append(parse_point(line, path))
    if current:
        target.append(current)
    return before, [p for group in after for p in group]


def edges_of(loops):
    for loop in loops:
        for i, a in enumerate(loop):
            yield a, loop[(i + 1) % len(loop)]


def inside(point, loops):
    """Even-odd rule over all loops."""
    hits = sum(MplPath(loop + [loop[0]]).contains_point(point) for loop in loops if len(loop) >= 3)
    return hits % 2 == 1


def distance_to_edge(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / length2))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def components(polylines, tol):
    """Number of connected pieces, joining polylines that touch at an end or a vertex."""
    parent = list(range(len(polylines)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, first in enumerate(polylines):
        for j, second in enumerate(polylines):
            if i == j:
                continue
            for end in (first[0], first[-1]):
                if any(distance_to_edge(end, a, b) <= tol for a, b in zip(second, second[1:])):
                    parent[find(i)] = find(j)
    return len({find(i) for i in range(len(polylines))})


def check(loops, midcurve, copy):
    """Factual observations only; nothing is changed."""
    notes = []
    points = [p for loop in loops for p in loop]
    size = max(max(c) - min(c) for c in zip(*points))
    tol = 0.002 * size
    rounded = lambda pts: {(round(x, 3), round(y, 3)) for x, y in pts}
    if not copy or rounded(copy) != rounded(points):
        notes.append("profile copy in midcurve file differs from .dat")
    segments = [(a, b) for line in midcurve for a, b in zip(line, line[1:])]
    short = sum(math.dist(a, b) <= tol for a, b in segments)
    if short:
        notes.append("%d zero-length midcurve segment(s)" % short)
    keys = Counter(frozenset(((round(a[0], 2), round(a[1], 2)), (round(b[0], 2), round(b[1], 2))))
                   for a, b in segments)
    repeated = sum(n - 1 for n in keys.values() if n > 1)
    if repeated:
        notes.append("%d repeated midcurve segment(s)" % repeated)
    edges = list(edges_of(loops))
    outside = 0
    for a, b in segments:
        samples = [(a[0] + (b[0] - a[0]) * k / 10, a[1] + (b[1] - a[1]) * k / 10) for k in range(11)]
        outside += any(not inside(p, loops) and min(distance_to_edge(p, c, d) for c, d in edges) > tol
                       for p in samples)
    if outside:
        notes.append("%d midcurve segment(s) go outside the profile" % outside)
    pieces = components(midcurve, tol) if midcurve else 0
    if pieces > 1:
        notes.append("midcurve is in %d pieces that share no end point (they may still cross)" % pieces)
    return notes


def draw(ax, loops, midcurve, scale=1.0):
    seen = Counter(frozenset(edge) for edge in edges_of(loops))
    for a, b in edges_of(loops):
        style = dict(SLIT if seen[frozenset((a, b))] > 1 else PROFILE)
        style["linewidth"] *= scale
        ax.plot([a[0], b[0]], [a[1], b[1]], **style)
    style = dict(MIDCURVE)
    style["linewidth"] *= scale
    for line in midcurve:
        xs, ys = zip(*line)
        ax.plot(xs, ys, **style)
        ax.plot([xs[0], xs[-1]], [ys[0], ys[-1]], linestyle="none", marker="o",  # piece ends only
                markersize=4 * scale, color="black")
    ax.set_aspect("equal")
    ax.margins(0.05)
    ax.axis("off")


def legend_handles():
    return [Line2D([], [], label="profile (thin solid)", **PROFILE),
            Line2D([], [], label="edge traversed twice in .dat (dotted)", **SLIT),
            Line2D([], [], label="stored midcurve (thick dashed, dots at ends)", **MIDCURVE)]


def save_picture(path, title, label, loops, midcurve):
    fig, ax = plt.subplots(figsize=(8, 8))
    draw(ax, loops, midcurve)
    ax.set_title(title)
    handles = legend_handles()
    handles[-1].set_label("%s (thick dashed, dots at ends)" % label)
    fig.legend(handles=handles, loc="lower center", frameon=False, handlelength=4)
    fig.subplots_adjust(left=0.03, right=0.97, top=0.94, bottom=0.11)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = sorted((p.stem for p in DATA.glob("*.dat")), key=str.lower)
    shapes, problems = [], []
    for number, name in enumerate(names, 1):
        try:
            loops = read_loops(DATA / (name + ".dat"))
        except (OSError, ValueError) as error:
            problems.append("%02d %s: unreadable profile: %s" % (number, name, error))
            continue
        midcurve, notes = [], []
        try:
            midcurve, copy = read_midcurve(DATA / (name + MID_SUFFIX))
            notes = check(loops, midcurve, copy) if midcurve else ["midcurve file is empty"]
        except FileNotFoundError:
            notes = ["midcurve file missing"]
        except (OSError, ValueError) as error:
            notes = ["midcurve file unreadable: %s" % error]
        problems.extend("%02d %s: %s" % (number, name, note) for note in notes)

        safe = re.sub(r"[^A-Za-z0-9_-]", "_", name)
        filename = "%02d_%s.png" % (number, safe)
        fixed = FIXES[name](loops, midcurve) if name in FIXES else None
        if name in APPROVED:
            midcurve = fixed
        shapes.append((number, name, loops, midcurve))

        title = "%02d  %s   (loops: %d, midcurve segments: %d)" % (
            number, name, len(loops), sum(len(line) - 1 for line in midcurve))
        label = "corrected midcurve" if name in APPROVED else "stored midcurve"
        save_picture(OUT / filename, title, label, loops, midcurve)
        if fixed is not None and name not in APPROVED:
            PROPOSED.mkdir(exist_ok=True)
            save_picture(PROPOSED / filename, "%02d  %s   PROPOSED" % (number, name),
                         "proposed midcurve", loops, fixed)

    columns = 6
    rows = math.ceil(len(shapes) / columns)
    fig, axes = plt.subplots(rows, columns, figsize=(3 * columns, 3 * rows), squeeze=False)
    for ax in axes.flat:
        ax.axis("off")
    for ax, (number, name, loops, midcurve) in zip(axes.flat, shapes):
        draw(ax, loops, midcurve, scale=0.8)
        ax.set_title("%02d  %s" % (number, name), fontsize=11)
    fig.legend(handles=legend_handles(), loc="upper center", ncol=3, frameon=False, handlelength=4)
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.45 / (3 * rows)))
    fig.savefig(OUT / "index.png", dpi=100)
    plt.close(fig)

    print("shapes drawn: %d of %d" % (len(shapes), len(names)))
    print("observations: %d" % len(problems))
    for line in problems:
        print("  " + line)


if __name__ == "__main__":
    main()
