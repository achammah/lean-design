"""A part that floats with no anchor (the measure of LAY-5, "Do the edges of the blocks fall on a few shared lines?").

A part floats when ALL hold:
  (a) none of its four edges lies within `TOL` of the width of the screen (0.4 percent) of an edge of another part of its parent, or of the content edge of its parent;
  (b) its middle is not on the middle line of its parent within the same tolerance (a centred part is anchored);
  (c) the clear gaps to its nearest neighbour on its two axes are not both on the spacing scale that the rest of the screen uses (engine/rules/spacing.py: `merged(spacing_values(s))`,
      a value counts as a scale step when two or more gaps of other parts have it);
  (d) it is not a part that floats by design: a kind in `BY_DESIGN`, a corner button, or a part that lies over a sibling (a badge on a card).
Code measures: the figure is the distance in px from the part's nearest edge to the nearest edge of another part, with the name of that part."""

TOL = 0.004            # of the width of the screen: no typed limit of the Lean source covers it. At 0.006 (8.6 px on a 1440 px page) a box 6.2 px off is aligned
NEAR = 3.0             # a distance of up to this many tolerances is a near miss: it is a fault to check (`near`), a farther one is a clear case
BLOCKS = ("organism", "molecule")
BY_DESIGN = ("floating-button", "fab", "toast", "snackbar", "tooltip", "popover", "badge", "chip", "chat-bubble", "chat", "notification-badge", "dialog", "modal", "menu-popup")


def _content(s, parent, skip):
    """The edges that a part of this parent can stand on: its box, and the box around its children (the content edge). The screen is the parent of the top level."""
    if parent is None:
        return [0.0, float(s.width)], [0.0, float(s.height)], (s.width / 2.0)      # [least, most] of each axis
    kids = [k for k in s.children(parent.id) if k.w > 0 and k.h > 0 and k.id != skip]
    xs, ys = [parent.box[0], parent.box[2]], [parent.box[1], parent.box[3]]
    if kids:
        xs += [min(k.box[0] for k in kids), max(k.box[2] for k in kids)]
        ys += [min(k.box[1] for k in kids), max(k.box[3] for k in kids)]
    return xs, ys, (parent.box[0] + parent.box[2]) / 2.0


def _over(a, b, tol):
    """True when the two boxes share an area deeper than the tolerance in both directions: a badge on a card. Boxes that touch or cross by a hair are neighbours."""
    return min(a.box[2], b.box[2]) - max(a.box[0], b.box[0]) > tol and min(a.box[3], b.box[3]) - max(a.box[1], b.box[1]) > tol


def _scale(s, skip):
    """The spacing steps of the screen: the merged gap values that two or more gaps of other parts hold."""
    from .spacing import SPACE_TOL, merged, spacing_values
    values = [v for v in spacing_values(s) if v[1].id not in skip and v[2].id not in skip]
    return [mean for mean, members in merged(values) if len(members) >= 2], SPACE_TOL


def _gaps(e, sibs):
    """The clear gaps from e to its nearest sibling on the vertical and on the horizontal axis (None when there is none)."""
    y = [b.box[1] - e.box[3] for b in sibs if b.box[1] >= e.box[3] and min(e.box[2], b.box[2]) - max(e.box[0], b.box[0]) > 0]
    y += [e.box[1] - b.box[3] for b in sibs if b.box[3] <= e.box[1] and min(e.box[2], b.box[2]) - max(e.box[0], b.box[0]) > 0]
    x = [b.box[0] - e.box[2] for b in sibs if b.box[0] >= e.box[2] and min(e.box[3], b.box[3]) - max(e.box[1], b.box[1]) > 0]
    x += [e.box[0] - b.box[2] for b in sibs if b.box[2] <= e.box[0] and min(e.box[3], b.box[3]) - max(e.box[1], b.box[1]) > 0]
    return (min(y) if y else None), (min(x) if x else None)


def measure(s):
    """[{id, distance, edge, name, with (the id of that part), near, gaps}]: the parts that float, and the parts that nearly do (`near`: the nearest alignment is a near miss)."""
    tol = TOL * s.width
    out = []
    byid = {e.id: e for e in s.elements}
    for e in s.elements:
        if e.level not in BLOCKS or e.kind in BY_DESIGN or e.w <= 0 or e.h <= 0:
            continue
        parent = byid.get(e.parent) if e.parent else None
        if e.parent and parent is None:
            continue
        sibs = [b for b in s.elements if b.parent == e.parent and b.id != e.id and b.w > 0 and b.h > 0]
        if not sibs or any(_over(e, b, tol) for b in sibs) or (parent is not None and e.kind in BY_DESIGN):          # (d) alone: nothing to line up with; over a sibling: a badge
            continue
        xs, ys, mid = _content(s, parent, e.id)
        pid, pname = (parent.id, parent.name or parent.kind) if parent is not None else ("", "the screen")
        best = None                                               # (distance, edge, name of the part, its id): an edge lines up with the same side of another part
        for edge, at, side, own in (("left", e.box[0], 0, xs[0::2]), ("right", e.box[2], 2, xs[1::2]), ("top", e.box[1], 1, ys[0::2]), ("bottom", e.box[3], 3, ys[1::2])):
            for v, name, id_ in [(b.box[side], b.name or b.kind, b.id) for b in sibs] + [(v, pname, pid) for v in own]:
                d = abs(at - v)
                if best is None or d < best[0]:
                    best = (d, edge, name, id_)
        if best is None or best[0] <= tol:                        # (a) one edge stands on another
            continue
        if abs((e.box[0] + e.box[2]) / 2.0 - mid) <= tol:         # (b) centred on the middle line of its parent
            continue
        scale, step = _scale(s, {e.id})
        gy, gx = _gaps(e, sibs)
        on = [g is not None and any(abs(g - m) <= step for m in scale) for g in (gy, gx)]
        if all(on):                                               # (c) both gaps are steps of the screen's own scale
            continue
        out.append({"id": e.id, "distance": best[0], "edge": best[1], "name": best[2], "near": best[0] <= NEAR * tol,
                    "gaps": (gy, gx), "with": best[3]})
    return out



RULES = {}            # a measure file of LAY-5 (engine/rules/layout_balance.py): it holds no rule of its own, but every file of this folder is read for RULES
