"""Tall pictures (a whole web page, a long phone capture) are read at full detail, slice by slice.

A picture is tall when, after the width limit of 2000, its height is over 1.6 times its width and over 2000.
Only a tall picture takes this path; every other picture is shrunk by its longest side as before (perceive.shrink).

  working(image)          the tall picture at full size (width at most 2000, height at most 7200) and what was cut
  slices(width, height)   the bands the readers get: the full width, 1.25 times the width high, a fifth of overlap
  sliced(read, picture)   `read` (picture -> [{"box", "p" or "c", ...}]) run on each band one after the other, boxes back in
                          page coordinates, doubles of the overlap merged
Boxes stay in pixels of the working picture, as for every other picture."""
import math
import os
import threading
from concurrent.futures import ThreadPoolExecutor

WIDTH_LIMIT = 2000
HEIGHT_LIMIT = 7200
TALL_RATIO = 1.6
TALL_MIN = 2000
SLICE_RATIO = 1.25
OVERLAP = 0.2
SAME = 0.5                  # two boxes of one kind with this overlap (IoU) or more are one box
EDGE = 3                    # px: a box this close to the cut of its slice is cut


def _cgroup_cpus(root="/sys/fs/cgroup"):
    """The processors the container may use, from the cgroup files when they exist (v2 cpu.max, v1 cfs quota); None when no limit."""
    try:
        with open(os.path.join(root, "cpu.max")) as handle:
            quota, period = handle.read().split()[:2]
        if quota != "max":
            return max(1, math.ceil(int(quota) / int(period)))
    except (OSError, ValueError):
        pass
    try:
        with open(os.path.join(root, "cpu", "cpu.cfs_quota_us")) as handle:
            quota = int(handle.read())
        with open(os.path.join(root, "cpu", "cpu.cfs_period_us")) as handle:
            period = int(handle.read())
        if quota > 0 and period > 0:
            return max(1, math.ceil(quota / period))
    except (OSError, ValueError):
        pass
    return None


def cpus():
    """The processors this reading may count on: the machine's, cut by the cgroup limit and by OMP_NUM_THREADS when it is set."""
    counts = [len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 1)]
    cgroup = _cgroup_cpus()
    if cgroup:
        counts.append(cgroup)
    try:
        counts.append(int(os.environ.get("OMP_NUM_THREADS", "")))
    except ValueError:
        pass
    return max(1, min(c for c in counts if c > 0))


def slice_workers(count):
    """How many slices are read at the same time: one per processor, never more than there are slices.
    STUDIO_SLICE_WORKERS overrides (1 = one after the other)."""
    try:
        wanted = int(os.environ["STUDIO_SLICE_WORKERS"])
    except (KeyError, ValueError):
        wanted = cpus()
    return max(1, min(wanted, count))


_state = {"override": None, "saved": {}}
_state_lock = threading.RLock()
_VARIABLES = {"workers": "STUDIO_SLICE_WORKERS", "threads": "STUDIO_ORT_THREADS"}


def _whole(value, name, least):
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < least:
        raise ValueError("%s must be a whole number of %d or more, or None" % (name, least))
    return value


def _ort_threads():
    """The intra-op threads the sessions get: STUDIO_ORT_THREADS (also what override sets), else cpus(); 0 leaves it to ONNX Runtime."""
    try:
        return max(0, int(os.environ["STUDIO_ORT_THREADS"]))
    except (KeyError, ValueError):
        return cpus()


def sessions_built():
    """How many model sessions exist now (frame finders and the text reader)."""
    from . import framefinder
    from .pixels import parse
    return framefinder.sessions_built() + (1 if parse._eng[0] is not None else 0)


def settings():
    """What the parallel work of a reading is now, for the operator."""
    from .pixels import parse
    return {
        "cpus": cpus(),
        "affinity": len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 1),
        "cpu_count": os.cpu_count() or 1,
        "cgroup_cpus": _cgroup_cpus(),
        "slice_workers": slice_workers(8),
        "ort_threads": _ort_threads(),
        "ocr_threads": parse.threads_per_session(),
        "override": dict(_state["override"]) if _state["override"] else None,
        "sessions_built": sessions_built(),
    }


def override(workers=None, threads=None):
    """Sets the slice workers and the ONNX intra-op threads for the readings that follow, and returns settings().
    Both None: back to the default (the variables STUDIO_SLICE_WORKERS and STUDIO_ORT_THREADS as the operator had them).
    The override travels in those two variables, which the readers already read. When the threads change, the model sessions
    built with the other number are dropped (a reading that holds one ends with it); the next reading builds new ones."""
    workers, threads = _whole(workers, "workers", 1), _whole(threads, "threads", 0)
    from . import framefinder
    from .pixels import parse
    with _state_lock:
        before = _ort_threads()
        for key, value in (("workers", workers), ("threads", threads)):
            name = _VARIABLES[key]
            if value is None:
                if name in _state["saved"]:
                    old = _state["saved"].pop(name)
                    if old is None:
                        os.environ.pop(name, None)
                    else:
                        os.environ[name] = old
            else:
                _state["saved"].setdefault(name, os.environ.get(name))
                os.environ[name] = str(value)
        _state["override"] = {"workers": workers, "threads": threads} if (workers is not None or threads is not None) else None
        if _ort_threads() != before:
            framefinder.drop_sessions()
            with parse._lock:
                parse._eng[0] = None
        return settings()


def sized(size):
    """(width, height) after the width limit of 2000."""
    width, height = size
    if width > WIDTH_LIMIT:
        return WIDTH_LIMIT, max(1, int(round(height * WIDTH_LIMIT / width)))
    return width, height


def is_tall(size):
    width, height = sized(size)
    return height > TALL_RATIO * width and height > TALL_MIN


def working(image):
    """(picture, cut): the tall picture with its width at most 2000 and its height at most 7200.
    cut is None, or {"from": height before the cut, "to": 7200} in pixels of the working width."""
    picture = image.convert("RGB")
    width, height = sized(picture.size)
    if (width, height) != picture.size:
        picture = picture.resize((width, height))
    if height > HEIGHT_LIMIT:
        return picture.crop((0, 0, width, HEIGHT_LIMIT)), {"from": height, "to": HEIGHT_LIMIT}
    return picture, None


def slices(width, height):
    """[(top, bottom)] of the bands; the last band ends on the bottom of the picture."""
    band = int(round(SLICE_RATIO * width))
    if height <= band:
        return [(0, height)]
    step = max(1, int(round(band * (1 - OVERLAP))))
    out, top = [], 0
    while top + band < height:
        out.append((top, top + band))
        top += step
    out.append((height - band, height))
    return out


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def covered(small, big):
    """Share of the area of `small` that lies inside `big`."""
    x0, y0, x1, y1 = max(small[0], big[0]), max(small[1], big[1]), min(small[2], big[2]), min(small[3], big[3])
    area = (small[2] - small[0]) * (small[3] - small[1])
    return max(0, x1 - x0) * max(0, y1 - y0) / area if area > 0 else 0.0


def cut_edges(box, top, bottom, height):
    """(touches the top cut, touches the bottom cut) of a box in page coordinates inside the band top..bottom."""
    return top > 0 and box[1] - top <= EDGE, bottom < height and bottom - box[3] <= EDGE


def read_slices(read, picture, workers=None):
    """[(top, bottom, items)] with the boxes of each item in page coordinates and its edges in item["_cut"].
    The bands are read `workers` at a time (default: slice_workers); the result is in the order of the bands."""
    width, height = picture.size
    bands = slices(width, height)

    def one(index):
        top, bottom = bands[index]
        items = []
        for item in read(picture.crop((0, top, width, bottom))):
            box = [float(item["box"][0]), float(item["box"][1]) + top, float(item["box"][2]), float(item["box"][3]) + top]
            items.append(dict(item, box=box, _cut=cut_edges(box, top, bottom, height), _slice=index))
        return top, bottom, items

    count = slice_workers(len(bands)) if workers is None else max(1, min(workers, len(bands)))
    if count <= 1:
        return [one(i) for i in range(len(bands))]
    with ThreadPoolExecutor(count) as pool:
        return list(pool.map(one, range(len(bands))))


def stitch(items, same_group):
    """A part cut by the bottom of one band and by the top of the next (one tall part) is one box again."""
    items = list(items)
    changed = True
    while changed:
        changed = False
        for a in items:
            if not a["_cut"][1]:
                continue
            for b in items:
                if b is a or not b["_cut"][0] or b["_slice"] != a["_slice"] + 1 or not same_group(a, b):
                    continue
                wide = min(a["box"][2], b["box"][2]) - max(a["box"][0], b["box"][0])
                if wide < 0.9 * max(a["box"][2] - a["box"][0], b["box"][2] - b["box"][0]) or b["box"][1] > a["box"][3] + EDGE:
                    continue
                box = [min(a["box"][0], b["box"][0]), min(a["box"][1], b["box"][1]), max(a["box"][2], b["box"][2]), max(a["box"][3], b["box"][3])]
                joined = dict(a if a.get("p", a.get("c", 0)) >= b.get("p", b.get("c", 0)) else b, box=box, _cut=(a["_cut"][0], b["_cut"][1]), _slice=b["_slice"])
                items = [x for x in items if x is not a and x is not b] + [joined]
                changed = True
                break
            if changed:
                break
    return items


def merge(items, same_group, score, contained=False, within=False):
    """Of boxes of different bands that are one box (same group, IoU of 0.5 or more) the whole one stays (not on a cut edge),
    else the one with the higher score. within: boxes of one band are compared too. contained: a cut box mostly inside a whole box of another band is dropped too (text lines)."""
    order = sorted(items, key=lambda i: (any(i["_cut"]), -score(i)))
    kept = []
    for item in order:
        double = False
        for other in kept:
            if (other["_slice"] == item["_slice"] and not within) or not same_group(item, other):
                continue
            if iou(item["box"], other["box"]) >= SAME or (contained and any(item["_cut"]) and not any(other["_cut"]) and covered(item["box"], other["box"]) >= SAME):
                double = True
                break
        if not double:
            kept.append(item)
    return kept


def clean(items):
    return [{k: v for k, v in i.items() if not k.startswith("_")} for i in items]


def frames_sliced(finder, picture):
    """The frame finder on the bands of a tall picture: [{"kind", "box", "p", ...}] in page coordinates."""
    items = [i for _, _, found in read_slices(finder, picture) for i in found]
    same = lambda a, b: a["kind"] == b["kind"]
    items = merge(stitch(items, same), same, lambda i: i["p"], within=True)      # no two boxes of one kind with IoU 0.5 or more, in one band or between bands
    return sorted(clean(items), key=lambda f: -f["p"])


def words_sliced(reader, picture):
    """The text reader on the bands of a tall picture: [{"t", "c", "box"}] in page coordinates, in reading order."""
    items = [i for _, _, found in read_slices(reader, picture) for i in found]
    items = merge(items, lambda a, b: True, lambda i: i.get("c", 0), contained=True)
    return sorted(clean(items), key=lambda w: (w["box"][1], w["box"][0]))


SCREEN_RATIO = 2.2          # a picture of a screen inside a tall page is at most this many times higher than wide (a phone is about 2.1)


def limited(screens):
    """rows.screens for a tall picture without the boxes that are taller than a screen can be: on a page of 7,200 px a sixth of the
    picture is 1,700 px and the page's own sections (logos, cards, figures) look like one smaller world and hide its parts.
    Any other picture takes `screens` as it is."""
    def run(picture, lines, parts=()):
        found = screens(picture, lines, parts)
        if not is_tall(picture.size):
            return found
        return [x for x in found if (x["box"][3] - x["box"][1]) <= SCREEN_RATIO * (x["box"][2] - x["box"][0])]
    run.wrapped = screens
    return run


def install():
    """Once: rows.screens becomes limited(rows.screens). Called from perceive.py."""
    from . import rows
    if not hasattr(rows.screens, "wrapped"):
        rows.screens = limited(rows.screens)
