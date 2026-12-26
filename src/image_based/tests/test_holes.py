"""The image loader reads shapes with holes (several profile loops)."""
from pathlib import Path

from common import prepare_data as prep

GOLDEN = Path(__file__).resolve().parents[2] / "data" / "golden" / "shapes"


def test_hole_is_read_and_stays_empty():
    g = prep.load_shape(str(GOLDEN), "Rectw1Hole")
    loops = prep.profile_loops(g)
    assert len(loops) == 2 and sum(len(p) for p in loops) == len(g["profile"])
    pose = prep.sample_pose(None, 128, 1.0, aug=False)
    x, _, _ = prep.render(g, pose, 128)
    ext, ctr = prep.shape_frame(g)
    hole, _ = prep.xform(loops[1], ctr, pose, ext, 128)
    cx, cy = hole.mean(0).round().astype(int)
    assert x[1, cy, cx] == 0 and x[1].sum() > 0


def test_loop_sizes_survive_json():
    g = prep.load_shape(str(GOLDEN), "Rectw2Holes")
    back = prep.geom_from_json(prep.geom_to_json({"s": g}))["s"]
    # the file holds two loops: the outline, and one 10-point ring that joins both holes by a slit
    assert list(back["loop_sizes"]) == list(g["loop_sizes"]) == [4, 10]


def test_single_loop_has_no_loop_sizes():
    _, geom = prep.load_raw()
    assert all("loop_sizes" not in g for g in geom.values())
