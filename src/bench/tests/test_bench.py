"""Known-answer tests of score.py, and the shape-wise split of make_shape_splits.py."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import make_shape_splits  # noqa: E402
import score  # noqa: E402

# a plus-like T: one junction, three ends
POINTS = [[0, 0], [10, 0], [20, 0], [10, 10]]
EDGES = [[0, 1], [1, 2], [1, 3]]
LOOPS = [[[-2, -2], [22, -2], [22, 12], [-2, 12]]]  # larger side 24


def one(points, edges, **kw):
    return score.score_one(points, edges, POINTS, EDGES, 24.0, **kw)


def test_identical_is_zero_and_ok():
    r = one(POINTS, EDGES)
    assert r["chamfer"] == pytest.approx(0) and r["hausdorff"] == pytest.approx(0)
    assert r["topo_ok"] and r["ok"]


def test_shifted_copy_has_the_shift_as_hausdorff():
    r = score.score_one([[0, 3], [10, 3]], [[0, 1]], [[0, 0], [10, 0]], [[0, 1]], 10.0)
    assert r["chamfer"] == pytest.approx(3, abs=1e-6) and r["hausdorff"] == pytest.approx(3, abs=1e-6)
    assert r["hausdorff_rel"] == pytest.approx(0.3) and r["topo_ok"] and not r["ok"]


def test_split_edge_changes_nothing():
    r = one(POINTS + [[5, 0]], [[0, 4], [4, 1], [1, 2], [1, 3]])
    assert r["ok"] and r["hausdorff"] == pytest.approx(0, abs=1e-6)


def test_missing_branch_breaks_topology():
    r = one(POINTS, [[0, 1], [1, 2]])
    assert not r["topo_ok"] and r["hausdorff"] == pytest.approx(10, abs=0.05)


def test_topology_counts():
    assert score.topology(POINTS, [(0, 1), (1, 2), (1, 3)]) == (1, 0, 3, 1)
    assert score.topology(POINTS, [(0, 1), (1, 3), (0, 3)]) == (1, 1, 0, 0)
    assert score.topology(POINTS, [(0, 1), (2, 3)]) == (2, 0, 4, 0)


def test_missing_prediction_counts_as_failure():
    truth = {"a": (LOOPS, POINTS, EDGES), "b": (LOOPS, POINTS, EDGES)}
    summary, rows = score.score({"a": (POINTS, EDGES)}, truth)
    assert summary["shapes"] == 2 and summary["predicted"] == 1
    assert summary["ok"] == pytest.approx(0.5) and len(rows) == 2


def test_golden_scores_itself():
    truth = score.load_truth()
    summary, _ = score.score({k: (p, e) for k, (_, p, e) in truth.items()}, truth)
    assert summary["shapes"] > 0 and summary["ok"] == 1.0


def test_split_is_by_shape_and_reproducible(tmp_path):
    first = make_shape_splits.build(tmp_path / "a")
    second = make_shape_splits.build(tmp_path / "b")
    assert first == second
    assert {r["shape"] for r in first["rows"] if r["split"] == "test"} == {"Plus"}
    assert {r["shape"] for r in first["rows"] if r["split"] == "val"} == {"T"}
    assert {r["shape"] for r in first["rows"] if r["split"] == "train"} == {"I", "L"}
    for name in (first["rows"][0]["unet"], first["rows"][-1]["unet"]):
        assert (tmp_path / "a" / name).read_bytes() == (tmp_path / "b" / name).read_bytes()
    with pytest.raises(FileExistsError):
        make_shape_splits.build(tmp_path / "a")
