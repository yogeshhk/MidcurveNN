"""The text loader reads shapes with holes (several profile loops)."""
from text_based.common import prepare_data


def test_loops_are_kept_apart():
    shapes = prepare_data.load_golden()
    assert len(shapes["Rectw1Hole"]["loops"]) == 2
    # two loops in the file: the outline, and one 10-point ring that joins both holes by a slit
    assert [len(loop) for loop in shapes["Rectw2Holes"]["loops"]] == [4, 10]
    assert all(len(loop) >= 3 for s in shapes.values() for loop in s["loops"])
