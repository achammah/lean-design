"""Groups and their kinds of items.

A GROUP is a set of items or a container: a list, a table, a card grid, a menu, a panel. A KIND is one sort of item that a group holds
(the messages of a conversation, the rows of a list, the cards of a grid); it has an example and a count. Several kinds are fine
("one message is enough, but there can be different types of messages").

    groups(screen) -> [{"id", "kind", "name", "p", "box", "element", "kinds": [{"id", "kind", "name", "p", "count", "example",
                       "members", "box"}]}]

A stand-in: a group for each container of today's parts (engine.levels.GROUP kinds, or any
part that holds a set), a kind for each set of like parts inside it (or each kind of its direct parts). `names()` then asks the decision
model for the type of each group and the name of each kind, from a cut-out of the example and a drawing of the group with the kinds
numbered on it. All boxes are in CSS px of the tagged screen; the Assessment holds them as shares."""
from concurrent.futures import ThreadPoolExecutor

from PIL import ImageDraw

from . import data, levels
from .boxes import to_share

COLOURS = ("#e11d48", "#2563eb", "#059669", "#d97706", "#7c3aed", "#0891b2")
NONE = "none"


def union(elements):
    return (min(e.box[0] for e in elements), min(e.box[1] for e in elements), max(e.box[2] for e in elements), max(e.box[3] for e in elements))


def kinds_of(screen, holder):
    """The kinds of items inside one group element: sets of like parts, else the direct parts of one element kind."""
    inside = [e for e in screen.children(holder.id) if e.level != "atom"]
    by_like, singles = {}, []
    for e in inside:
        (by_like.setdefault(e.like, []).append(e) if e.like else singles.append(e))
    members = list(by_like.values())
    by_kind = {}
    for e in singles:
        by_kind.setdefault(e.kind, []).append(e)
    members += list(by_kind.values())
    members.sort(key=lambda m: (round(m[0].box[1] / 8), m[0].box[0]))
    out = []
    for n, m in enumerate(members, 1):
        out.append({"id": "%s.kind-%d" % (holder.id, n), "kind": m[0].kind, "name": m[0].name, "p": round(m[0].p, 3), "count": len(m),
                    "example": m[0].id, "members": [e.id for e in m], "box": list(union(m))})
    if not out:                                           # a container with no parts: it is its own example
        out.append({"id": "%s.kind-1" % holder.id, "kind": holder.kind, "name": holder.name, "p": round(holder.p, 3), "count": 1,
                    "example": holder.id, "members": [holder.id], "box": list(holder.box)})
    return out


def groups(screen):
    """The groups of a tagged screen (stand-in). A part that holds a set, or a part of a group kind that is no bigger than the screen."""
    out = []
    for e in screen.elements:
        if e.level == "atom":
            continue
        holds_set = any(c.like for c in screen.children(e.id) if c.level != "atom")
        if (e.kind in levels.GROUP or holds_set) and e.w * e.h < 0.97 * screen.width * screen.height:
            kinds = kinds_of(screen, e)
            out.append({"id": "group-%d" % (len(out) + 1), "element": e.id, "kind": e.kind, "name": e.name, "p": round(e.p, 3),
                        "box": list(e.box), "kinds": kinds})
    for g in out:                                         # the kind ids follow the group id
        for n, k in enumerate(g["kinds"], 1):
            k["id"] = "%s.kind-%d" % (g["id"], n)
    return out


def from_rows(raw, screen):
    """The groups of rows.groups (geometry) in the shape of this module: item ids (part ids) become element names, a kind keeps its
    `differs` text, the type of a group starts as the commonest kind of its items. Returns [] when there is nothing."""
    names = getattr(screen, "element_of", {})
    out = []
    for n, g in enumerate(raw or [], 1):
        items = [names[i] for i in g["items"] if i in names and screen.get(names[i])]
        if len(items) < 2:
            continue
        kinds = []
        for k in g["kinds"]:
            members = [names[i] for i in k["items"] if i in names and screen.get(names[i])]
            if not members:
                continue
            example = names.get(k["example"]) if names.get(k["example"]) in members else members[0]
            e = screen.get(example)
            kinds.append({"id": "group-%d.kind-%d" % (n, len(kinds) + 1), "kind": e.kind, "name": e.name, "p": round(e.p, 3), "count": len(members),
                          "example": example, "members": members, "box": list(union([screen.get(m) for m in members])), "differs": k.get("differs", "")})
        if not kinds:
            continue
        common = max(kinds, key=lambda k: k["count"])
        holder = max((screen.get(i) for i in items), key=lambda e: e.w * e.h)
        out.append({"id": "group-%d" % n, "element": None, "kind": common["kind"], "name": common["name"] + " group", "p": common["p"],
                    "box": [round(v, 1) for v in g["box"]], "count": len(items), "axis": g.get("axis", ""), "kinds": kinds})
    return out


def as_shares(grouped, screen):
    """The groups for the Assessment (CONTRACT E): boxes as shares of the picture; `type` is the atlas kind, `count` the items,
    a kind has its `example` box and the boxes of its `items`."""
    out = []
    for g in grouped:
        kinds = []
        for k in g["kinds"]:
            ex = screen.get(k["example"])
            kinds.append({**k, "box": to_share(k["box"], screen.width, screen.height),
                          "example": {"id": k["example"], "box": to_share(ex.box, screen.width, screen.height) if ex else None},
                          "items": [to_share(screen.get(m).box, screen.width, screen.height) for m in k["members"] if screen.get(m)]})
        out.append({**g, "type": g["kind"], "frame": g.get("element"), "count": g.get("count", sum(k["count"] for k in g["kinds"])),
                    "box": to_share(g["box"], screen.width, screen.height), "kinds": kinds})
    return out


# ---------------------------------------------------------------- names, from the decision model
def crop(picture, box, unit, pad=0.04, floor=420, ceiling=1400):
    x0, y0, x1, y1 = [v * unit for v in box]
    m = pad * max(x1 - x0, y1 - y0) + 4
    out = picture.crop([int(max(0, x0 - m)), int(max(0, y0 - m)), int(min(picture.size[0], x1 + m)), int(min(picture.size[1], y1 + m))])
    zoom = min(ceiling / max(out.size), max(1.0, floor / max(1, min(out.size))))
    return out.resize((max(8, int(out.size[0] * zoom)), max(8, int(out.size[1] * zoom)))) if abs(zoom - 1) > 0.05 else out


def drawing(picture, screen, group):
    """The cut-out of the whole group with each kind framed and numbered on its example."""
    unit = screen.unit
    image = crop(picture, group["box"], unit)
    x0, y0 = group["box"][0] * unit, group["box"][1] * unit
    m = 0.04 * max(group["box"][2] - group["box"][0], group["box"][3] - group["box"][1]) * unit + 4
    zoom = image.size[0] / max(1, (group["box"][2] - group["box"][0]) * unit + 2 * m)
    pen = ImageDraw.Draw(image)
    for n, k in enumerate(group["kinds"], 1):
        e = screen.get(k["example"])
        if e is None:
            continue
        b = [((e.box[0] * unit) - x0 + m) * zoom, ((e.box[1] * unit) - y0 + m) * zoom, ((e.box[2] * unit) - x0 + m) * zoom, ((e.box[3] * unit) - y0 + m) * zoom]
        colour = COLOURS[(n - 1) % len(COLOURS)]
        pen.rectangle(b, outline=colour, width=3)
        pen.rectangle([b[0], b[1], b[0] + 22, b[1] + 18], fill=colour)
        pen.text((b[0] + 6, b[1] + 3), str(n), fill="white")
    return image


def name_questions(group):
    """One question for the type of the group and one for each kind, with the kinds numbered as on the drawing."""
    comps = data.atlas()["comp"]
    criteria = {key: "%s. %s" % (c["n"], c["w"]) for key, c in comps.items() if c["l"] in ("organism", "molecule")}
    q = {"group": {"type": "choice", "criteria": {**criteria, NONE: "None of these."},
                   "instructions": "The first picture shows a group of items of a user interface with its kinds of items framed and numbered. "
                                   "Which component is the whole group, taken as a whole?"}}
    for n, _ in enumerate(group["kinds"], 1):
        q["kind%d" % n] = {"type": "choice", "criteria": {**criteria, NONE: "None of these."},
                           "instructions": "In the first picture the item framed and numbered %d is one example of a kind of item of this group "
                                           "(a later picture shows it large)%s. Which component is one such item, taken as a whole?"
                                           % (n, (" and it differs from the usual item: " + group["kinds"][n - 1]["differs"]) if group["kinds"][n - 1].get("differs") not in (None, "", "the usual one") else "")}
    return q


ROLES = {
    "usual": "The usual item: the plain one that most items of the group are.",
    "header": "The header line of the group: it names the columns or the group.",
    "section": "A section title between items.",
    "selected": "The selected item or the current place: it is marked as chosen.",
    "problem": "An item with a problem, a warning or a notice on it.",
    "person": "A message written by the person.",
    "agent": "A message written by the assistant or the system.",
    "tool": "A line of a tool, a step or a status.",
    "notice": "A notice, a banner or a note between the items.",
    "total": "A footer, a total or a count line.",
    "action": "A line that holds an action: a button or a field.",
}
ROLE_NAMES = {"usual": "Usual item", "header": "Header", "section": "Section title", "selected": "Selected item", "problem": "Item with a problem",
              "person": "Message of the person", "agent": "Message of the agent", "tool": "Tool line", "notice": "Notice", "total": "Total line",
              "action": "Line with an action"}


def role_questions(group):
    out = {}
    for n, k in enumerate(group["kinds"], 1):
        usual = k.get("differs") in (None, "", "the usual one")
        out["role%d" % n] = {"type": "choice", "criteria": ROLES, "instructions":
                             "In the first picture the item framed and numbered %d is one example of a kind of item of this group%s. "
                             "Which role has this kind in the group?" % (n, ", the most common one" if usual else " that differs from the usual item: " + k["differs"])}
    return out


def assign_roles(group, answers):
    """One role for each kind, no two kinds of a group with the same name: the best pairs first; a kind left with a taken role
    keeps the best free role, else its role with how it differs."""
    pairs = []
    for n, _ in enumerate(group["kinds"], 1):
        a = answers.get("role%d" % n)
        for role, p in ((a or {}).get("probabilities") or {}).items():
            if role in ROLES:
                pairs.append((p, n, role))
    taken, got = set(), {}
    for p, n, role in sorted(pairs, reverse=True):
        if n not in got and role not in taken:
            got[n] = (role, p)
            taken.add(role)
    for n, k in enumerate(group["kinds"], 1):
        if n in got:
            k["role"], k["name"], k["p"] = got[n][0], ROLE_NAMES[got[n][0]], round(got[n][1], 3)
        else:
            k["name"] = "%s, %s" % (k["name"], k.get("differs") or "other")


def name_group(decider, picture, screen, group):
    from .vision import jpeg_base64
    inputs = [{"type": "text", "text": "Picture 1: the group, its kinds framed and numbered."},
              {"type": "image", "mime_type": "image/jpeg", "data": jpeg_base64(drawing(picture, screen, group), 85)}]
    for n, k in enumerate(group["kinds"], 1):
        e = screen.get(k["example"])
        if e is not None:
            inputs += [{"type": "text", "text": "Picture of the example of kind %d, large:" % n},
                       {"type": "image", "mime_type": "image/jpeg", "data": jpeg_base64(crop(picture, e.box, screen.unit, floor=520), 85)}]
    from .decide import request
    return request(decider, inputs, {**name_questions(group), **role_questions(group)})


def best(answer, comps):
    if not answer:
        return None
    probabilities = answer["probabilities"]
    key = max(probabilities, key=probabilities.get)
    return None if key == NONE or key not in comps else (key, comps[key]["n"], round(probabilities[key], 3))


def names(decider, picture, screen, grouped, workers=16):
    """Fills the kind, name and p of each group and each of its kinds from the decision model, one call for each group.
    A failed call leaves the names of today's parts. Returns the groups."""
    comps = data.atlas()["comp"]

    def one(group):
        return group, name_group(decider, picture, screen, group)

    with ThreadPoolExecutor(workers) as pool:
        for group, answers in pool.map(one, grouped):
            got = best(answers.get("group"), comps)
            if got:
                group["kind"], group["name"], group["p"] = got
            for n, k in enumerate(group["kinds"], 1):
                got = best(answers.get("kind%d" % n), comps)
                if got:
                    k["kind"], k["item"], k["p"] = got
                k.setdefault("item", comps.get(k["kind"], {}).get("n", k["name"]))
            if answers:
                assign_roles(group, answers)
    return [g for g in grouped if repeated(g)]


MIN_GROUP_P = 0.5
MIN_ITEMS = 3


def repeated(group):
    """A group needs repeated items: sure of its type (p 0.5 or more) and at least three like items in one kind (or three items)."""
    return group["p"] >= MIN_GROUP_P and (max(k["count"] for k in group["kinds"]) >= MIN_ITEMS or group.get("count", 0) >= MIN_ITEMS)


def locate(grouped, element_ids):
    """Where offending elements stand among the groups: (group, kind, affected) for the kind with most offenders, else (None, None, 0).
    `affected` is the number of items of that kind that hold an offender: "in 11 messages of the agent"."""
    best = (None, None, 0)
    for g in grouped:
        for k in g["kinds"]:
            hit = {m for m in k["members"] for i in element_ids if i == m or i.startswith(m + ".")}
            if len(hit) > best[2]:
                best = (g, k, len(hit))
    return best
