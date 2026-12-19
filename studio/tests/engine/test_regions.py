"""The main area read from its own structure (engine/regions.py), on drawn pictures."""
import numpy as np

from engine import regions

W, H = 1000, 700


def log(starts=(40, 160, 300, 420)):
    """A drawn log: a short name at the left starts each entry, its text stands beside and under it."""
    gray = np.full((H, W), 10, dtype=np.uint8)
    lines = []

    def ink(box):
        gray[int(box[1]):int(box[3]), int(box[0]):int(box[2])] = 220
        lines.append([float(v) for v in box])
    for y in starts:
        ink([20, y, 44, y + 12])
        for i in range(4):
            ink([80, y + 20 * i, 700, y + 20 * i + 12])
    return gray, lines


def test_each_entry_runs_from_its_start_to_the_next():
    gray, lines = log()
    out = regions.read(gray, [], lines, W, H)
    entries = sorted(p["box"][1] for p in out if p["kind"] == "message")
    assert [round(y / 10) * 10 for y in entries] == [40, 160, 300, 420]
    assert sum(p["kind"] == "conversation" for p in out) == 1


def test_loose_boxes_of_lines_give_way_to_the_entry():
    gray, lines = log()
    loose = [{"kind": "post", "box": [75, 55, 705, 95], "p": 0.5}]
    assert not [p for p in regions.read(gray, loose, lines, W, H) if p["kind"] == "post"]


def test_a_band_with_a_table_is_left_to_the_finders():
    gray, lines = log()
    parts = [{"kind": "table", "box": [60, 30, 720, 520], "p": 0.8}]
    assert regions.read(gray, parts, lines, W, H) == parts


def test_a_plain_list_of_lines_has_no_entries():
    gray, lines = log(starts=())
    lines = [[20.0, 40.0 + 20 * i, 44.0, 52.0 + 20 * i] for i in range(12)] + [[80.0, 40.0 + 20 * i, 600.0, 52.0 + 20 * i] for i in range(12)]
    assert regions.read(gray, [], lines, W, H) == []
