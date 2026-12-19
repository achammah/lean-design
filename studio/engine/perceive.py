"""The first half of a reading: boxes, layout, names, atoms. No verdict, no rule.

    perceive(image, emit, system="lean", finder=None) -> Perceived

1. the two YOLO finders find boxes, 2. Decision 2 names the screen (device, job, frame, arrangement) and each box,
3. the words are read, 4. Decision 2 reads the atoms of each box. `tagging.tag` then puts a name on each element."""
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from . import atoms as atom_reader, framing, names, screen, tall
from .boxes import to_share
from .framefinder import find_both
from . import presence, regions, rows, tree
import numpy as np
from .pixels import parse
from .vision import Decider
from .words import read_words

tall.install()                  # a tall page has no picture of a screen taller than a screen can be
PICTURE_SIDE = 2000
QUESTION_SIDE = 1500


class PerceiveError(RuntimeError):
    pass


@dataclass
class Perceived:
    picture: object                   # the working picture (PIL), longest side at most 2000 px; a tall picture (tall.py) keeps its size, height at most 7200
    words: list                       # [{"t", "c", "box"}] picture px
    pieces: dict                      # the plain-code pieces: images, signs, boxes, bars
    parts: list                       # one dict for each frame, see framing.py and atoms.py
    layout: dict                      # device, whole, screen, frame, arrangement
    marks: dict
    big: list                         # boxes of the sets of like frames
    decider: object
    extra: dict = field(default_factory=dict)


def shrink(image, side):
    scale = min(1.0, side / max(image.size))
    return image.resize((int(image.size[0] * scale), int(image.size[1] * scale))) if scale < 1 else image


def noun_of(part):
    from . import data
    if part["k"] == "media":
        return names.SCREEN_NAME if part.get("screen") else names.MEDIA_NAME
    return part["type"]["name"] if part.get("type") else data.atlas()["comp"][part["k"]]["n"]


def timed(function, times, name):
    """The function, wrapped so that the seconds it takes are written into times[name]."""
    def run(*args):
        start = time.time()
        try:
            return function(*args)
        finally:
            times[name] = round(time.time() - start, 2)
    return run


def perceive(image, emit=lambda event: None, system="lean", finder=None, decider=None):
    times = {}
    is_tall = tall.is_tall(image.size)
    if is_tall:                                        # a whole page or a long capture: full size, read slice by slice (tall.py)
        picture, cut = tall.working(image)
    else:
        picture, cut = shrink(image.convert("RGB"), PICTURE_SIDE), None
    width, height = picture.size
    emit({"size": [width, height]})
    find = finder or find_both
    read_text = read_words
    if is_tall:
        find = (lambda f: lambda picture: tall.frames_sliced(f, picture))(find)
        read_text = lambda picture: tall.words_sliced(read_words, picture)
    decider = decider or Decider(emit=emit)
    with ThreadPoolExecutor(6) as pool:
        emit({"stage": "words"})
        emit({"stage": "frames"})
        job_screen = pool.submit(timed(screen.read_screen, times, "layout"), decider, shrink(picture, QUESTION_SIDE))
        job_presence = pool.submit(timed(presence.ask, times, "presence"), decider, shrink(picture, QUESTION_SIDE))
        job_words = pool.submit(timed(read_text, times, "words"), picture)
        job_frames = pool.submit(timed(find, times, "frames"), picture)
        edges = framing.edges_of(picture)
        emit({"edges": [to_share(e, width, height) for e in edges if e[2] - e[0] > 12][:160]})
        words = job_words.result()
        emit({"words": [to_share(w["box"], width, height) for w in words]})
        layout, marks = job_screen.result()
        if layout is None:
            raise PerceiveError((decider.errors or ["Decision 2 did not answer."])[0])
        emit({"layout": layout})
        found = job_frames.result()
    pieces_job = ThreadPoolExecutor(1).submit(parse.take, picture, words)             # the pieces are read while the frames are named
    lines = [w["box"] for w in words]
    cleaned = tree.clean([dict(f, by=f.get("by", "a")) for f in found], lines, width, height)    # one clean tree from both finders
    cleaned = regions.read(np.array(picture.convert("L")), cleaned, lines, width, height)            # a log or a conversation read by its own structure
    cleaned = rows.read(picture, cleaned, lines, width, height, cells=False, words=words)    # rows, cells, tabs, status lines and loose lines from the structure
    parts = framing.settle(framing.make_parts(cleaned, edges, width, height, lines), lines, width, height)
    for part in parts:
        if part.get("screen"):
            part["k"], part["p"], part["type"] = "media", 1.0, None             # a picture of a screen is media for every later step
    shown = framing.screen_boxes(parts)
    words, lines, _ = framing.mask_screens(shown, words, lines, {})            # nothing inside it is read as a part of the page
    for part in parts:
        emit({"part": {"id": part["id"], "k": part["k"], "box": to_share(part["b"], width, height), "p": part["p"], "set": None}})
    provisional = {p["id"] for p in parts}
    emit({"stage": "names"})
    start = time.time()
    parts = names.name_frames(decider, picture, parts, system)
    parts = framing.join_bars(framing.merge_nested_same_kind(names.settle_twins(decider, picture, parts)), width)      # a bar is one box
    parts = names.read_media(decider, picture, parts)                         # photo or film, chart, map
    pieces = pieces_job.result()
    words, lines, pieces = framing.mask_screens(framing.screen_boxes(parts), words, lines, pieces)
    try:                                                                          # films and photos: nothing inside them but words, bars and buttons
        areas = rows.media(picture, lines)
        for key in ("images", "signs", "boxes"):
            pieces[key] = rows.keep_outside(areas, pieces.get(key, []), lines)
    except Exception:
        pass
    parts = framing.mask_media(parts, pieces, lines)                                   # nothing is measured from inside a film or a photo
    for gone in provisional - {p["id"] for p in parts}:
        emit({"name": {"id": gone, "dropped": True}})
    times["names"] = round(time.time() - start, 2)
    big = framing.group_repeats(parts)
    framing.reading_order(parts, height)
    for part in parts:
        part["name"] = noun_of(part)
        emit({"name": {"id": part["id"], "was": part["was"], "k": part["k"], "p": part["p"], "set": part["set"],
                       "box": to_share(part["b"], width, height)}})
    pieces["bars"] = framing.side_bars(parts, width, height)
    emit({"stage": "atoms"})
    start = time.time()
    atom_reader.read_atoms(decider, picture, words, pieces, parts, emit)
    times["atoms"] = round(time.time() - start, 2)
    framing.link_parents(parts, width, height)
    try:                                               # the groups of repeated items and their kinds, from the structure (rows.groups)
        groups_raw = rows.groups(parts, lines, rows.icons(picture, lines), picture)
    except Exception:                                  # a failed reading leaves the stand-in groups of the tagged screen
        groups_raw = None
    picture.picture_cut = cut                           # assemble writes it into the record
    return Perceived(picture, words, pieces, parts, layout, marks, big, decider, {"times": times, "presence": job_presence.result(), "groups_raw": groups_raw, "picture_cut": cut})
