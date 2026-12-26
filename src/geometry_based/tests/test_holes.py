"""The geometry loader reads shapes with holes (several profile loops)."""
import numpy as np

from common import dataset as D
from common import prepare_data as pdata

GOLD = {s["shape"]: s for s in pdata.load_golden()}


def fits(s):
    return len(s["profile"]) <= D.NMAX and len(s["nodes"]) <= D.K


def test_hole_loops_are_read():
    assert GOLD["Rectw1Hole"]["loop_sizes"] == [len(p) for p in np.split(
        GOLD["Rectw1Hole"]["profile"], np.cumsum(GOLD["Rectw1Hole"]["loop_sizes"])[:-1])]
    # two loops in the file: the outline, and one 10-point ring that joins both holes by a slit
    assert GOLD["Rectw2Holes"]["loop_sizes"] == [4, 10]


def test_edges_stay_inside_their_loop_and_hole_corners_are_reflex():
    s = GOLD["Rectw1Hole"]
    f = D.featurize(s["profile"], s["nodes"], loop_sizes=s["loop_sizes"])
    n_out, n_hole = s["loop_sizes"]
    pos, nxt, flag = f["feats"][:, :2], f["feats"][:, 4:6], f["feats"][:, 6]
    for start, size in ((0, n_out), (n_out, n_hole)):
        for k in range(size):
            assert np.allclose(pos[start + k] + nxt[start + k], pos[start + (k + 1) % size], atol=1e-5)
    assert np.all(flag[:n_out] == 1) and np.all(flag[n_out:n_out + n_hole] == -1)
    assert f["mask"].sum() == n_out + n_hole


def test_augmented_hole_shape_stays_valid():
    s = GOLD["Rectw1Hole"]
    for seed in range(20):
        f = D.featurize(s["profile"], s["nodes"], np.random.default_rng(seed), True, True, s["loop_sizes"])
        flag = f["feats"][f["mask"], 6]
        assert int(flag.sum()) == 0  # four convex outer corners, four reflex hole corners


def test_loader_batches_the_shapes_that_fit():
    usable = [s for s in GOLD.values() if fits(s)]
    assert any(len(s["loop_sizes"]) > 1 for s in usable)
    batch = next(iter(D.make_loader(usable, batch_size=len(usable))))
    assert len(batch["feats"]) == len(usable)
