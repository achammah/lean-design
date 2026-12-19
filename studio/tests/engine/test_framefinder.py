import numpy as np
import pytest

from engine import framefinder as ff

WIDTH, HEIGHT, SIZE = 2000, 1230, 1024


def to_model(boxes):
    """Original pixels -> letterboxed model pixels, with the same mapping the finder computes."""
    _, mapping = ff.letterbox(np.zeros((HEIGHT, WIDTH, 3), np.uint8), SIZE)
    scale_x, scale_y, left, top = mapping
    out = boxes.copy().astype(np.float64)
    out[:, [0, 2]] = out[:, [0, 2]] * scale_x + left
    out[:, [1, 3]] = out[:, [1, 3]] * scale_y + top
    return out, mapping


TRUE = np.array([[100.5, 200.25, 900.0, 640.75], [1500.0, 10.0, 1990.0, 1200.0], [0.0, 0.0, 330.0, 1230.0]])


def test_letterbox_shape_and_padding():
    tensor, (sx, sy, left, top) = ff.letterbox(np.zeros((HEIGHT, WIDTH, 3), np.uint8), SIZE)
    assert tensor.shape == (1, 3, SIZE, SIZE) and tensor.dtype == np.float32
    assert left == 0 and top > 0
    assert tensor[0, 0, 0, 0] == pytest.approx(114 / 255)          # the grey pad
    assert tensor[0, 0, top + 5, 5] == 0.0                         # the picture itself


def test_inverse_mapping_is_exact_end_to_end_shape():
    model, mapping = to_model(TRUE)
    output = np.zeros((1, 300, 6), np.float32)
    for i, (box, cls) in enumerate(zip(model, (3, 5, 7))):
        output[0, i] = [*box, 0.9 - i * 0.1, cls]
    boxes, scores, classes = ff.decode(output, 71, 0.25, 0.7)
    back = ff.to_original(boxes, mapping, WIDTH, HEIGHT)
    assert np.abs(back - TRUE).max() < 1e-3
    assert list(classes) == [3, 5, 7]
    assert len(boxes) == 3            # rows under the confidence are gone


def test_end_to_end_output_is_not_suppressed():
    model, mapping = to_model(TRUE[:1])
    output = np.zeros((1, 300, 6), np.float32)
    output[0, 0] = [*model[0], 0.9, 3]
    output[0, 1] = [*model[0], 0.8, 3]          # the same box twice: the export is trusted, nothing is dropped
    boxes, _, _ = ff.decode(output, 71, 0.25, 0.7)
    assert len(boxes) == 2


def test_raw_output_is_suppressed_per_class():
    model, mapping = to_model(TRUE[:2])
    raw = np.zeros((1, 4 + 71, 60), np.float32)
    for j, (box, cls, score) in enumerate([(model[0], 3, 0.9), (model[1], 5, 0.8), (model[0], 3, 0.6), (model[0], 9, 0.7)]):
        raw[0, :4, j] = [(box[0] + box[2]) / 2, (box[1] + box[3]) / 2, box[2] - box[0], box[3] - box[1]]
        raw[0, 4 + cls, j] = score
    boxes, scores, classes = ff.decode(raw, 71, 0.25, 0.7)
    # the duplicate of class 3 goes; the same box of another class stays (a card inside a list is real)
    assert sorted(classes.tolist()) == [3, 5, 9]
    back = ff.to_original(boxes, mapping, WIDTH, HEIGHT)
    assert np.abs(back[classes == 5] - TRUE[1]).max() < 1e-3


def test_boxes_are_clipped_to_the_picture():
    model, mapping = to_model(np.array([[-50.0, -20.0, 2100.0, 1300.0]]))
    back = ff.to_original(model, mapping, WIDTH, HEIGHT)
    assert back[0].tolist() == [0.0, 0.0, 2000.0, 1230.0]


def test_missing_model_says_where_to_put_it(tmp_path):
    finder = ff.FrameFinder(tmp_path / "frames.onnx", tmp_path / "frames.json")
    from PIL import Image
    with pytest.raises(ff.ModelMissing, match="frames.onnx"):
        finder.find(Image.new("RGB", (100, 100)))


def test_two_finders_join_by_overlap_and_the_higher_score_wins():
    first = [{"kind": "card", "box": [0, 0, 100, 100], "p": 0.9}, {"kind": "list", "box": [200, 0, 300, 100], "p": 0.4}]
    second = [{"kind": "card", "box": [2, 2, 100, 100], "p": 0.7}, {"kind": "list", "box": [201, 1, 301, 100], "p": 0.8},
              {"kind": "tabs", "box": [0, 300, 100, 340], "p": 0.3}]
    joined = ff.join(first, second)
    assert [(f["kind"], f["p"]) for f in joined] == [("card", 0.9), ("list", 0.8), ("tabs", 0.3)]
    assert ff.join(first, []) == sorted(first, key=lambda f: -f["p"])
