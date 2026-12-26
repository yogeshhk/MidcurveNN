"""Rebuild the legacy image datasets from the raw shapes, split by base shape (leak-free, reproducible).

Fixes image_based analysis_report.md Bugs 7 and 11 beside the old data: the committed image-pairs/, unet-splits/
and images-combo/ are not touched. Needs only Pillow (no TensorFlow, no drawsvg).

Writes src/image_based/data/shape_split/ (generated, git-ignored):
  image-pairs/              <Shape>_<Profile|Midcurve>[...].png, ink in the alpha channel, legacy names
  unet-splits/{train,test}/ profile | midcurve side by side, grayscale; the val shape is folded into train
  images-combo/{train,val,test}/  the same, inverted, as JPG
  manifest.json             which shape is in which split, and the source file of every output

The augmentations are those of utils/prepare_data.generate_images (3 mirrors, rotations, translations).
The line drawing uses Pillow, so pixels differ slightly from the drawsvg originals.

Run: conda run -n genai python src/bench/make_shape_splits.py [--test Plus] [--val T]
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

SRC = Path(__file__).resolve().parent.parent
RAW = SRC / "data" / "raw"
OUT = SRC / "image_based" / "data" / "shape_split"
SHAPES = ("I", "L", "T", "Plus")


def read_points(path):
    return [tuple(float(v) for v in line.split()[:2])
            for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def draw(points, closed, size=100):
    """Black 1 px polyline on a transparent canvas; the origin is the centre of the canvas."""
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pixels = [(x + size / 2, y + size / 2) for x, y in points]
    if closed:
        pixels.append(pixels[0])
    ImageDraw.Draw(image).line(pixels, fill=(0, 0, 0, 255), width=1)
    return image


def variants(image):
    """[(name suffix, image)] in the order and naming of the legacy generator."""
    bases = [("", image)]
    for mode in (Image.FLIP_LEFT_RIGHT, Image.FLIP_TOP_BOTTOM, Image.TRANSPOSE):
        bases.append(("_mirrored_%d" % int(mode), image.transpose(mode)))
    out = list(bases)
    for suffix, base in bases:
        for angle in range(30, 360, 30):
            out.append(("%s_rotated_%d" % (suffix, angle), base.rotate(angle)))
        for dx in range(5, 21, 5):
            for dy in range(5, 21, 5):
                moved = base.transform(base.size, Image.AFFINE, (1, 0, dx, 0, 1, -dy))
                out.append(("%s_translated_%d_%d" % (suffix, dx, -dy), moved))
    return out


def combo(profile, midcurve, size=256):
    """Profile ink on the left half, midcurve ink on the right half (white on black)."""
    pair = Image.new("L", (2 * size, size), 0)
    for k, image in enumerate((profile, midcurve)):
        pair.paste(image.getchannel("A").resize((size, size), Image.NEAREST), (k * size, 0))
    return pair


def build(out=OUT, test="Plus", val="T", raw=RAW):
    out = Path(out)
    if test == val or test not in SHAPES or val not in SHAPES:
        raise ValueError("test and val must be two different shapes out of %s" % (SHAPES,))
    if out.exists() and any(out.iterdir()):
        raise FileExistsError("%s is not empty; delete it or pass another --out" % out)
    role = {s: "test" if s == test else "val" if s == val else "train" for s in SHAPES}
    folders = ["image-pairs", "unet-splits/train", "unet-splits/test",
               "images-combo/train", "images-combo/val", "images-combo/test"]
    for folder in folders:
        (out / folder).mkdir(parents=True, exist_ok=True)
    rows, counter = [], {folder: 0 for folder in folders}
    for shape in SHAPES:
        profiles = variants(draw(read_points(raw / (shape + ".dat")), True))
        midcurves = variants(midcurve_image(raw, shape))
        for (suffix, profile), (_, midcurve) in zip(profiles, midcurves):
            profile.save(out / "image-pairs" / ("%s_Profile%s.png" % (shape, suffix)))
            midcurve.save(out / "image-pairs" / ("%s_Midcurve%s.png" % (shape, suffix)))
            pair = combo(profile, midcurve)
            unet = "unet-splits/" + ("test" if role[shape] == "test" else "train")
            gan = "images-combo/" + role[shape]
            unet_name = "%s/C%d.png" % (unet, counter[unet])
            gan_name = "%s/%d.jpg" % (gan, counter[gan])
            pair.save(out / unet_name)
            ImageOps.invert(pair).save(out / gan_name)
            counter[unet] += 1
            counter[gan] += 1
            rows.append(dict(source="%s%s" % (shape, suffix), shape=shape, split=role[shape],
                             unet=unet_name, combo=gan_name))
    manifest = dict(test=test, val=val, train=[s for s in SHAPES if role[s] == "train"], rows=rows)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="ascii")
    return manifest


def midcurve_image(raw, shape, size=100):
    """The midcurve drawn edge by edge from <shape>.edges, so that branches are not joined up wrongly."""
    points = read_points(raw / (shape + ".mid"))
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pen = ImageDraw.Draw(image)
    for line in (raw / (shape + ".edges")).read_text(encoding="utf-8").splitlines():
        if line.strip():
            i, j = (int(v) for v in line.split()[:2])
            pen.line([(points[i][0] + size / 2, points[i][1] + size / 2),
                      (points[j][0] + size / 2, points[j][1] + size / 2)], fill=(0, 0, 0, 255), width=1)
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--test", default="Plus")
    parser.add_argument("--val", default="T")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    manifest = build(args.out, args.test, args.val)
    counts = {s: sum(r["split"] == s for r in manifest["rows"]) for s in ("train", "val", "test")}
    print("wrote %s: %s" % (args.out, counts))


if __name__ == "__main__":
    main()
