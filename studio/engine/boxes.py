"""Small box helpers. A pixel box is [x0, y0, x1, y1]; a share box has the same four numbers as shares of the picture."""
from .pixels.seg import A as area, inter as intersection, inside, iou  # noqa: F401  (the box tools of one place)


def to_share(box, width, height):
    return [round(max(0, box[0]) / width, 4), round(max(0, box[1]) / height, 4),
            round(min(width, box[2]) / width, 4), round(min(height, box[3]) / height, 4)]


def to_pixels(share, width, height):
    return [share[0] * width, share[1] * height, share[2] * width, share[3] * height]


def union(boxes):
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]
