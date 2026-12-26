"""Smoke test of every track on about 100 golden variants. Checks that code runs; scores mean nothing.

Needs src/data/variants/n150 (python src/bench/make_variants.py --per-shape 150 --out src/data/variants/n150).
Everything written goes to src/data/variants/smoke/ or to a runs/smoke__golden/ folder, both git-ignored.
The track code is not copied or changed: its data paths and run folders are redirected here.

Usage (conda env genai, from src/):
  python bench/smoke_golden.py data
  python bench/smoke_golden.py image <image run.py arguments, e.g. train --model unet>
  python bench/smoke_golden.py img2img
  python bench/smoke_golden.py geometry <geometry run.py arguments>
  python bench/smoke_golden.py graph_old | finetuned_old
  python bench/smoke_golden.py text <text run.py arguments>
  python bench/smoke_golden.py script <folder under src/> <script.py> [arguments]   (old text scripts)
"""
import collections
import csv
import json
import os
import random
import runpy
import shutil
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1]
VARIANTS = SRC / "data" / "variants" / "n150"
SMOKE = SRC / "data" / "variants" / "smoke"
RUN = "smoke__golden"
COUNTS = {"train": 70, "val": 15, "test": 15}
# Old text scripts need a model; this one is already in the Hugging Face cache (Apache-2.0).
SMALL_MODEL = "HuggingFaceTB/SmolLM2-135M-Instruct"
# Environment variable SMOKE_LIMIT=3 keeps slow methods (graph_old, finetuned_old, img2img, script) to 3 samples.
LIMIT = int(os.environ.get("SMOKE_LIMIT", 0)) or None


def pick(fits=lambda row: True):
    """About 100 variants: per split, one from each shape in turn until the split's count is reached."""
    by = collections.defaultdict(list)
    with open(VARIANTS / "variants.jsonl", encoding="ascii") as fh:
        for line in fh:
            row = json.loads(line)
            if fits(row):
                by[row["split"], row["shape"]].append(row)
    rng = random.Random(0)
    out = []
    for split, count in COUNTS.items():
        shapes = sorted(s for sp, s in by if sp == split)
        pools = {s: rng.sample(by[split, s], len(by[split, s])) for s in shapes}
        chosen = []
        while len(chosen) < count and any(pools.values()):
            for s in shapes:
                if pools[s] and len(chosen) < count:
                    chosen.append(pools[s].pop())
        out += chosen
    return out


def one_loop(max_vertices=10 ** 9, max_nodes=10 ** 9):
    return lambda r: (len(r["profile_loops"]) == 1 and len(r["profile_loops"][0]) <= max_vertices
                      and len(r["midcurve"]) <= max_nodes)


def report(name, rows, total_shapes=43):
    print("%s: %d rows %s, %d of %d shapes" % (name, len(rows), dict(collections.Counter(r["split"] for r in rows)),
                                               len({r["shape"] for r in rows}), total_shapes), flush=True)


def walk(points, edges):
    """Point list whose consecutive pairs are exactly the graph edges (backtracking): the old .mid layout."""
    adj = collections.defaultdict(list)
    for i, j in edges:
        adj[i].append(j)
        adj[j].append(i)
    seen, path = set(), []

    def visit(u):
        path.append(u)
        for v in adj[u]:
            key = frozenset((u, v))
            if key not in seen:
                seen.add(key)
                visit(v)
                path.append(u)

    visit(edges[0][0])
    return [points[i] for i in path]


# ----------------------------------------------------------------------------- data
def make_data():
    SMOKE.mkdir(parents=True, exist_ok=True)
    # graph_old: one .dat/.mid pair per variant
    folder = SMOKE / "graph_raw"
    folder.mkdir(exist_ok=True)
    rows = pick(one_loop(max_nodes=32))
    report("graph_old", rows)
    for r in rows:
        for suffix, pts in ((".dat", r["profile_loops"][0]), (".mid", walk(r["midcurve"], r["edges"]))):
            (folder / (r["id"] + suffix)).write_text("".join("%.6f %.6f\n" % tuple(p) for p in pts), encoding="ascii")
    # img2img: profile and midcurve side by side
    from PIL import Image
    rows = pick()
    for r in rows:
        src = VARIANTS / "image" / r["split"]
        out = SMOKE / "combo" / ("train" if r["split"] == "train" else "test")
        out.mkdir(parents=True, exist_ok=True)
        combo = Image.new("RGB", (512, 256), (255, 255, 255))
        for k, kind in enumerate(("profile", "midcurve")):
            combo.paste(Image.open(src / ("%s_%s.png" % (r["id"], kind))).convert("RGB"), (256 * k, 0))
        combo.save(out / (r["id"] + ".jpg"), quality=95)
    report("img2img", rows)
    # old text scripts: CSV in the layout of text_based/data/csvs
    rows = pick(one_loop(max_vertices=16))
    report("old text csv", rows)
    for split in COUNTS:
        with open(SMOKE / ("midcurve_llm_%s.csv" % split), "w", newline="", encoding="ascii") as fh:
            w = csv.writer(fh)
            w.writerow(["ShapeName", "Profile", "Midcurve", "Profile_brep", "Midcurve_brep"])
            for r in rows:
                if r["split"] != split:
                    continue
                pro = [[round(v, 2) for v in p] for p in r["profile_loops"][0]]
                mid = [[round(v, 2) for v in p] for p in r["midcurve"]]
                n = len(pro)
                w.writerow([r["id"], json.dumps(pro), json.dumps(mid),
                            json.dumps({"Points": pro, "Lines": [[i, (i + 1) % n] for i in range(n)],
                                        "Segments": [list(range(n))]}),
                            json.dumps({"Points": mid, "Lines": r["edges"],
                                        "Segments": [[i] for i in range(len(r["edges"]))]})])
    text_rows()


def text_rows():
    """Text-track dataset rows (one profile loop, at most 24 vertices: the recipe search grows as n^4)."""
    sys.path.insert(0, str(SRC))
    from text_based.common import prepare_data as prep
    rows = pick(one_loop(max_vertices=24))
    report("text", rows)
    splits = {"loso": [], "default": {s: [r["shape"] for r in rows if r["split"] == s] for s in COUNTS}}
    out = []
    for r in rows:
        row = prep.make_row(r["id"], r["shape"], "pose", 0, r["split"], r["aug"], r["profile_loops"][0],
                            r["midcurve"], [tuple(e) for e in r["edges"]], splits)
        row["splits"]["all"] = "test"  # fold "all": inference on every row
        out.append(row)
    prep.write_rows(out, str(SMOKE / "text_dataset.jsonl"))


# ----------------------------------------------------------------------------- image
def image(argv):
    sys.path.insert(0, str(SRC / "image_based"))
    import cv2
    import numpy as np
    from scipy import ndimage as ndi

    import run
    from common import dataset as ds
    from common import prepare_data as prep

    def render(g, pose, size=prep.SIZE):
        """prep.render for several profile loops (a loop inside another is a hole)."""
        ext, ctr = prep.shape_frame(g)
        loops = [np.round(prep.xform(lp, ctr, pose, ext, size)[0]).astype(np.int32) for lp in g["loops"]]
        mpts, s = prep.xform(g["mid"], ctr, pose, ext, size)
        outline, filled, mid = (np.zeros((size, size), np.uint8) for _ in range(3))
        cv2.polylines(outline, loops, True, 1, 1)
        cv2.fillPoly(filled, loops, 1)
        mi = np.round(mpts).astype(int)
        for a, b in g["edges"]:
            cv2.line(mid, (int(mi[a, 0]), int(mi[a, 1])), (int(mi[b, 0]), int(mi[b, 1])), 1, 1)
        dt = ndi.distance_transform_edt(filled)
        dt = dt / max(float(dt.max()), 1e-6)
        return np.stack([outline, filled, np.round(dt * 255).astype(np.uint8)]).astype(np.uint8), mid, float(s)

    prep.render = render
    rows = pick()
    geom = {}
    for r in rows:  # one geometry per shape, used for the on-the-fly training poses
        geom[r["shape"]] = dict(loops=[np.asarray(lp, np.float32) for lp in r["profile_loops"]],
                                profile=np.asarray([p for lp in r["profile_loops"] for p in lp], np.float32),
                                mid=np.asarray(r["midcurve"], np.float32), edges=np.asarray(r["edges"], np.int64))
    path = SMOKE / "image_dataset.npz"
    if not path.exists():
        report("image", rows)
        SMOKE.mkdir(parents=True, exist_ok=True)
        names = sorted(geom)
        X, Y, sid, role, scale, pose = [], [], [], [], [], []
        for i, r in enumerate(rows):
            g = dict(loops=[np.asarray(lp, np.float32) for lp in r["profile_loops"]],
                     profile=np.asarray([p for lp in r["profile_loops"] for p in lp], np.float32),
                     mid=np.asarray(r["midcurve"], np.float32), edges=np.asarray(r["edges"], np.int64))
            p = prep.sample_pose(np.random.default_rng(i), prep.SIZE, prep.shape_frame(g)[0], True)
            x, y, s = render(g, p)
            X.append(x); Y.append(y); sid.append(names.index(r["shape"])); role.append(prep.ROLES[r["split"]])
            scale.append(s); pose.append(p)
        splits = {"default": {s: sorted({r["shape"] for r in rows if r["split"] == s}) for s in COUNTS}}
        np.savez_compressed(path, inputs=np.stack(X), targets=np.stack(Y), shape_id=np.asarray(sid, np.int16),
                            shape_names=np.asarray(names), role=np.asarray(role, np.int8),
                            scale=np.asarray(scale, np.float32), pose=np.stack(pose).astype(np.float32),
                            geom=np.asarray("{}"), splits=np.asarray(json.dumps(splits)),
                            size=np.asarray(prep.SIZE), version=np.asarray(1))
    ds.load_npz(str(path))["geom_obj"] = geom
    original = ds.make_datasets
    ds.make_datasets = lambda *a, **k: original(*a, path=str(path), **k)
    run.run_name = lambda a: RUN
    run.main(argv[:1] + ["--split", "default"] + argv[1:])


def img2img():
    os.environ["CUDA_VISIBLE_DEVICES"] = "-1"  # the legacy 256x256 GAN does not fit a 2 GB card
    sys.path.insert(0, str(SRC))
    sys.path.insert(0, str(SRC / "image_based" / "methods" / "pix2pix" / "img2img"))
    import torch
    import main_img2img_pytorch as m

    def load(split, shuffle):
        data = m.ComboImageDataset(str(SMOKE / "combo" / split), m.transform)
        data.paths = data.paths[:LIMIT]
        return torch.utils.data.DataLoader(data, batch_size=m.batch_size, shuffle=shuffle)

    m.load_Train, m.load_Test = load("train", True), load("test", False)
    out = SRC / "image_based" / "methods" / "pix2pix" / "img2img" / "runs" / RUN
    (out / "logs").mkdir(parents=True, exist_ok=True)
    m.log_path, m._HERE = str(out / "logs"), str(out)
    m.main()
    torch.save(m.generator.state_dict(), out / "generator.pt")
    print("train images %d, test images %d" % (len(m.load_Train.dataset), len(m.load_Test.dataset)))


# ----------------------------------------------------------------------------- geometry
def geometry(argv):
    sys.path.insert(0, str(SRC / "geometry_based"))
    import numpy as np

    import run
    from common import geom

    def sample(r):
        prof = np.asarray(r["profile_loops"][0], float)
        w = float(2 * abs(geom.signed_area(prof)) / geom.edge_lengths(prof).sum())
        edges = sorted((min(e), max(e)) for e in r["edges"])
        deg = geom.degrees(len(r["midcurve"]), edges)
        return dict(profile=prof, nodes=np.asarray(r["midcurve"], float), edges=edges, w=w, shape=r["shape"],
                    deg_max=int(deg.max()), n_lat_edges=len(edges))

    rows = pick(one_loop(max_vertices=run.pdata.NMAX, max_nodes=run.D.K))  # the model's padding limits
    report("geometry", rows)
    splits = {s: [sample(r) for r in rows if r["split"] == s] for s in COUNTS}
    run.D.build_splits = lambda *a, **k: {k2: list(v) for k2, v in splits.items()}

    def run_dir_for(cfg):
        d = os.path.join(run.runs_dir(cfg.model), RUN)
        os.makedirs(d, exist_ok=True)
        return d

    run.run_dir_for = run_dir_for
    run.main(argv)


def graph_old(finetuned):
    base = SRC / "geometry_based" / "methods"
    name = "finetuned_graph_transformer" if finetuned else "graph_transformer"
    out = base / name / "runs" / RUN
    out.mkdir(parents=True, exist_ok=True)
    data = str(SMOKE / "graph_raw")
    if LIMIT:
        few = SMOKE / ("graph_raw_%d" % LIMIT)
        few.mkdir(exist_ok=True)
        for dat in sorted((SMOKE / "graph_raw").glob("*.dat"))[::7][:LIMIT]:  # step 7: different shapes
            for suffix in (".dat", ".mid"):
                shutil.copy(dat.with_suffix(suffix), few)
        data = str(few)
    if finetuned:
        common = ["--data", data, "--no-pretrained"]
        script("geometry_based/methods/" + name, "train.py",
               common + ["--quick", "--ckpt-dir", str(out / "checkpoints")])
        script("geometry_based/methods/" + name, "test.py",
               common + ["--ckpt", str(out / "checkpoints" / "best_model.pt"), "--results-dir", str(out / "results")])
    else:
        script("geometry_based/methods/" + name, "main_graph_transformer.py",
               ["--data", data, "--quick", "--ckpt-dir", str(out / "checkpoints"), "--results-dir",
                str(out / "results")])


# ----------------------------------------------------------------------------- text
def text(argv):
    sys.path.insert(0, str(SRC / "text_based"))
    sys.path.insert(0, str(SRC))
    import run
    from text_based.methods import runs_dir
    method = argv[argv.index("--model") + 1] if argv[0] != "check-model" else "lmstudio_prompt"
    run.RUNS = os.path.join(runs_dir(method), RUN)
    run.main(["--n" if a == "--max-rows" else a for a in argv])  # "conda run" swallows --n


def keep_outputs_in(out):
    """Some old scripts copy or save their picture grid over committed files. Keep those writes inside out."""
    from utils import prepare_plots

    def inside(path):
        return out.resolve() in Path(path).resolve().parents

    copy2, save_grid = shutil.copy2, prepare_plots.save_results_grid_brep

    def guarded_copy(src, dst, **kwargs):
        if inside(dst):
            return copy2(src, dst, **kwargs)
        print("smoke: copy skipped, outside the run folder: %s" % dst)
        return dst

    def guarded_grid(profiles, truths, preds, save_path, **kwargs):
        if not inside(save_path):
            save_path = str(out / "results" / Path(save_path).name)
        return save_grid(profiles, truths, preds, save_path=save_path, **kwargs)

    shutil.copy2, prepare_plots.save_results_grid_brep = guarded_copy, guarded_grid


def ask_server():
    """Start the old API in this process (no network port), and send one valid and one open profile."""
    from fastapi.testclient import TestClient

    import model_server
    good = {"points": [[0, 0], [10, 0], [10, 30], [0, 30]], "lines": [[0, 1], [1, 2], [2, 3], [3, 0]],
            "segments": [[0, 1, 2, 3]]}
    with TestClient(model_server.app) as client:  # "with" runs the start-up step that loads the model
        health = client.get("/health").json()
        assert health["model_loaded"], health
        valid = [client.post("/validate", json=p).json()["is_valid"] for p in (good, dict(good, lines=good["lines"][:3]))]
        assert valid == [True, False], valid
        for url, body in (("/predict", {"profile": good}), ("/batch_predict", [good])):
            reply = client.post(url, json=body)
            print(url, reply.status_code, str(reply.json())[:300])
            assert reply.status_code == 200


def script(folder, name, argv):
    """Run an old script as __main__. If it has a Config class, point it at the smoke data and SMALL_MODEL."""
    folder = SRC / folder
    out = folder / "runs" / RUN
    out.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("MPLBACKEND", "Agg")
    sys.path.insert(0, str(SRC.parent))
    sys.path.insert(0, str(SRC))
    sys.path.insert(0, str(folder))
    if (folder / "config.py").exists() and "text_based" in str(folder):
        sys.modules.pop("config", None)
        from config import Config
        Config.MODEL_ID = SMALL_MODEL
        Config.TRAIN_FILE, Config.VAL_FILE, Config.TEST_FILE = (str(SMOKE / ("midcurve_llm_%s.csv" % s))
                                                                for s in ("train", "val", "test"))
        if LIMIT:
            import pandas as pd
            for key in ("TRAIN_FILE", "VAL_FILE", "TEST_FILE"):
                full = Path(getattr(Config, key))
                few = full.with_name("%s_%d.csv" % (full.stem, LIMIT))
                pd.read_csv(full).head(LIMIT).to_csv(few, index=False)
                setattr(Config, key, str(few))
        Config.MAX_NEW_TOKENS = 64
        Config.USE_FLASH_ATTENTION_2 = False  # flash_attn is not in the genai env
        Config.NEW_MODEL_NAME = str(out / "adapter")
        if "nemotron" in str(folder):
            Config.BASE_DIR = str(out)
        Config.NUM_EPOCHS = 1
    keep_outputs_in(out)
    old_argv, old_cwd = sys.argv, os.getcwd()
    sys.argv = [str(folder / name)] + argv
    os.chdir(out)
    try:
        if name == "model_server.py":
            ask_server()
        else:
            runpy.run_path(str(folder / name), run_name="__main__")
    finally:
        sys.argv = old_argv
        os.chdir(old_cwd)


def main():
    cmd, rest = sys.argv[1], sys.argv[2:]
    if cmd == "data":
        make_data()
    elif cmd == "image":
        image(rest)
    elif cmd == "img2img":
        img2img()
    elif cmd == "geometry":
        geometry(rest)
    elif cmd in ("graph_old", "finetuned_old"):
        graph_old(cmd == "finetuned_old")
    elif cmd == "text":
        text(rest)
    elif cmd == "script":
        script(rest[0], rest[1], rest[2:])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
