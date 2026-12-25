"""Make many variants of the golden shapes: mirror, rotation, scale and translation.

Same scheme as augment() in text_based/common/prepare_data.py, applied to every approved shape, with the
translation taken relative to the shape's own size. Profile and midcurve get the same transform.

Reads src/data/golden/shapes/ and writes src/data/variants/ (generated, git-ignored):
  variants.jsonl  one row per variant: shape, group, split, transform, profile loops, midcurve points, edges
  splits.json     which groups are train, val and test
  geometry.jsonl  the same variants as points and lines; every profile loop is closed
  text.jsonl      the same variants in the B-rep layout of the text track
  image/<split>/<id>_profile.png, <id>_midcurve.png   paired pictures (each fitted to the frame, so only
                  mirroring and rotation change them)

The split is by shape: all variants of one profile stay on one side, so a test score is measured on
shapes never seen in training.

Run: conda run -n genai python src/bench/make_variants.py [--per-shape 50]
"""
import argparse
import json
import math
import random
from pathlib import Path

from make_golden import GOLDEN, closed_profile, read_shape, write_images

OUT = GOLDEN.parent / "variants"
SEED = 2026


def groups_of(shapes):
    """Shapes with the same profile points (1my and my) share a group."""
    seen, group = {}, {}
    for name, (loops, _, _) in shapes.items():
        key = frozenset((round(x, 3), round(y, 3)) for loop in loops for x, y in loop)
        group[name] = seen.setdefault(key, name)
    return group


def split_groups(groups):
    """Fixed 70 / 15 / 15 split of the groups."""
    names = sorted(set(groups.values()), key=str.lower)
    random.Random(SEED).shuffle(names)
    test = val = round(0.15 * len(names))
    return {"test": sorted(names[:test]), "val": sorted(names[test:test + val]), "train": sorted(names[test + val:])}


def transform(loops, midcurve, rng):
    """The first variant of a shape is the shape itself; see main()."""
    xs, ys = zip(*[p for loop in loops for p in loop])
    size = max(max(xs) - min(xs), max(ys) - min(ys))
    aug = {"mirror": rng.random() < 0.5, "rot_deg": round(rng.uniform(0.0, 360.0), 3),
           "scale": round(rng.uniform(0.5, 5.0), 4),
           "tx": round(rng.uniform(-0.5, 0.5) * size, 4), "ty": round(rng.uniform(-0.5, 0.5) * size, 4)}
    return apply(loops, aug), apply([midcurve], aug)[0], aug


def apply(lines, aug):
    c, s = math.cos(math.radians(aug["rot_deg"])), math.sin(math.radians(aug["rot_deg"]))
    flip = -1.0 if aug["mirror"] else 1.0
    return [[[round((flip * x * c - y * s) * aug["scale"] + aug["tx"], 6),
              round((flip * x * s + y * c) * aug["scale"] + aug["ty"], 6)] for x, y in line] for line in lines]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--per-shape", type=int, default=50, help="rows per shape, the original included")
    parser.add_argument("--out", type=Path, default=OUT, help="output folder (keep it git-ignored)")
    args = parser.parse_args()
    per_shape, out_dir = args.per_shape, args.out

    names = sorted((p.stem for p in (GOLDEN / "shapes").glob("*.dat")), key=str.lower)
    shapes = {name: read_shape(name) for name in names}
    groups = groups_of(shapes)
    splits = split_groups(groups)
    role = {group: split for split, members in splits.items() for group in members}

    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    counts = {"train": 0, "val": 0, "test": 0}
    with open(out_dir / "variants.jsonl", "w", encoding="ascii") as out, \
            open(out_dir / "geometry.jsonl", "w", encoding="ascii") as geo, \
            open(out_dir / "text.jsonl", "w", encoding="ascii") as txt:
        for name, (loops, points, edges) in shapes.items():
            for k in range(per_shape):
                if k == 0:
                    profile, midcurve, aug = [[list(p) for p in loop] for loop in loops], [list(p) for p in points], None
                else:
                    profile, midcurve, aug = transform(loops, points, rng)
                split = role[groups[name]]
                counts[split] += 1
                folder = out_dir / "image" / split
                folder.mkdir(parents=True, exist_ok=True)
                write_images("%s_%03d" % (name, k), profile, midcurve, edges, folder)
                out.write(json.dumps({"id": "%s_%03d" % (name, k), "shape": name, "group": groups[name],
                                      "split": split, "aug": aug, "profile_loops": profile,
                                      "midcurve": midcurve, "edges": [list(e) for e in edges]}) + "\n")
                head = {"id": "%s_%03d" % (name, k), "shape": name, "split": split}
                points2, lines, segments = closed_profile(profile)  # every loop: last point joined to the first
                points2 = [list(p) for p in points2]
                mid_lines = [list(e) for e in edges]
                geo.write(json.dumps(dict(head, profile={"points": points2, "lines": lines},
                                          midcurve={"points": midcurve, "lines": mid_lines})) + "\n")
                txt.write(json.dumps(dict(
                    head, Profile_brep={"Points": points2, "Lines": lines, "Segments": segments},
                    Midcurve_brep={"Points": midcurve, "Lines": mid_lines,
                                   "Segments": [[i] for i in range(len(edges))]})) + "\n")
    (out_dir / "splits.json").write_text(json.dumps(splits, indent=1), encoding="ascii")
    print("shapes: %d, groups: %d, rows: %d %s" % (len(shapes), len(set(groups.values())),
                                                  sum(counts.values()), counts))


if __name__ == "__main__":
    main()
