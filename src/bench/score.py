"""One scoring script for midcurve predictions from any track.

A prediction file is JSON lines, one object per shape: {"id": ..., "points": [[x, y], ...], "edges": [[i, j], ...]}.
The truth is either the golden shapes (id = shape name) or a variants.jsonl from make_variants.py (--truth).
Units are those of the truth; distances are also given relative to the profile's larger bounding-box side.

  chamfer, hausdorff   between the two curves, sampled along every edge
  components, loops, ends, junctions   topology counts; topo_ok when all four agree
  ok                   topo_ok and hausdorff_rel <= tol
A shape with no prediction, or an empty one, counts as not ok.

Run: conda run -n genai python src/bench/score.py pred.jsonl [--truth src/data/variants/variants.jsonl --split test]
"""
import argparse
import json
from pathlib import Path

import numpy as np

from make_golden import GOLDEN, read_shape


def clean_edges(edges):
    return sorted({(min(i, j), max(i, j)) for i, j in edges if i != j})


def sample(points, edges, step):
    """Points along every edge at spacing <= step."""
    points = np.asarray(points, dtype=float).reshape(-1, 2)
    out = []
    for i, j in edges:
        a, b = points[i], points[j]
        n = max(int(np.ceil(np.linalg.norm(b - a) / step)), 1) + 1
        t = np.linspace(0.0, 1.0, n)[:, None]
        out.append(a * (1 - t) + b * t)
    return np.vstack(out) if out else points


def distances(queries, points, edges):
    """Exact distance of every query point to the nearest of the segments."""
    points = np.asarray(points, dtype=float).reshape(-1, 2)
    best = np.full(len(queries), np.inf)
    for i, j in edges:
        a, ab = points[i], points[j] - points[i]
        t = np.clip((queries - a) @ ab / max(float(ab @ ab), 1e-12), 0.0, 1.0)
        best = np.minimum(best, np.linalg.norm(queries - a - t[:, None] * ab, axis=1))
    return best


def topology(points, edges):
    """(components, independent loops, end points, junctions) of the nodes that carry an edge."""
    parent = list(range(len(points)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    degree = {}
    for i, j in edges:
        parent[find(i)] = find(j)
        degree[i] = degree.get(i, 0) + 1
        degree[j] = degree.get(j, 0) + 1
    components = len({find(i) for i in degree})
    loops = len(edges) - len(degree) + components
    return (components, loops, sum(d == 1 for d in degree.values()), sum(d >= 3 for d in degree.values()))


def score_one(pred_points, pred_edges, true_points, true_edges, size, tol=0.05):
    """size is the profile's larger bounding-box side."""
    pred_edges, true_edges = clean_edges(pred_edges), clean_edges(true_edges)
    if not len(pred_points) or not pred_edges:
        return dict(predicted=False, chamfer=None, hausdorff=None, chamfer_rel=None, hausdorff_rel=None,
                    topo_ok=False, ok=False)
    a = sample(pred_points, pred_edges, 0.002 * size)
    b = sample(true_points, true_edges, 0.002 * size)
    d_ab = distances(a, true_points, true_edges)
    d_ba = distances(b, pred_points, pred_edges)
    chamfer = float(0.5 * (d_ab.mean() + d_ba.mean()))
    hausdorff = float(max(d_ab.max(), d_ba.max()))
    topo_ok = topology(pred_points, pred_edges) == topology(true_points, true_edges)
    return dict(predicted=True, chamfer=chamfer, hausdorff=hausdorff, chamfer_rel=chamfer / size,
                hausdorff_rel=hausdorff / size, topo_ok=topo_ok, ok=bool(topo_ok and hausdorff / size <= tol))


def side(loops):
    xy = np.asarray([p for loop in loops for p in loop], dtype=float)
    return float(np.ptp(xy, axis=0).max())


def load_truth(path=None, split=None):
    """{id: (profile loops, midcurve points, edges)}."""
    truth = {}
    if path is None:
        for dat in sorted((GOLDEN / "shapes").glob("*.dat")):
            truth[dat.stem] = read_shape(dat.stem)
        return truth
    with open(path, encoding="ascii") as handle:
        for line in handle:
            row = json.loads(line)
            if split is None or row["split"] == split:
                truth[row["id"]] = (row["profile_loops"], row["midcurve"], row["edges"])
    return truth


def score(predictions, truth, tol=0.05):
    """predictions: {id: (points, edges)}. Returns (summary, rows)."""
    rows = []
    for key, (loops, points, edges) in truth.items():
        pred_points, pred_edges = predictions.get(key, ([], []))
        rows.append(dict(id=key, **score_one(pred_points, pred_edges, points, edges, side(loops), tol)))
    done = [r for r in rows if r["predicted"]]
    summary = dict(shapes=len(rows), predicted=len(done), tol=tol,
                   topo_ok=sum(r["topo_ok"] for r in rows) / max(len(rows), 1),
                   ok=sum(r["ok"] for r in rows) / max(len(rows), 1),
                   chamfer_rel=float(np.mean([r["chamfer_rel"] for r in done])) if done else None,
                   hausdorff_rel=float(np.mean([r["hausdorff_rel"] for r in done])) if done else None)
    return summary, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--truth", type=Path, help="variants.jsonl; default is the golden shapes")
    parser.add_argument("--split", help="train, val or test (with --truth)")
    parser.add_argument("--tol", type=float, default=0.05)
    parser.add_argument("--out", type=Path, help="write summary and per-shape rows as JSON")
    args = parser.parse_args()
    with open(args.predictions, encoding="utf-8") as handle:
        rows = [json.loads(line) for line in handle if line.strip()]
    predictions = {r["id"]: (r["points"], r["edges"]) for r in rows}
    summary, per_shape = score(predictions, load_truth(args.truth, args.split), args.tol)
    print(json.dumps(summary, indent=1))
    if args.out:
        args.out.write_text(json.dumps(dict(summary=summary, rows=per_shape), indent=1), encoding="ascii")


if __name__ == "__main__":
    main()
