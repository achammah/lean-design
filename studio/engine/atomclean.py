"""Reading of the atoms from the pixels, before the screen is tagged (thresholds in docs/ENGINE.md, "Boxes and reading").

    clean(gray, parts, words) -> None        edits the atoms of the parts in place

1. Two words on one line whose gap is wider than WORD_GAP_EM of their type size are two labels (a word space is 0.25 to 0.33 em).
2. A first piece of at most ICON_CHARS letters before such a gap is an icon that the word reader took for letters ("Il Reporting"): it becomes an icon atom.
3. The lines of one paragraph (same kind, same left edge, same size, a gap under LINE_GAP of a line) are one atom.
4. Two text atoms on one place (an overlap above OVERLAP_SHARE of the smaller) are told by `overlapped`, so the weaker one feeds no other rule."""
import numpy as np

from .pixels import findings

WORD_GAP_EM = 0.6          # a blank run wider than this share of the type size splits a line into two labels
ICON_CHARS = 2             # a first piece of at most this many characters before a split is a glyph, not a word
LINE_GAP = 0.9             # lines of one paragraph: the gap between two lines is under this share of a line's box height
SAME_SIZE = 0.15           # ... and their box heights differ by less than this share
LEFT_EDGE = 2.0            # ... and their left edges (or centres) differ by at most this many px
OVERLAP_SHARE = 0.5        # two texts overlap when this share of the smaller box lies on the other
TEXT_KINDS = ("label", "tab", "text", "button", "link", "caption", "hint", "select", "tag", "title", "body", "heading")
MERGE_KINDS = ("body", "title", "caption", "text", "heading")
MAX_LINE_WORDS = 12


def runs(gray, box):
    """Blank runs between the first and last inked column of a box: [(x_start, width)] in picture px."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    crop = gray[max(0, y0):y1, max(0, x0):x1].astype(float)
    if crop.size < 12 or crop.shape[1] < 6:
        return []
    ground = np.median(np.concatenate([crop[0], crop[-1], crop[:, 0], crop[:, -1]]))
    dev = np.abs(crop - ground)
    if dev.max() < 24:
        return []
    ink = (dev > max(24.0, 0.3 * dev.max())).any(axis=0)
    cols = np.flatnonzero(ink)
    if len(cols) < 2:
        return []
    out, start = [], None
    for i in range(cols[0], cols[-1] + 1):
        if not ink[i]:
            start = i if start is None else start
        elif start is not None:
            out.append((x0 + start, i - start))
            start = None
    return out


def split_points(gray, atom, word_count, size):
    """The word boundaries (index after which a wide gap sits) of one single-line text atom, with the x of each gap: [(boundary, x_start, width)]."""
    box = atom["b"]
    if word_count < 2 or (box[3] - box[1]) > 2.0 * size:
        return []
    wide = [r for r in runs(gray, box) if r[1] > WORD_GAP_EM * size]
    if not wide:
        return []
    words = atom["t"].split()
    total = sum(len(w) for w in words)
    out = []
    for x, width in wide:
        centre = (x + width / 2 - box[0]) / max(1.0, box[2] - box[0]) * total
        best = min(range(1, len(words)), key=lambda k: abs(sum(len(w) for w in words[:k]) - centre))
        if best not in [o[0] for o in out]:
            out.append((best, x, width))
    return sorted(out)


def pieces_of(gray, atom, size, confidence):
    """The atoms that one text atom is made of: [atom] when no gap is wide, else one atom for each piece; a glyph piece in front becomes an icon atom."""
    words = atom["t"].split()
    cuts = split_points(gray, atom, len(words), size)
    if not cuts:
        return [atom]
    out, first, x_left = [], 0, atom["b"][0]
    edges = [(k, x, w) for k, x, w in cuts] + [(len(words), atom["b"][2], 0)]
    for k, x, w in edges:
        text = " ".join(words[first:k])
        right = x if k < len(words) else atom["b"][2]
        box = [x_left, atom["b"][1], right, atom["b"][3]]
        glyph = (not out) and len(edges) > 1 and len(text) <= ICON_CHARS and k < len(words) and len(" ".join(words[k:])) >= 3
        piece = {**atom, "b": box, "i": list(box), "t": "" if glyph else text}
        if glyph:
            piece["a"], piece["p"] = "icon", atom.get("p", 0.5)
        out.append(piece)
        first, x_left = k, x + w
    return out


def box_h(b):
    return b[3] - b[1]


def one_paragraph(a, b):
    """Is b the next line of the paragraph that a ends: same kind, left edges or centres together, like heights, a gap under LINE_GAP of a line."""
    if a["a"] != b["a"] or a["a"] not in MERGE_KINDS or not a["t"] or not b["t"] or b["b"][1] < a["b"][1]:
        return False
    h = max(box_h(a["b"]), box_h(b["b"]))
    if abs(box_h(a["b"]) - box_h(b["b"])) > SAME_SIZE * h + 1.5 or not (-0.2 * h <= b["b"][1] - a["b"][3] <= LINE_GAP * h):
        return False
    left = abs(a["b"][0] - b["b"][0]) <= LEFT_EDGE
    centre = abs((a["b"][0] + a["b"][2]) / 2 - (b["b"][0] + b["b"][2]) / 2) <= LEFT_EDGE
    return (left or centre) and len(a["t"].split()) + len(b["t"].split()) <= 4 * MAX_LINE_WORDS


def merge_lines(atoms, words=None, by_box=None):
    """The atoms with the lines of one paragraph joined: the text in reading order, the box of the lines together."""
    out = []
    for a in sorted(atoms, key=lambda z: (round(z["b"][0] / 4), z["b"][1])):
        last = out[-1] if out else None
        if last is not None and one_paragraph(last, a):
            last.setdefault("line_h", box_h(last["b"]))                  # the height of one line, for the size of the type
            confidence = min((by_box or {}).get(id(last.get("i")), {}).get("c", 1.0), (by_box or {}).get(id(a.get("i")), {}).get("c", 1.0))
            box = [min(last["b"][0], a["b"][0]), last["b"][1], max(last["b"][2], a["b"][2]), a["b"][3]]
            last.update(b=box, i=list(box), t=last["t"] + " " + a["t"], p=min(last["p"] or 1.0, a["p"] or 1.0), tail=a["t"])          # `tail`: the last line
            last["lines"] = last.get("lines", 1) + 1
            if words is not None:
                words.append({"t": last["t"], "c": confidence, "box": last["i"]})
                if by_box is not None:
                    by_box[id(last["i"])] = words[-1]
        else:
            out.append(dict(a))
    return out


def overlapped(atoms):
    """{index of the weaker atom: index of the one it lies under} for text atoms that lie on each other."""
    out = {}
    for i, a in enumerate(atoms):
        for j in range(i + 1, len(atoms)):
            b = atoms[j]
            if not a["t"] or not b["t"] or j in out or i in out:
                continue
            w = min(a["b"][2], b["b"][2]) - max(a["b"][0], b["b"][0])
            h = min(a["b"][3], b["b"][3]) - max(a["b"][1], b["b"][1])
            if w > 0 and h > 0 and w * h > OVERLAP_SHARE * min((a["b"][2] - a["b"][0]) * box_h(a["b"]), (b["b"][2] - b["b"][0]) * box_h(b["b"])):
                weak = i if (a["p"] or 0) < (b["p"] or 0) else j
                out[weak] = j if weak == i else i
    return out


def clean(gray, parts, words):
    """Edit the atoms of every part: split, glyphs to icons, paragraphs joined. The word dicts of the pieces are added to `words`."""
    by_box = {id(w["box"]): w for w in words}
    for p in parts:
        new = []
        for a in p["atoms"]:
            if a["t"] and a["a"] in TEXT_KINDS and len(a["t"].split()) >= 2:
                word = by_box.get(id(a.get("i"))) or {"t": a["t"], "box": a["b"], "c": 1.0}
                size = findings.em({"t": a["t"], "box": a["b"]})
                made = pieces_of(gray, a, size, word.get("c", 1.0))
                if made != [a] and word in words:
                    words.remove(word)                                     # the line is now its pieces
                for piece in made:
                    if made != [a] and piece["t"]:
                        words.append({"t": piece["t"], "c": word.get("c", 1.0), "box": piece["i"]})
                        by_box[id(piece["i"])] = words[-1]
                    new.append(piece)
            else:
                new.append(a)
        p["atoms"] = merge_lines(new, words, by_box) if len(new) > 1 else new
