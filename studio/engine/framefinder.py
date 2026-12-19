"""The frame finder: a YOLO model (ONNX) on this machine, on the processor.

The model file is models/frames.onnx and models/frames.json ({"imgsz": 1024, "names": {"0": "side-nav", ...}}).
The picture is letterboxed to the model size the way ultralytics does it, and each box is mapped back with
the exact inverse, so a frame lands on the same pixel of the original picture.

Two output shapes are read, and the shape of the output decides:
  end to end (yolo26 default export): (1, N, 6), each row x1 y1 x2 y2 score class, in letterboxed pixels.
        The model already drops overlapping frames: no suppression is added.
  raw (yolov8 style export): (1, 4 + classes, N), each column cx cy w h then one score per class.
        Suppression runs here, per class."""
import json
import os
import threading
import weakref

import cv2
import numpy as np

from .paths import MODELS_DIR

PAD_COLOUR = 114            # the grey that ultralytics pads with
DEFAULT_CONFIDENCE = float(os.environ.get("STUDIO_FRAME_CONF", "0.10"))   # a low floor: Decision 2 drops what is no component
JOIN_OVERLAP = 0.6         # two finders: frames that overlap more than this are one frame, the higher score wins
DEFAULT_OVERLAP = 0.7       # for the raw shape only: frames of one class that overlap more are one frame


class ModelMissing(FileNotFoundError):
    pass


def letterbox(image_rgb, size):
    """Fits the picture into a size x size square, centred, padded with grey.
    Returns the model input (1, 3, size, size) float32 and the mapping back: (scale_x, scale_y, left, top)."""
    height, width = image_rgb.shape[:2]
    ratio = min(size / height, size / width)
    new_w, new_h = int(round(width * ratio)), int(round(height * ratio))
    left = int(round((size - new_w) / 2 - 0.1))
    top = int(round((size - new_h) / 2 - 0.1))
    resized = cv2.resize(image_rgb, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
    canvas = np.full((size, size, 3), PAD_COLOUR, np.uint8)
    canvas[top:top + new_h, left:left + new_w] = resized
    tensor = canvas.transpose(2, 0, 1)[None].astype(np.float32) / 255.0
    return tensor, (new_w / width, new_h / height, left, top)


def to_original(boxes, mapping, width, height):
    """Exact inverse of the letterbox, clipped to the picture. boxes: (n, 4) x1 y1 x2 y2 in model pixels."""
    scale_x, scale_y, left, top = mapping
    out = boxes.astype(np.float64).copy()
    out[:, [0, 2]] = (out[:, [0, 2]] - left) / scale_x
    out[:, [1, 3]] = (out[:, [1, 3]] - top) / scale_y
    out[:, [0, 2]] = out[:, [0, 2]].clip(0, width)
    out[:, [1, 3]] = out[:, [1, 3]].clip(0, height)
    return out


def iou_one_to_many(box, others):
    x0 = np.maximum(box[0], others[:, 0])
    y0 = np.maximum(box[1], others[:, 1])
    x1 = np.minimum(box[2], others[:, 2])
    y1 = np.minimum(box[3], others[:, 3])
    inter = np.clip(x1 - x0, 0, None) * np.clip(y1 - y0, 0, None)
    area = (box[2] - box[0]) * (box[3] - box[1])
    areas = (others[:, 2] - others[:, 0]) * (others[:, 3] - others[:, 1])
    return inter / np.maximum(area + areas - inter, 1e-9)


def suppress(boxes, scores, overlap):
    """Plain non-maximum suppression: the indices to keep, best score first."""
    order = np.argsort(-scores)
    keep = []
    while len(order):
        best = order[0]
        keep.append(int(best))
        if len(order) == 1:
            break
        rest = order[1:]
        order = rest[iou_one_to_many(boxes[best], boxes[rest]) <= overlap]
    return keep


def decode(output, class_count, confidence, overlap):
    """From the raw model output to (boxes x1y1x2y2 in model pixels, scores, class ids)."""
    array = np.asarray(output)
    if array.ndim == 3:
        array = array[0]
    if array.shape[1] == 6 and array.shape[0] != 4 + class_count:      # end to end: rows of 6
        keep = array[:, 4] >= confidence
        rows = array[keep]
        return rows[:, :4], rows[:, 4], rows[:, 5].astype(int)
    if array.shape[0] != 4 + class_count and array.shape[1] == 4 + class_count:
        array = array.T                                                  # (N, 4 + classes) -> (4 + classes, N)
    centres, class_scores = array[:4].T, array[4:].T
    classes = class_scores.argmax(1)
    scores = class_scores.max(1)
    keep = scores >= confidence
    centres, scores, classes = centres[keep], scores[keep], classes[keep]
    boxes = np.stack([centres[:, 0] - centres[:, 2] / 2, centres[:, 1] - centres[:, 3] / 2,
                      centres[:, 0] + centres[:, 2] / 2, centres[:, 1] + centres[:, 3] / 2], 1)
    kept = []
    for cls in np.unique(classes):
        index = np.where(classes == cls)[0]
        kept += [int(index[i]) for i in suppress(boxes[index], scores[index], overlap)]
    kept = np.array(sorted(kept), dtype=int)
    return boxes[kept], scores[kept], classes[kept]


_finders = weakref.WeakSet()


def drop_sessions():
    """Every frame finder lets go of its session; how many had one."""
    return sum(1 for f in list(_finders) if f.drop())


def sessions_built():
    return sum(1 for f in list(_finders) if f._session is not None)


class FrameFinder:
    """Loads the ONNX model once. `find(image)` returns [{"kind", "box" (pixels), "p"}], the best first."""

    def __init__(self, model_path=None, meta_path=None):
        self.model_path = model_path or MODELS_DIR / "frames.onnx"
        self.meta_path = meta_path or MODELS_DIR / "frames.json"      # the second model has no file of its own: the names are shared
        self._session = None
        self._lock = threading.Lock()
        _finders.add(self)

    def load(self):
        """Builds the session when there is none; returns the session (a reading keeps its own, so a dropped one ends the reading it holds)."""
        with self._lock:
            if self._session is not None:
                return self._session
            if not os.path.exists(self.model_path):
                raise ModelMissing("the frame model is missing: put frames.onnx and frames.json in %s" % MODELS_DIR)
            import onnxruntime
            with open(self.meta_path, encoding="utf-8") as handle:
                meta = json.load(handle)
            self.names = {int(k): v for k, v in meta["names"].items()}
            self.size = int(meta.get("imgsz", 1024))
            options = onnxruntime.SessionOptions()
            from . import tall
            threads = tall._ort_threads()
            if threads:
                options.intra_op_num_threads, options.inter_op_num_threads = threads, 1
            session = onnxruntime.InferenceSession(str(self.model_path), sess_options=options, providers=["CPUExecutionProvider"])
            shape = session.get_inputs()[0].shape                  # a fixed export wins over the json
            if isinstance(shape[2], int) and shape[2] == shape[3]:
                self.size = shape[2]
            self.model_name = meta.get("model", "yolo")
            self._session = session
            return session

    def drop(self):
        """Lets go of the session (a reading that holds it ends with it); the next load builds a new one. True when there was one."""
        with self._lock:
            had, self._session = self._session is not None, None
            return had

    def label(self, default="yolo", key="model"):
        """The name of the model for the Assessment, read from the json without loading the model."""
        try:
            with open(self.meta_path, encoding="utf-8") as handle:
                return json.load(handle).get(key, default)
        except (OSError, ValueError):
            return default

    def find(self, image, confidence=DEFAULT_CONFIDENCE, overlap=DEFAULT_OVERLAP):
        session = self.load()
        rgb = np.array(image.convert("RGB"))
        height, width = rgb.shape[:2]
        tensor, mapping = letterbox(rgb, self.size)
        output = session.run(None, {session.get_inputs()[0].name: tensor})[0]
        boxes, scores, classes = decode(output, len(self.names), confidence, overlap)
        boxes = to_original(boxes, mapping, width, height)
        found = [{"kind": self.names.get(int(c), str(c)), "box": [float(v) for v in b], "p": float(s)}
                 for b, s, c in zip(boxes, scores, classes) if b[2] - b[0] >= 4 and b[3] - b[1] >= 4]
        return sorted(found, key=lambda f: -f["p"])


def join(first, second, overlap=JOIN_OVERLAP):
    """The frames of two finders as one list: of a frame of the first and a frame of the second that overlap by more
    than `overlap` (IoU) the higher score stays. Frames of one finder are never compared with each other.
    Measured on 199 hand-read screens: 78.4 and 77.8 parts of 100 framed by each alone, 85.5 joined."""
    dropped_first, dropped_second = set(), set()
    for j, b in enumerate(second):
        for i, a in enumerate(first):
            if i in dropped_first or iou_one_to_many(np.array(a["box"]), np.array([b["box"]]))[0] <= overlap:
                continue
            if b["p"] > a["p"]:
                dropped_first.add(i)
            else:
                dropped_second.add(j)
                break
    kept = [a for i, a in enumerate(first) if i not in dropped_first] + [b for j, b in enumerate(second) if j not in dropped_second]
    return sorted(kept, key=lambda f: -f["p"])


_finder = FrameFinder()
_finder_b = FrameFinder(MODELS_DIR / "frames-b.onnx", MODELS_DIR / "frames-b.json" if (MODELS_DIR / "frames-b.json").exists() else None)


def second_exists():
    return os.path.exists(_finder_b.model_path)


def find_frames(image):
    """The default finder: the first model and, when models/frames-b.onnx is there, the second one at the same time; joined."""
    if not second_exists():
        return _finder.find(image)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        job_a, job_b = pool.submit(_finder.find, image), pool.submit(_finder_b.find, image)
        return join(job_a.result(), job_b.result())


def find_both(image):
    """The raw frames of both finders, not joined: each frame carries `by` "a" or "b". With one model only, all are "a".
    `tree.clean` makes one tree of them."""
    if not second_exists():
        return [dict(f, by="a") for f in _finder.find(image)]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        job_a, job_b = pool.submit(_finder.find, image), pool.submit(_finder_b.find, image)
        return [dict(f, by="a") for f in job_a.result()] + [dict(f, by="b") for f in job_b.result()]


def model_label():
    label = _finder.label()
    return "%s + %s" % (label, _finder_b.label("yolo26s", "model_b")) if second_exists() else label
