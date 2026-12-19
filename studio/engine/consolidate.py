"""The recommendation, by code (studio/DECIDE.md, "The text of a change"): one failed question gives one change.

A change is one act on some elements. Two failed questions join only when they ask for the same act (same `prop`, same direction
of the target) on the same elements; the other rule then stands in `also`. A rule with two failed questions gives two changes and
its points are shared between them, so score + sum(points) = 100 still holds. The words come from the question's fields
(`name`, `now`, `do`, `done`, `why`; the rule's `say`) with slots {n} {at} {now} {want} {main}; a question without them gets the old
text built from the rule's `fix`, the fact and the `kept` text. No model writes a word. Figures that make no sense are dropped."""
import re
from collections import defaultdict

from . import data, decide, groups as groups_module, placecheck, scope, score as scoring
from .boxes import to_share
from .rules import all_rules

KIND_P = 0.6               # a kind word is used only when the naming gave it with this p; else 'part'
MIN_ROLE_P = 0.5            # an atom whose kind was named with less confidence is not named in a change
NAME_LIMIT = 42
TITLE_LIMIT = 60
FIRST, THEN = 3, 8
ORDINALS = ("first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth")


# ---------------------------------------------------------------- names of places
def ordinal(n):
    return ORDINALS[n - 1] if 1 <= n <= len(ORDINALS) else "%dth" % n


def noun(e):
    return e.name.lower()


def side(screen, e):
    """Where an element stands on the screen: at the top, at the bottom, at the left, at the right, in the middle."""
    cx, cy = (e.box[0] + e.box[2]) / 2 / max(screen.width, 1), (e.box[1] + e.box[3]) / 2 / max(screen.height, 1)
    if cy < 0.18:
        return "at the top"
    if cy > 0.85:
        return "at the bottom"
    return "at the left" if cx < 0.3 else "at the right" if cx > 0.7 else "in the middle"


PLAIN = {"label": "label", "value": "figure", "icon": "icon", "icon-button": "icon button", "button": "button", "button-primary": "button", "tag": "tag",
         "time": "date", "title": "title", "name": "name", "body": "paragraph", "subtitle": "caption", "caption": "caption", "axis-x": "axis number",
         "axis-y": "axis number", "axis-right": "axis number", "legend": "legend name", "count": "number", "link": "link", "tab": "tab", "price": "price",
         "delta": "change", "column-head": "column head", "key": "key", "hint": "hint", "select": "menu", "crumb": "path step", "unit": "unit",
         "more": "three-dot menu", "avatar": "picture of a person", "logo": "logo", "image": "picture", "input": "field", "textarea": "text area",
         "search-field": "search field", "checkbox": "tick box", "switch": "switch", "eyebrow": "small heading", "total": "total", "old-price": "price",
         "compare": "comparison", "scope": "period", "help": "help text", "error": "error text", "close": "close button", "chevron": "arrow", "badge": "badge",
         "progress-bar": "progress bar", "radio": "choice", "slider": "slider", "pager": "page number", "illustration": "drawing"}
NOT_A_THING = {"divider", "spacer", "grip", "dot"}


def plain_noun(e):
    """The word that a person uses for what is drawn there ('the three-dot menu', 'the icon'); frames use their kind in words."""
    if e.p < KIND_P:                                   # a kind that the naming step gave with little confidence is no word to use
        return "part"
    if e.level == "atom":
        return PLAIN.get(e.kind, "mark")
    return noun(e)


def clean_words(text):
    """The words of a line without the strays of reading: '(_)', a lone symbol or letter in front, doubled blanks."""
    text = re.sub(r"\(\s*_?\s*\)", "", text or "").strip()
    first = text.split(" ", 1)
    if len(first) == 2 and len(first[0]) == 1 and (not first[0].isalnum() or first[0] in "vV" or (first[0].islower() and first[1][:1].isupper())):
        text = first[1]
    text = re.sub(r"\s+[&|\u2022\u00b7~>\u203a+*#@/\\-]$", "", text)             # a lone symbol after the last word is a mark that was read as a letter (an icon): "NEWS ROOM &"
    return " ".join(text.split())


def plural(noun_):
    return noun_ if noun_.endswith("s") else noun_[:-1] + "ies" if noun_.endswith("y") and noun_[-2:-1] not in "aeiou" else noun_ + "s"


LATIN_OK = re.compile(r"^[\w\s.,:;\u20ac$\u00a3%+\-\u2013/#'\u2019\u201c\u201d&@!?()*\u2022\u00b7\u00d7\u203a>|]+$")


def real_words(text, letters=2, strict=False):
    """True when a line reads as real words or figures of the picture: one alphabet (Latin, with the accents of Western languages),
    at least `letters` letters, a vowel in every long word, no run of marks."""
    if not text or not LATIN_OK.match(text):
        return False
    if any(ord(c) > 0x24F and not c.isspace() and c not in "\u20ac\u2013\u2019\u201c\u201d\u2022\u00b7\u00d7\u203a" for c in text):
        return False
    if any(0x100 <= ord(c) <= 0x24F for c in text):                      # Latin Extended: a misread glyph on an English screen
        return False
    if re.search(r"(^|\s)[-_*]\w", text):                               # a mark glued to a word: a misread letter
        return False
    tokens = re.findall(r"[^\W\d_]+", text)
    if sum(len(t) for t in tokens) < letters and (strict or not re.search(r"\d", text)):
        return False
    return all(re.search(r"[aeiouy\u00e0-\u00ff]", t, re.I) or len(t) <= 4 or t.isupper() for t in tokens)


def clean_name(text):
    """The words of a part when they are a clean name: no open bracket, no cut word ('...'), no bar or stray mark. '' otherwise."""
    text = " ".join((text or "").split())
    if not text or text.count("(") != text.count(")") or text.count("[") != text.count("]"):
        return ""
    if re.search(r"(\.\.+|\u2026)$", text) or re.search(r"[a-z][A-Z]", text) or re.search(r"[|\\<>{}~^_=]", text) or re.search(r"\d[^\W\d_]{3,}", text) or re.search(r"[^\W\d_]\d+[^\W\d_]", text):
        return ""
    tokens = re.findall(r"[^\W\d_]+", text)
    if re.search(r"([^\W\d_])\1\1", text) or (len(text.split()) > 1 and any(len(t) == 1 and t not in "AIaI" for t in tokens)) \
            or (len(tokens) == 1 and len(text) <= 3 and text.islower()):          # a fragment read from a picture: a run of one letter, a lone letter, a short lower-case scrap
        return ""
    if len(re.findall(r"[^\W\d_]", text)) < 0.55 * len(text.replace(" ", "")):          # mostly digits and marks: a stamp, no name
        return ""
    return text


def own_words(screen, e):
    """The words on an element, when every line of them was read surely, are real words or figures, and are short."""
    atoms = [a for a in screen.inside(e.id) if a.level == "atom" and a.text] if e.level != "atom" else [e]
    if not atoms or not all(getattr(screen, "sure", {}).get(a.id, False) for a in atoms):
        return ""
    text = clean_words(" ".join(a.text.strip() for a in atoms if a.text))
    if len(re.findall(r"\w", text)) < max(2, 0.5 * len(text)) or not real_words(text):
        return ""
    return clean_name(text) if len(text) <= 28 else ""


def name_of(screen, e):
    """A part by its own clean words, or None: a part is never named by a neighbour."""
    return ("\u201c%s\u201d" % own_words(screen, e)) if own_words(screen, e) else None


def kind_word(e):
    """The plain word for the kind of a part: text, button, icon, label, heading; a frame by its own name."""
    if e.level != "atom":
        return noun(e) if e.p >= KIND_P else "part"
    if e.p < KIND_P:
        return "text" if e.text else "part"
    if e.kind in ("button", "button-primary", "icon-button"):
        return "button"
    if e.kind in ("icon", "chevron", "close", "more", "logo", "avatar", "illustration", "image"):
        return "icon"
    if e.kind in ("label", "tag", "badge", "eyebrow", "column-head", "key", "unit"):
        return "label"
    if e.kind in ("title", "subtitle"):
        return "heading"
    return "text" if e.text else "part"


def names_of(screen, ids):
    """[(id, name)] of the parts that can be named by words (their own or a neighbour's), one entry for each distinct name."""
    out, seen = [], set()
    for i in ids:
        e = screen.get(i)
        n = name_of(screen, e) if e is not None else None
        if n and n not in seen:
            seen.add(n)
            out.append((i, n))
    return out


def holder_phrase(screen, holder):
    """'the top bar', 'the side navigation at the left': a frame by its kind (and its side when the screen has several of its kind)."""
    peers = [o for o in screen.elements if o.kind == holder.kind and o.level != "atom"]
    return "the %s%s" % (noun(holder), (" " + side(screen, holder)) if len(peers) > 1 else "")


def on_media(screen, e):
    """True when a part lies inside a film or photo and is neither words nor a button on it: a window, the digits of a product's own
    display, a light on a fryer give nothing."""
    holder = screen.get(e.parent) if e.parent else None
    owned = holder is None or holder.kind != "media"            # text of its own part (a headline, a button row) lies ON the film; text that the
    if e.kind == "media" or (owned and ((e.level == "atom" and e.text) or e.kind in ("button", "button-primary", "icon-button"))):   # film itself holds (a
        return False                                            # display, a label on the product) has no part of its own
    for m in screen.elements:
        if m.kind == "media" and m is not e and not e.id.startswith(m.id + ".") or (m.kind == "media" and e.id.startswith(m.id + ".")):
            if e.box[0] >= m.box[0] - 1 and e.box[1] >= m.box[1] - 1 and e.box[2] <= m.box[2] + 1 and e.box[3] <= m.box[3] + 1:
                return True
    return False


BUTTON_KINDS = ("button", "button-primary", "icon-button")
ACTION_HOLDERS = ("button-row", "toolbar", "top-bar", "form", "dialog", "page-header", "filter-bar", "panel", "card", "pricing-card", "alert", "list-item", "menu", "popover")
CAPITAL_LABEL_HOLDERS = ("text-block", "section-header", "title", "stat", "page-header", "record-header", "list-item", "table", "list")


def button_like(screen, e):
    """True when a part named a button is one: it stands alone or in a row of actions, has room around its word, is no segment of a
    two-way switch, and is no short capital label beside a heading or inside a line of text (a tag)."""
    if e.kind not in BUTTON_KINDS:
        return True
    answered = getattr(screen, "button_answers", {}).get(e.id)       # the decision model decides; the check below is the fallback
    if answered:
        return max(answered, key=answered.get) == "button"
    return check_button(screen, e)


def check_button(screen, e):
    """The check on the part's own measures (the fallback when the decision model did not answer)."""
    holder = screen.get(e.parent) if e.parent else None
    mates = [o for o in screen.elements if o is not e and o.parent == e.parent and o.kind in BUTTON_KINDS]
    for o in mates:                                                   # two boxes that touch side by side are a switch or a segmented control
        near_x = max(o.box[0] - e.box[2], e.box[0] - o.box[2])
        overlap_y = min(e.box[3], o.box[3]) - max(e.box[1], o.box[1])
        if near_x < 6 and overlap_y > 0.6 * min(e.h, o.h) and len(mates) <= 2:
            return False
    text = (e.text or "").strip()
    letters = [c for c in text if c.isalpha()]
    capitals = bool(letters) and len(text) <= 14 and all(c.isupper() for c in letters)
    plain = not e.fill and not e.radius                                  # a thin outline with square corners and no ground: a label, not a button
    action_row = holder is not None and holder.kind in ("button-row", "toolbar", "top-bar", "filter-bar", "dialog", "form", "page-header")
    if capitals and plain and e.kind != "button-primary" and not action_row:
        return False
    return True


def kind_key(e):
    """The kind of part that e is repeated as: the same action in each row of a table has one key (its set, else its kind and words)."""
    return e.like or ("%s|%s" % (e.kind, e.text.strip()) if e.level == "atom" and e.text else e.id)


PAGERS = ("pagination", "tabs", "pager", "stepper", "breadcrumb")
HEAD_HOLDERS = ("page-header", "top-bar", "dialog", "form", "button-row", "toolbar", "card", "pricing-card", "panel")


def main_parts(screen, main_ids, elements, lead):
    """The parts that stay as they are ({main}): each must break nothing in this change's own list, be of the kind the change speaks of,
    and never be a pager, a tab or a row action when a single button stands in the header or at the end of a form. For a question about
    buttons with no part that passes, the single button of the header or form is taken when there is one. [] when none passes."""
    kinds = scope.kinds_for(lead["rule"], lead["key"])
    listed = {kind_key(screen.get(i)) for i in elements if screen.get(i)}
    family = {screen.get(i).kind for i in elements if screen.get(i)}

    def ok(e):
        if kind_key(e) in listed and e.id in elements:
            return False
        if kinds is not None:
            return e.kind in kinds and button_like(screen, e) and not repeated_action(screen, e) and not pager(screen, e)
        return e.kind in family and not pager(screen, e)

    chosen = [i for i in main_ids if ok(screen.get(i))]
    if not chosen and kinds is not None and set(kinds) & set(BUTTON_KINDS):
        pool = [e for e in screen.elements if e.kind in kinds and e.text and button_like(screen, e) and not repeated_action(screen, e) and not pager(screen, e)
                and (screen.get(e.parent).kind if e.parent and screen.get(e.parent) else "") in HEAD_HOLDERS]
        pool.sort(key=lambda e: (not e.fill, e.kind != "button-primary", e.box[1]))
        chosen = [pool[0].id] if pool and pool[0].fill else []
    return chosen


def pager(screen, e):
    holder = screen.get(e.parent) if e.parent else None
    return holder is not None and holder.kind in PAGERS or e.kind in ("tab", "pager")


def repeated_action(screen, e):
    """The same action in three rows or more."""
    key = kind_key(e)
    return sum(1 for o in screen.elements if kind_key(o) == key) >= 3


def part_label(e):
    """What a part with no words of its own is: its kind from the naming step ('Icon', 'Divider', 'List item'); 'Empty box' when it has none."""
    if e.level == "atom":
        word = PLAIN.get(e.kind) or (e.kind.replace("-", " ") if e.kind else "")
        if not word or word in ("mark", "part"):
            word = "text" if e.text else "empty box"
    else:
        word = noun(e) or "empty box"
    word = word.replace("list item", "row").replace("text block", "text")                  # a designer's word for the engine's kind
    return word[:1].upper() + word[1:]


def nth(n):
    return "%d%s" % (n, "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))


ROW_HOLDERS = ("table", "list", "conversation", "menu", "card-grid", "description-list", "log", "feed")      # holders whose children are read as rows, counted from the top
ROW_WORDS = {"conversation": "message"}                                                      # what a row of this holder is called by a designer
NOT_SAID = ("text block", "list item")                                                       # engine kinds that no name may hold


def row_of(screen, e):
    """(row element, holder, row number counted from the top of the holder) for the nearest row of a table, list or conversation that holds e, or None."""
    node = e
    while node is not None:
        holder = screen.get(node.parent) if node.parent else None
        if holder is not None and holder.kind in ROW_HOLDERS:
            rows = sorted((o for o in screen.elements if o.parent == holder.id and o.kind == node.kind), key=lambda o: (o.box[1], o.box[0]))
            if len(rows) > 1:
                return node, holder, rows.index(node) + 1
        node = holder
    return None


def place_of(screen, e):
    """Where a part is, in a designer's words: 'row 8 of the table', 'message 2 of the conversation'; outside rows, the clean holder it stands in ('in the top
    bar') or the region of the screen ('at the bottom right'). Never an engine kind such as 'text block' or 'list item'."""
    found = row_of(screen, e)
    if found:
        _, holder, number = found
        return "%s %d of the %s" % (ROW_WORDS.get(holder.kind, "row"), number, noun(holder))
    node = screen.get(e.parent) if e.parent else None
    while node is not None and any(w in noun(node) for w in NOT_SAID):
        node = screen.get(node.parent) if node.parent else None
    if node is not None and node.level != "atom":
        return "in " + holder_phrase(screen, node)
    return place_words(screen, e)


def parts_of(screen, ids, also=()):
    """EVERY marked part, one entry for each: {"id","ids","name","kind","count","box","boxes","own"}. `name` is the part's own clean words, else what it is
    ('Icon'); two entries that read the same, among these parts and the `also` parts (the other list of the same change), get their place ('Checkout, row 8 of
    the table'); two in one row are told by their order in it ('..., 2nd button'); '(1 of 2)' only when nothing else tells them apart. Never the bare
    word 'Part'. No cap. Returns the entries of `ids`."""
    out = []
    for i in dict.fromkeys(list(ids) + [x for x in also if x not in ids]):
        e = screen.get(i)
        if e is None or e.kind in NOT_A_THING:
            continue
        words = own_words(screen, e)
        out.append({"id": e.id, "ids": [e.id], "name": words or part_label(e), "own": bool(words), "words": words, "kind": kind_word(e), "count": 1, "box": list(e.box), "boxes": [list(e.box)]})
    out.sort(key=lambda q: (q["box"][1], q["box"][0]))
    seen = defaultdict(list)
    for q in out:
        seen[q["name"]].append(q)
    for name, group in seen.items():
        if len(group) > 1:
            for q in group:
                place = place_of(screen, screen.get(q["id"]))
                q["name"] = "%s, %s" % (name, place) if place else name
    again = defaultdict(list)
    for q in out:
        again[q["name"]].append(q)
    for group in again.values():                      # the place reads the same (two in one row): their order from the left
        if len(group) > 1:
            for k, q in enumerate(sorted(group, key=lambda q: (q["box"][0], q["box"][1])), 1):
                q["name"] += ", %s %s" % (nth(k), q["kind"] if q["kind"] != "part" else q["name"].split(",")[0].lower())
    final = defaultdict(list)
    for q in out:
        final[q["name"]].append(q)
    for group in final.values():                      # nothing else tells them apart: their number among them
        if len(group) > 1:
            for k, q in enumerate(group, 1):
                q["name"] += " (%d of %d)" % (k, len(group))
    mine = set(ids)
    return [q for q in out if q["id"] in mine]


def group_kind(screen, ids):
    """The kind word of a list of parts: their common kind word, 'text' when all carry words, else 'part'."""
    es = [screen.get(i) for i in dict.fromkeys(ids) if screen.get(i) is not None and screen.get(i).kind not in NOT_A_THING]
    kinds = {kind_word(e) for e in es}
    if len(kinds) == 1:
        return next(iter(kinds)), len(es)
    return ("text" if all(e.level == "atom" and e.text for e in es) else "part"), len(es)


def quoted(names):
    names = ["\u201c%s\u201d" % n for n in names]
    return names[0] if len(names) == 1 else " and ".join(names)


def examples(screen, ids, limit=2):
    """Up to two own clean words of the parts, in reading order, each of a different text."""
    out = []
    for q in parts_of(screen, ids):
        if q["own"] and q["words"] not in out and len(re.findall(r"[^\W\d_]", q["words"])) >= 3:
            out.append(q["words"])
    return out[:limit]


def at_words(screen, ids, mode="do", limit=2):
    """The parts of a change in a count and a kind: 'these 12 texts' (do), '12 texts, such as “A” and “B”' (now). A part is never named by a
    neighbour. Empty when no part."""
    kind, n = group_kind(screen, ids)
    if not n:
        return ""
    if mode == "do":
        return "this %s" % kind if n == 1 else "these %d %s" % (n, plural(kind))
    shown = examples(screen, ids, limit)
    base = "1 %s" % kind if n == 1 else "%d %s" % (n, plural(kind))
    return base + (", such as %s" % quoted(shown) if shown else "")


def main_words(screen, ids, also=()):
    """The parts that stay: up to two named by their own words, else by what they are and where ('the button at the bottom right'); two that would read the
    same are told apart by their place inside their holder ('Text, 1st in the message at the top'); else a count."""
    es = [i for i in dict.fromkeys(ids) if screen.get(i) is not None]
    entries = parts_of(screen, es, also)
    if 0 < len(entries) <= 2:
        said = [("\u201c%s\u201d" % q["words"]) if q["own"] else "the %s %s" % (q["kind"], place_words(screen, screen.get(q["id"]))) for q in entries]
        if len(said) == 2 and said[0] == said[1]:
            said = [("\u201c%s\u201d" % q["words"]) if q["own"] else q["name"] for q in entries]
            if said[0] == said[1]:
                said = ["%s (1 of 2)" % said[0], "%s (2 of 2)" % said[1]]
        return " and ".join(said)
    return "the part marked as kept" if len(es) == 1 else "the %d parts marked as kept" % len(es)


# ---------------------------------------------------------------- figures and slots
def number(x):
    x = round(float(x), 1)
    return str(int(x)) if x == int(x) else str(x)


def want_words(want, unit):
    if want is None:
        return ""
    if any(isinstance(w, str) for w in want):
        return " or ".join(str(w) for w in want if w is not None)
    if len(want) != 2:
        return ""
    lo, hi = want
    u = (" " + unit) if unit else ""
    if lo is not None and hi is not None:
        return ("%s%s" % (number(lo), u)) if lo == hi else "%s to %s%s" % (number(lo), number(hi), u)
    if lo is not None:
        return "at least %s%s" % (number(lo), u)
    return "at most %s%s" % (number(hi), u)


def bare_want(want, unit, template):
    """The target as a figure only (a question's own text says 'at least' or 'at most'); no unit when the text puts one after the slot."""
    if want is None or any(isinstance(w, str) for w in want) or len(want) != 2:
        return want_words(want, unit)
    lo, hi = want
    after_slot = re.search(r"\{want\}\s+(?:[\w-]+\s+){0,2}?%s\b" % re.escape(unit), template or "") if unit and not unit.startswith(":") else None      # '{want} top-level items': the unit stands after the slot already
    u = "" if re.search(r"\{want\}\s*(:1|px|pixels|%|percent)", template or "") or not unit or after_slot else " " + unit
    if lo is not None and hi is not None:
        return ("%s%s" % (number(lo), u)) if lo == hi else "%s to %s%s" % (number(lo), number(hi), u)
    return "%s%s" % (number(lo if lo is not None else hi), u)


def bare(value, unit, template, slot):
    """A figure as the template wants it: with no unit when the text puts one after the slot ('{now}:1')."""
    u = "" if not unit or re.search(r"\{%s\}\s*(:1|px|pixels|%%|percent)" % slot, template or "") else (unit if unit.startswith(":") else " " + unit)
    return number(value) + u


def now_words(fact):
    if fact is None or not isinstance(fact.now, (int, float)):
        return ""
    return number(fact.now) + (" " + fact.unit if fact.unit else "")


def clip(text, limit):
    """The text cut at a word, never with an ellipsis; a sentence ends with a full stop."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:- ")
    while True:
        shorter = re.sub(r"[\s,]+(and|or|of|the|a|to|in|on|with|than|at|by|\d+)$", "", cut)
        if shorter == cut:
            return cut
        cut = shorter


VERBS = {"carry": "carries", "stay": "stays", "stand": "stands", "are": "is", "have": "has", "keep": "keeps", "show": "shows", "get": "gets", "need": "needs"}


def agree(text):
    """After the slots are filled a sentence reads as one: 'Only “Save” carry colour' becomes 'carries'; '; at most 3 hues' joins with a comma."""
    def single(m):
        return "%s %s" % (m.group(1), VERBS[m.group(2)])
    text = re.sub(r"(Only (?:\u201c[^\u201d]+\u201d|the [a-z -]+? (?:left|right|above|below) of \u201c[^\u201d]+\u201d|the [a-z -]+? at the (?:top|bottom|left|right|centre|middle)(?: right| left)?)) (%s)\b" % "|".join(VERBS), single, text)
    text = text.replace("; at most", ", with at most")
    text = re.sub(r"\b1 (other )?(buttons|texts|parts|icons|links|tags|figures)\b", lambda m: "1 %s%s" % (m.group(1) or "", m.group(2)[:-1]), text)
    return text


def fill(template, **slots):
    return agree(re.sub(r"\{(\w+)\}", lambda m: str(slots.get(m.group(1), "")), template or "").replace("  ", " ").strip())


def fill_whole(template, **slots):
    """Like `fill`, but a sentence of the template that holds a figure slot (want, now, n) with no value is left out whole: a sentence with a hole in it ('until it reaches :1', 'holds items or
    fewer') says nothing the person can act on."""
    kept = [x for x in re.split(r"(?<=[.!?;])\s+", template or "") if all(str(slots.get(k, "")).strip() or slots.get(k) == 0 for k in SLOT.findall(x) if k in ("want", "now", "n"))]
    text = re.sub(r";$", ".", " ".join(kept).strip())
    text = re.sub(r";(\s)", r".\1", text)
    rest = [x for x in re.split(r"(?<=[.!?])\s+", text) if all(str(slots.get(k, "")).strip() for k in SLOT.findall(x))]        # a sentence about a part that is not named ('Draw as outlines.') goes, when another sentence stays
    return fill(" ".join(rest) if rest else text, **slots)


def sentence(text):
    text = text.strip()
    return text if not text or text[-1] in ".!?" else text + "."


# ---------------------------------------------------------------- the target
def used_values(screen, prop):
    if prop == "size":
        return sorted({round(e.ink.size) for e in screen.texts() if e.ink.size})
    if prop == "weight":
        return sorted({e.ink.weight for e in screen.texts()})
    if prop == "radius":
        return sorted({round(e.radius) for e in screen.elements if e.radius})
    return []


def meet(wants):
    lo = max([w[0] for w in wants if w and len(w) == 2 and w[0] is not None], default=None)
    hi = min([w[1] for w in wants if w and len(w) == 2 and w[1] is not None], default=None)
    return None if lo is not None and hi is not None and lo > hi else (lo, hi)


def target(screen, prop, wants):
    """The value to ask for: inside every limit, and a value the screen already uses when one lies inside."""
    wants = [w for w in wants if w]
    if not wants or any(len(w) != 2 or any(isinstance(x, str) for x in w) for w in wants):
        return wants[0] if wants else None
    got = meet(wants)
    if got is None:
        return wants[0]
    lo, hi = got
    inside = [v for v in used_values(screen, prop) if (lo is None or v >= lo) and (hi is None or v <= hi)]
    if inside:
        v = min(inside, key=lambda v: abs(v - (lo if lo is not None else hi)))
        return (v, v)
    return got


def direction(want):
    if not want or len(want) != 2 or any(isinstance(x, str) for x in want):
        return ""
    lo, hi = want
    return "up" if lo is not None and hi is None else "down" if hi is not None and lo is None else "set"


# ---------------------------------------------------------------- units and joins
def descendants(screen, ids):
    """The elements inside the given ones, with the elements themselves."""
    out = []
    for i in ids:
        out += [e.id for e in screen.elements if e.id == i or e.id.startswith(i + ".")]
    return list(dict.fromkeys(out))


def on_place(facts, screen, places):
    """For a question judged by the model with a place and no failed fact: the facts of the rule that measure inside that place.
    Returns (lead fact or None, the measured parts inside the place)."""
    inside = set(descendants(screen, places))
    best = None
    for f in facts:
        hit = [i for i in f.at if i in inside]
        if hit and decide.failed(f) and isinstance(f.now, (int, float, str)) and decide.sensible(f) and best is None:
            best = (f, hit)
    return best if best else (None, [])


MEASURED_RULES = ("TYPE-4", "TYPE-5", "COLOR-6", "SPACE-6", "AFFORD-6", "DENS-3", "LAY-5")     # rules whose fact is a number with a limit: the number decides; a rule is added here only with its own test (test_measured_rules.py)
ONLY_KEYS = {"LAY-5": ("floats",)}           # of these rules only the named questions are decided by the measure (LAY-5: a part that floats; its other questions stay with the model)
LEAST_FIGURE = {"LAY-5": 12}                 # a float decides only from this figure (px); under it (a near miss: a box on a government page 6 px off) it stays a change to check
OWN_BOX_RULES = ("SPACE-6", "AFFORD-6")      # a control size decides only on a control whose own box is known (`hit`: the box of its holder): the box of its text is no size of the control


def own_box(screen, ids):
    """The ids among `ids` whose size is the size of the control itself: an atom with its holder's box (`hit`). A part that is a control is a holder row, which a sure change does not show (`complete`)."""
    return [i for i in ids if screen.get(i) is not None and screen.get(i).hit]


def measured_decides(decision, entries, screen=None):
    """A fact that is a measured number and breaks its rule's own limit makes its question fail, whatever the model said: the rule is broken, the question is sure,
    and p grows with the excess over the limit (0.7 at the limit, 1.0 at twice the limit). A question that only the measure made fail is told in
    `v["by_measure"]`: when two rules charge one fact, the rule that the model judged stays (`merge_twins`), so the measure never changes which twin stays."""
    for rule_id in MEASURED_RULES:
        v = decision.verdicts.get(rule_id)
        entry = entries.get(rule_id) or {}
        keys = [a["key"] for a in entry.get("ask", [])]
        if v is None or not keys:
            continue
        sure_at = decide.real_thresholds()[0]
        if not v.get("real") and v["v"] in ("broken", "partly"):      # a verdict in the old form (yes and cut): its failed questions go into the new form first, so the measure does not drop them
            v["real"] = {k: 1.0 for k in decide.failed_questions(v) if k in keys}
        v.setdefault("judged_p", dict(v.get("real", {})))           # what the model said, before the measure moved it
        before = {k for k, q in v["judged_p"].items() if q >= sure_at}
        asks = {a["key"]: a for a in entry.get("ask", [])}
        for key, facts in decide.facts_by_question(v, keys, rule_id).items():
            if rule_id in ONLY_KEYS and key not in ONLY_KEYS[rule_id]:
                continue
            facts = [f for f in facts if getattr(f, "ask", "") == key or (asks[key].get("from") and f.says.startswith(asks[key]["from"]))]     # only a fact that names its question: never one given to it by its place in the list
            hard = [f for f in facts if isinstance(f.now, (int, float)) and f.want and any(x is not None for x in f.want) and f.holds is False]
            if rule_id in LEAST_FIGURE:                   # a clear case only: a figure under the least stays with the model, as a change to check
                hard = [f for f in hard if f.now >= LEAST_FIGURE[rule_id]]
            if rule_id in OWN_BOX_RULES:                  # only a control measured on its own box
                hard = [f for f in hard if screen is not None and own_box(screen, f.at)] if screen is not None else []
            if not hard:
                continue
            f = hard[0]
            now = f.now
            if rule_id in OWN_BOX_RULES:
                now = min(screen.get(i).side for i in own_box(screen, f.at))
            limit = next(x for x in f.want if x is not None)
            excess = min(1.0, abs(now - limit) / abs(limit)) if limit else 1.0
            v.setdefault("real", {})[key] = max(v.get("real", {}).get(key, 0), 0.95)
            v["v"], v["p"] = "broken", max(v["p"], round(0.7 + 0.3 * excess, 3))
            if key not in before:
                v.setdefault("by_measure", []).append(key)


def units(decision, screen, entries):
    """One unit for each failed question of each broken or partly kept rule."""
    out = []
    for rule_id, v in decision.verdicts.items():
        keys = decide.failed_questions(v)
        if not keys:
            continue
        blind = [k for k in keys if "%s.%s" % (rule_id, k) in scope.blind_keys()]
        if blind and len(blind) == len(keys):                  # every failed question is one that a picture cannot judge: the rule costs nothing
            v.update(v="not_visible", p=1.0, real={}, why="a picture cannot show it")
            continue
        keys = [k for k in keys if k not in blind]
        entry = entries.get(rule_id) or {}
        withdrawn = []
        by_question = decide.facts_by_question(v, keys, rule_id)
        for key in keys:
            facts = by_question[key]
            if key in v.get("by_measure", ()):             # a question that the measure made fail has its own fact only: one that stood in its place in the list is another question's (it would put the change on other parts)
                own = next((a for a in entry.get("ask", []) if a["key"] == key), {}).get("from")
                facts = [f for f in facts if getattr(f, "ask", "") == key or (own and f.says.startswith(own))]
            at = [i for f in facts for i in f.at if screen.get(i)]
            lead = facts[0] if facts else None
            by_measure = bool(at)
            if not at:
                placed = [i for i, _ in decision.places.get("%s.%s" % (rule_id, key), []) if screen.get(i)]
                mine = [f for f in v["facts"] if not any(a.get("from") and f.says.startswith(a["from"]) for k2, a in
                        ((a2["key"], a2) for a2 in entry.get("ask", [])) if k2 != key) and getattr(f, "ask", key) in (key, "")]          # a fact of another question of the rule is not this one's measure
                found, hit = on_place(mine, screen, placed) if placed else (None, [])
                if found is not None:                    # the rule's own measure, run on the parts that the model marked
                    lead, at = found, hit
                else:
                    at = placed
            checked = not by_measure or "%s.%s" % (rule_id, key) in placecheck.CHECK_MEASURED      # a fact that lists a hint, or the text box of a control, is no proof either
            if checked and at and not placecheck.keep(rule_id, key, screen, at):       # the model marked parts that the rule's own measure does not confirm: withdrawn
                withdrawn.append(key)
                continue
            if checked:
                at = placecheck.keep(rule_id, key, screen, at)
            kinds = scope.kinds_for(rule_id, key)
            if kinds is not None:                            # a question about buttons names buttons: parts of another kind, or whose kind was
                at = [i for i in at if screen.get(i).kind in kinds and (screen.get(i).level != "atom" or screen.get(i).p >= MIN_ROLE_P)
                      and (not set(kinds) & set(BUTTON_KINDS) or button_like(screen, screen.get(i)))]   # named with little confidence, go
            qp = v.get("real", {}).get(key)
            lead_ask = next((a for a in entry.get("ask", []) if a["key"] == key), None)
            out.append({"rule": rule_id, "key": key, "entry": entry, "qp": qp, "sure": (qp is None or qp >= decide.real_thresholds()[0]) and (lead_ask is None or lead_ask.get("sure", True) is not False),
                        "facts": facts, "lead": lead, "at": list(dict.fromkeys(at)),
                        "prop": lead.prop if lead else "", "dir": direction(lead.want) if lead else "",
                        "ask": next((a for a in entry.get("ask", []) if a["key"] == key), None)})
        if withdrawn:                                       # the question is no fault of this screen: it costs nothing and shows no change
            for key in withdrawn:
                v.get("real", {}).pop(key, None)
            left = [k for k, p in v.get("real", {}).items() if p >= decide.real_thresholds()[1]]
            if not [u for u in out if u["rule"] == rule_id] and not left:
                v.update(v="not_visible", p=1.0, real={}, why="the measure of the marked parts does not confirm it")
    return out


def same_act(a, b):
    if a["rule"] == b["rule"] and a["key"] == b["key"]:
        return True
    if not a["prop"] or a["prop"] != b["prop"] or a["dir"] != b["dir"] or not a["at"] or not b["at"]:
        return False
    x, y = set(a["at"]), set(b["at"])
    return x <= y or y <= x


def joined(unit_list):
    """Groups of units that ask for the same act on the same elements."""
    groups = []
    for u in unit_list:
        home = next((g for g in groups if any(same_act(u, m) for m in g)), None)
        (home.append(u) if home else groups.append([u]))
    return groups


# ---------------------------------------------------------------- the words of a change
MEASURES = {"contrast": ("contrast", ":1"), "size": ("height", "px"), "height": ("height", "px"), "width": ("width", "px"), "measure": ("width", "px"),
            "gap": ("gap", "px"), "inset": ("gap", "px"), "count": ("count", ""), "words": ("count", "")}
STOCK = re.compile(r"\bthe screen\b|\bthe limit\b", re.I)               # a place or a figure left as a stock word: in the name, the now and the do
ORDINAL = r"(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)"


def tagging_ordinal(screen):
    """An ordinal before the name of an element kind ('the fifth list item') is our own tagging; 'the first word' is plain English."""
    nouns = sorted({e.name.lower() for e in screen.elements}, key=len, reverse=True)
    return re.compile(r"\b%s\s+(?:%s)\b" % (ORDINAL, "|".join(re.escape(n) for n in nouns)), re.I) if nouns else None
VERB = r"\b(is|are|has|have|says|show|shows|compete|competes|stand|stands|carry|carries|use|uses|look|looks|end|ends|miss|misses|hold|holds|lie|lies|appear|appears|need|needs|get|gets|mix|mixed|do|does)\b"
SLOT = re.compile(r"\{(\w+)\}")


def sign_of(want):
    if not want or len(want) != 2 or any(isinstance(x, str) for x in want):
        return "", None
    lo, hi = want
    if lo is not None and hi is None:
        return "\u2265", lo
    if hi is not None and lo is None:
        return "\u2264", hi
    return ("=", lo) if lo == hi else ("\u2208", None)


def value_on(screen, e, fact):
    """The figure measured on one part, with its unit."""
    kind = MEASURES.get(fact.prop)
    if fact.prop == "edge":                                                  # LAY-5.floats: the distance of the part's nearest edge to the nearest edge of another part, on the one part the fact names
        return ("edge", float(fact.now), "px") if e.id in fact.at and isinstance(fact.now, (int, float)) else None
    if fact.prop == "depth" and e.kind in ("list", "tree"):                 # DENS-3.nest: the lists on the chain of parents, itself included
        from .rules.density import list_depth
        return "depth", float(next((d for d, x in list_depth(screen)[0] if x.id == e.id), 0)), "levels"
    if kind is None and fact.prop != "size":             # only the measures that a part carries: contrast, size, height, width, gap, count
        return None
    if fact.prop == "contrast" and e.ink and e.ink.contrast:
        return kind[0], round(float(e.ink.contrast), 1), ":1"
    if fact.prop == "size" and fact.says.startswith("Smallest control"):          # AFFORD-6: the size of a control is its short side, never the size of its text
        return "size", round(float(e.side), 1), "px"
    if fact.prop == "size" and fact.unit != "px" and fact.unit:                  # a ratio ('times the body'): the figure of the fact, on the one part it names, never the px of its text
        return ("size", float(fact.now), fact.unit) if isinstance(fact.now, (int, float)) and e.id in fact.at and len(fact.at) == 1 else None
    if fact.prop in ("size",) and e.ink and e.ink.size:
        return "size", round(float(e.ink.size), 1), "px"
    if fact.prop == "measure" and e.ink and e.ink.lines >= 2:          # a line length is characters to a line, not pixels
        return "width", round(len(e.text) / e.ink.lines, 1), "characters"
    if fact.prop == "height" and e.hit:                  # a control pressed on its holder's box: its size is the short side of that box, never the height of its text
        return "height", round(float(e.side), 1), "px"
    if fact.prop == "measure" and e.text and fact.unit == "characters":           # a one-line text: its line is its whole text, never its width in pixels
        return "width", float(len(e.text)), "characters"
    if fact.prop in ("height", "width", "measure"):
        return kind[0], round(float(e.h if fact.prop == "height" else e.w), 1), "px"
    return None                       # a count or a gap is no figure of one part: the text counts them, the parts stay named


def evidence_of(screen, fact, elements, goal):
    """One entry for each marked part: the figure measured on it, its unit, the sign and the limit."""
    if fact is None:
        return []
    sign, limit = sign_of(goal if goal is not None else fact.want)
    out = []
    for i in elements:
        e = screen.get(i)
        got = value_on(screen, e, fact) if e is not None else None
        if got is None:
            continue
        item = {"part": i, "name": own_words(screen, e), "kind": kind_word(e), "box": list(e.box), "measure": got[0], "value": got[1], "unit": got[2], "sign": sign,
                "want": None if limit is None else round(float(limit), 1)}
        if e.ink:
            item.update(size=round(float(e.ink.size), 1) if e.ink.size else None, weight=e.ink.weight, colour=e.ink.colour)
        out.append(item)
    return out


def constant(name):
    import json
    from .paths import ENGINE_DATA
    with open(ENGINE_DATA / "constants.json", encoding="utf-8") as handle:
        return json.load(handle)[name]["value"]


COLOUR_RULES = ("COLOR-", "HIER-8", "HIER-11", "CRAFT-5", "DEPTH-")


def evidence_rows(screen, fact, rule_id, part_ids, numeric, sign, limit, lead=None, goal=None, names=None):
    """One row for each listed part, with the part's own fact for the rule: the figure measured on it with its unit; else the words that
    break the rule (measure "word") or the colour that breaks it (measure "colour"); else its height. Never an empty value."""
    have = {x["part"]: x for x in numeric}
    out = []
    for i in part_ids:
        e = screen.get(i)
        if e is None:
            continue
        if i in have:
            out.append(dict(have[i]))
            continue
        colour = (e.ink.colour if e.ink and e.ink.colour else "") or e.fill
        text = " ".join((e.text or "").split())
        if fact is not None and fact.prop == "weight" and e.ink:
            measure, value, unit = "weight", e.ink.weight, ""
        elif fact is not None and fact.prop == "colour" and colour:
            measure, value, unit = "colour", colour, ""
        elif rule_id.startswith(COLOUR_RULES) and colour:
            measure, value, unit = "colour", colour, ""
        elif text:
            measure, value, unit = "word", text[:60], ""
        elif colour:
            measure, value, unit = "colour", colour, ""
        else:
            measure, value, unit = "word", "no word", ""
        row = {"part": i, "name": own_words(screen, e), "kind": kind_word(e), "box": list(e.box), "measure": measure, "value": value, "unit": unit, "sign": "", "want": None}
        if e.ink:
            row.update(size=round(float(e.ink.size), 1) if e.ink.size else None, weight=e.ink.weight, colour=e.ink.colour)
        out.append(row)
    grey = neutral_grey(screen)
    ask = (lead["rule"], lead["key"]) if lead else ("", "")
    for row in out:
        e = screen.get(row["part"])
        if row["measure"] == "contrast" and e.ink and e.ink.colour:
            row["now_colour"] = e.ink.colour                          # the colour beside its ratio
        if ask == ("COPY-4", "case"):
            row["value"] = core_words(e.text)
        if ask == ("AFFORD-10", "one"):
            row.update(measure="fill", value="filled", unit="", now_colour=e.fill or None)
        if ask == ("HIER-8", "budget") and e.ink:
            row.update(measure="style", value="weight %d, colour %s" % (e.ink.weight, e.ink.colour), unit="")
        row["holder"] = e.level in HOLDER_LEVELS
        if names and row["part"] in names:
            row["name"] = names[row["part"]]
        row["target"] = target_of(screen, lead or {"rule": rule_id, "key": ""}, e, row, grey, goal)
    return out


def table_problems(rule_id, rows):
    """Why a list of rows cannot be a table of a sure change: a row with no target, or a holder where the rule does not speak of holders."""
    out = []
    if any(not r.get("target") or r["target"].get("value") in (None, "") for r in rows):
        out.append("a row has no target")
    if rule_id not in FRAME_RULES and any(r.get("holder") for r in rows):
        out.append("a row is a holder")
    return out


def complete(w):
    """A sure change names its parts, one evidence row for each with a value, and a measured figure with its limit."""
    figure = w.get("figure")
    return bool(w["parts_named"]) and bool((w.get("done") or "").strip()) and figure is not None and figure.get("now") is not None and figure.get("want") is not None \
        and len(w["evidence"]) == len(w["parts_named"]) and all(x["value"] not in (None, "") for x in w["evidence"]) \
        and not table_problems(w["lead"]["rule"], w["evidence"])


JOB = {"interactive": "a press (a button or a link)", "state": "a status", "data": "data in a chart"}


def measured_end(screen, lead, fact, ids, main_raw, main_ids, t):
    """The change says how much to change (`do`) and the figure that proves it (`done`): the bold-and-colour change names how many texts to set
    plain; the colour-job change names the two jobs that the colour has. Returns (texts, unmet): unmet when the amount or the jobs cannot be told."""
    from collections import Counter
    from .rules import colour as colour_rules
    rule, key = lead["rule"], lead["key"]
    t = dict(t)
    if rule == "HIER-8" and key == "budget" and fact is not None:
        found = re.search(r"emphasis: (\d+) of (\d+)", fact.says or "")
        limit = fact.want[1] if fact.want and len(fact.want) == 2 else None
        if not (found and limit is not None and ids):
            return t, True
        carrying, total = int(found.group(1)), int(found.group(2))
        amount = min(len(ids), carrying - int(total * limit / 100))
        if amount < 1:
            return t, True
        names = main_words(screen, main_ids, ids) if main_ids else ""
        t["do"] = "Set %d of these %d texts in regular weight and plain grey, the smallest first.%s" % (amount, len(ids), (" Keep bold or colour on %s." % names) if names else "")
        t["done"] = "At most %d percent of the texts are bold or coloured." % limit
    if rule == "COLOR-3" and key == "few" and fact is not None and fact.want and len(fact.want) == 2 and fact.want[1] is not None:
        t["done"] = "At most %d accent colours stay on the screen." % int(fact.want[1])
    if rule == "COLOR-8" and key == "role":
        mine = Counter(colour_rules.sure_role(screen, i) for i in ids if colour_rules.sure_role(screen, i))
        other = Counter(colour_rules.sure_role(screen, i) for i in main_raw if colour_rules.sure_role(screen, i))
        if not mine or not other:
            return t, True
        here, there = mine.most_common(1)[0][0], other.most_common(1)[0][0]
        if here == there:
            return t, True
        t["now"] = "This colour marks %s on %d parts and %s on %d other parts." % (JOB.get(here, here), sum(mine.values()), JOB.get(there, there), sum(other.values()))
        t["done"] = "The colour keeps one job: %s." % JOB.get(there, there)
    return t, False


def worst(evidence, sign):
    values = [x["value"] for x in evidence if isinstance(x["value"], (int, float))]
    return None if not values else (max(values) if sign == "\u2264" else min(values))


def limit_fact(verdict, ask):
    """The rule's own fact that this question names (`from`) and that carries a numeric limit, even when it holds on the screen; None when there is none."""
    start = (ask or {}).get("from")
    if not start or not isinstance(start, str):
        return None
    return next((f for f in verdict.get("facts", []) if f.says.startswith(start) and f.want and len(f.want) == 2 and not any(isinstance(x, str) for x in f.want)
                 and any(x is not None for x in f.want)), None)


def words_of(screen, group, decision, weights):
    """The fields of one change from the lead unit of the group: the question's own text (`name`, `now`, `do`, `done`, `why`) with the slots
    filled from the rule's facts on the marked parts. `weak` is set when a slot has no value or the text is a stock sentence."""
    lead = max(group, key=lambda u: weights[u["rule"]] * decision.verdicts[u["rule"]]["p"])
    ask, entry = lead["ask"], lead["entry"]
    elements = list(dict.fromkeys(i for u in group for i in u["at"]))
    fact = lead["lead"]
    wants = [u["lead"].want for u in group if u["lead"] is not None and u["lead"].want is not None]
    if fact and fact.prop == "size" and fact.unit not in ("px", ""):         # a ratio ('times the body'): the limit as it is; the sizes the screen uses are pixels, no value of it
        goal = meet([w for w in wants if w and len(w) == 2]) or fact.want
    else:
        goal = target(screen, fact.prop, wants) if fact else None
    unit = fact.unit if fact else ""
    if goal is None and fact is None:                      # no measure on the marked parts: the limit of the rule's own fact for this question still exists (COLOR-6: 4.5:1)
        own = limit_fact(decision.verdicts[lead["rule"]], lead["ask"])
        if own is not None:
            goal, unit = own.want, own.unit
    evidence = evidence_of(screen, fact, elements, goal)
    sign, _ = sign_of(goal if goal is not None else (fact.want if fact else None))
    texts = {k: str((ask or {}).get(k, "")) for k in ("name", "now", "now0", "do", "done", "why")}
    all_text = " ".join(texts[k] for k in ("now", "do", "done", "why"))
    now_value = worst(evidence, sign) if evidence else None
    if now_value is None and fact is not None and isinstance(fact.now, (int, float)):
        now_value = fact.now
    now_text = fact.now if fact is not None and isinstance(fact.now, str) and fact.now.strip() else ""         # a quoted list of words, not a figure
    main_ids = list(dict.fromkeys(i for u in group for f in ([u["lead"]] if u["lead"] is not None else []) + list(u["facts"]) for i in getattr(f, "main", [])))
    main_raw = [i for i in main_ids if screen.get(i)]
    main_ids = main_parts(screen, main_raw, elements, lead)
    kinds_of_parts = {kind_key(screen.get(i)) for i in elements if screen.get(i)}     # the same action in each row of a table is one kind
    main_kinds = {kind_key(screen.get(i)) for i in main_ids}
    at_ids = [i for i in elements if kind_key(screen.get(i)) not in main_kinds] if main_ids else elements       # the main one is not restyled
    at_ids = select_ids(screen, lead, fact, list(at_ids))
    now_ids = list(elements) + [m for m in main_ids if m not in elements] if (lead["ask"] or {}).get("now", "").find("{n}") >= 0 else list(elements)
    listed_parts = sum(q["count"] for q in parts_of(screen, now_ids))                  # the number in the text is the number of things it then lists
    many = len([i for i in (at_ids or elements) if screen.get(i)]) != 1
    if not main_ids:                                                      # nothing stays: a sentence that keeps a part says nothing
        for k in ("do", "done", "why"):
            kept = [x for x in re.split(r"(?<=[.!?:])\s+", texts[k]) if "{main}" not in x]
            texts[k] = " ".join(kept) if kept else ("" if k != "do" else texts[k])
        all_text = " ".join(texts[k] for k in ("now", "do", "done", "why"))
    if not main_ids:                                      # 'an icon in the style of {main}' with nothing to be like: the phrase goes, the act stays
        texts["do"] = re.sub(r"\s+(?:in the style of|like|as|to match|beside|from)\s+\{main\}(?=[.,;]|$)", "", texts["do"])
    if not elements:                                      # 'On {at}: add a chip': with no place named the lead-in goes, the act stays
        for k in ("do", "now", "done", "why"):
            texts[k] = re.sub(r"^(?:On|At|In) \{at\}:\s*(\w)", lambda m: m.group(1).upper(), texts[k])
    texts["now"] = re.sub(r"\bAt \{at\}", "In {at}", texts["now"])
    head = re.match(r"^(.*?)[:,]\s*(?:among them\s+)?\{at\}\.?$", texts["now"])
    if head and not re.search(VERB, re.sub(r"\bthat (?:are|is)\b", "", head.group(1))):
        texts["now"] = head.group(1) + ". It affects {at}."                  # a fragment gets a subject and a verb
    else:
        texts["now"] = re.sub(r"[:,]\s*(?:among them\s+)?\{at\}\.?$", " ({at}).", texts["now"])
    texts["do"] = texts["do"].replace("the text of {at}", "{at}")
    if many:
        texts["do"] = texts["do"].replace("lighten its background", "lighten their background")
    slots = {"n": listed_parts, "at": at_words(screen, at_ids or elements, "do") if elements else "",
             "now": bare(now_value, unit, all_text, "now") if now_value is not None else now_text,
             "want": bare_want(goal, unit, all_text) if goal is not None else "", "main": main_words(screen, main_ids, at_ids or elements) if main_ids else ""}
    new = bool(ask) and all(texts[k].strip() for k in ("name", "do"))
    weak, slotted, slots_met = False, False, False
    if fact is not None and isinstance(now_value, (int, float)) and "{now}" in texts["now"] and float(now_value).is_integer() and unit in ("points", "keys", "boxes", "radii", "values", "hues") \
            and int(now_value) != listed_parts:
        weak = True                                    # a count of another thing than the parts listed: the change says no figure
    if fact is not None and isinstance(now_value, (int, float)) and goal is not None and not any(isinstance(w, str) for w in goal) and len(goal) == 2:
        lo, hi = goal                                              # a figure must be on the wrong side of its limit: 'only 25 ... needs 8' is no measure
        if (lo is not None and hi is None and now_value >= lo) or (hi is not None and lo is None and now_value <= hi) or (lo is not None and lo == hi and "only" in texts["now"] and now_value > lo):
            now_value, evidence, weak = None, [], True
            slots_met = True
    if new:
        used = set(SLOT.findall(all_text)) & set(slots)
        slotted = bool(used - {"main"})
        if slots_met:                                    # the measure says the limit is met: no sentence may say 'only 34 ... needs 12' or ask to reach what is reached
            slots = dict(slots, want="", now="")
        if any(not slots[k] and slots[k] != 0 for k in used):         # a slot has no value: only the text without a measure can be said
            weak = True
            now_t = texts["now0"] or re.sub(r"\{\w+\}", "", texts["now"])
            name, now = texts["name"], fill(now_t, **slots)
            do, done, why = fill_whole(texts["do"], **slots), fill_whole(texts["done"], **slots), fill_whole(texts["why"], **slots)
        else:
            now_slots = dict(slots, at=at_words(screen, at_ids or elements, "now") if elements else "")        # the now lists everything counted, the do lists what changes
            name, now = texts["name"], fill(texts["now"] if elements else (texts["now0"] or texts["now"]), **now_slots)
            do, done, why = fill(texts["do"], **slots), fill(texts["done"], **slots), fill(texts["why"], **slots)
            weak = weak or not elements
            if goal is not None and now_value is not None and len(goal) == 2 and not any(isinstance(x, str) for x in goal) and (goal[0] is None) != (goal[1] is None) \
                    and unit in (":1", "px", "percent") and bare_want(goal, unit, "").split(" ")[0] not in now:
                limit = number(goal[0] if goal[1] is None else goal[1])
                now = sentence(now.rstrip(".")) + " The rule asks %s %s%s." % ("at least" if goal[1] is None else "at most", limit, unit if unit.startswith(":") else " " + unit)
    else:                                              # the old text: a stock sentence, until the question has its fields
        weak = True
        template = entry.get("fix") or data.rules()[lead["rule"]]["title"].rstrip(".")
        name = fill(template, at="the screen", want=slots["want"] or "the limit", now=slots["now"] or "its present value")
        now = (fact.says + (" (limit: %s)" % fact.limit if fact.limit else "")) if fact else (ask or {}).get("no", data.rules()[lead["rule"]]["title"])
        do = fill(template, at=slots["at"] or "the screen", want=slots["want"] or "the limit", now=slots["now"] or "its present value")
        done, why = entry.get("kept", ""), ""
    if new and not done.strip():                       # no measure and no part to keep left a sentence out: the rule's own plain statement of the good state says what is done
        done = (entry.get("kept") or "").strip()
    texts_out = {"name": clip(sentence(name).rstrip("."), TITLE_LIMIT if not new else NAME_LIMIT), "now": sentence(now),
                 "do": sentence(do), "done": sentence(done) if done else "", "why": sentence(why) if why else ""}
    parts = parts_of(screen, at_ids or elements, main_ids)
    narrowed = bool(parts) and bool(at_ids) and not main_ids and len(at_ids) < len(elements) and set(at_ids) <= set(elements)
    if narrowed:                                       # the rule's own check left some marked places out (a label in a code, a text already in sentence case): the change lists the places it names
        elements = [i for i in elements if i in set(at_ids)]
    texts_out, unmet = measured_end(screen, lead, fact, [q["id"] for q in parts], main_raw, main_ids, texts_out)
    weak = weak or unmet
    if narrowed and isinstance(now_value, (int, float)) and fact is not None and now_value == fact.now and float(now_value).is_integer():
        now_value = len(parts)                          # a count over the whole screen is the count of the parts that the change names
    figure = {"now": now_value, "want": goal, "unit": unit} if (fact is not None and now_value is not None and goal is not None) else None
    if figure is None and parts:                          # no measure of the rule: the parts that break it, against none allowed
        figure = {"now": len(parts), "want": (None, 0), "unit": plural(group_kind(screen, [q["id"] for q in parts])[0])}
    rows = evidence_rows(screen, fact, lead["rule"], [q["id"] for q in parts], evidence, sign, None, lead, goal, {q["id"]: q["name"] for q in parts})
    if rows and not table_problems(lead["rule"], rows):                    # the table makes the act exact
        noun_ = TARGET_NOUN.get(rows[0]["target"]["kind"], "value")
        many = len(rows) != 1
        kind_ = group_kind(screen, [q["id"] for q in parts])[0]
        what = ("these %d %s" % (len(rows), plural(kind_))) if many else "this %s" % kind_
        if rows[0]["target"]["kind"] == "outline":
            act = "Draw these %d buttons as outlines." % len(rows) if many else "Draw this button as an outline."
        elif (lead["rule"], lead["key"]) == ("DENS-3", "nest"):
            act = "Merge each of these %d lists into the list that holds it." % len(rows) if many else "Merge this list into the list that holds it."
        elif lead["rule"] == "NAV-3":
            act = "Write the name of each of these %d parts beside it." % len(rows) if many else "Write the name of this part beside it."
        else:
            act = "Change %s to the %s in %s." % (what, noun_, "their row" if many else "its row")
        keep = parts_of(screen, main_ids, [q["id"] for q in parts])
        if (lead["rule"], lead["key"]) == ("AFFORD-10", "one"):
            reason = main_reason(screen, main_ids[0], list(elements) + list(main_raw)) if len(main_ids) == 1 else None
            if reason:
                texts_out["do"] = "%s Keep %s filled, because %s." % (act, main_words(screen, main_ids, [q["id"] for q in parts]), reason)
            else:
                weak = True                                    # the engine cannot tell which button is the main one: the change is possible
        else:
            texts_out["do"] = act + ((" Keep %s as %s." % (main_words(screen, main_ids, [q["id"] for q in parts]), "it is" if len(keep) == 1 else "they are")) if keep else "")
    named = bool(parts)
    spoken = " ".join(texts_out[k] for k in ("name", "now", "do"))
    ordinal = tagging_ordinal(screen)
    stock = STOCK.search(spoken) or (ordinal is not None and ordinal.search(" ".join(texts_out[k] for k in ("name", "now", "do", "done"))))
    sure = bool(elements) and named and not weak and not stock and not (slotted and figure is None)
    out = {"broken": broken_text(texts_out["name"], texts_out["now"], texts_out["do"], texts_out["done"]), "lead": lead, "elements": elements, "fact": fact, "goal": goal, "evidence": evidence, "parts_named": parts, "keep": parts_of(screen, main_ids, [q["id"] for q in parts]), "figure": figure, "sure_text": sure, **texts_out}
    out["evidence"] = rows
    return out


# ---------------------------------------------------------------- the table of a sure change: what each element is now, what it must become
HOLDER_LEVELS = ("organism", "molecule", "template", "page")      # a holder (card, bar, list, section) holds other things: a row names the thing inside it
FRAME_RULES = ("DENS-1", "DENS-3", "DENS-6", "LAY-5", "LAY-9", "GEST-5", "XCON-1", "XCON-7", "CRAFT-5", "DEPTH-4")      # rules that speak of a frame itself
KEEP_UPPER_MAX = 6          # 2 to 6 capitals that the screen never writes in lower case are a code (EXPORT, INFO), not a label to rewrite


def _rgb(hex_):
    h = (hex_ or "").lstrip("#")
    return tuple(int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)) if re.fullmatch(r"[0-9a-fA-F]{6}", h) else None


def _lum(rgb):
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_of(a, b):
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def reach_contrast(fg, bg, limit):
    """The colour of the same hue and saturation as fg whose lightness changes least until it reaches `limit` on bg (hex); None when none does."""
    import colorsys
    f, g = _rgb(fg), _rgb(bg)
    if f is None or g is None:
        return None
    h, l, sat = colorsys.rgb_to_hls(*f)
    best = None
    for direction in (-1, 1):
        for step in range(0, 201):
            level = l + direction * step * 0.005
            if not 0 <= level <= 1:
                break
            rgb = tuple(round(c * 255) / 255 for c in colorsys.hls_to_rgb(h, level, sat))        # the colour as the code writes it
            if contrast_of(rgb, g) >= limit:
                if best is None or step < best[0]:
                    best = (step, rgb)
                break
    return "#%02x%02x%02x" % tuple(round(c * 255) for c in best[1]) if best else None


def neutral_grey(screen):
    """The screen's own neutral text grey: the commonest low-saturation ink colour of its texts that is not near white."""
    import colorsys
    from collections import Counter
    count = Counter()
    for e in screen.texts():
        rgb = _rgb(e.ink.colour)
        if rgb and colorsys.rgb_to_hls(*rgb)[2] < 0.2 and 0.05 < colorsys.rgb_to_hls(*rgb)[1] < 0.9:
            count[e.ink.colour.lower()] += 1
    return count.most_common(1)[0][0] if count else None


def is_code(screen, e):
    """A label that stays as it is: a token with a digit or a slash, or 2 to 6 capitals that the screen never shows in lower case."""
    text = " ".join((e.text or "").split())
    if not text:
        return True
    for token in text.split(" "):
        if re.search(r"[\d/]", token):
            return True
        if token.isupper() and 2 <= len(token) <= KEEP_UPPER_MAX and not any(token.lower() in (o.text or "") for o in screen.elements if o.level == "atom" and o is not e):
            return True
    return False


def core_words(text):
    """The words of a text without the symbols at its start and end ('• My Inbox' -> 'My Inbox', 'Create New -' -> 'Create New')."""
    return re.sub(r"^[^\w]+|[^\w]+$", "", " ".join((text or "").split()))


def sentence_case(text):
    """The words with a capital on the first letter of the first word only; a word with a capital inside (SendMessage, iPhone) is a name and stays."""
    out = []
    for i, w in enumerate(core_words(text).split(" ")):
        name = bool(re.search(r"[a-z][A-Z]", w)) or bool(re.search(r"\d", w))
        out.append((w[:1].upper() + w[1:] if name else w[:1].upper() + w[1:].lower()) if i == 0 else (w if name else w.lower()))
    return " ".join(out)


def is_words(text):
    """False for a reading that is no words: a first token of one letter other than A or I ('E AIL', an icon read as a letter)."""
    tokens = core_words(text).split(" ")
    return bool(tokens[0]) and not (len(tokens[0]) == 1 and tokens[0].isalpha() and tokens[0] not in ("A", "I", "a", "i")) and real_words(core_words(text), letters=2)


def style_change(e, grey):
    """What a bold or coloured text changes to be plain: (weight to set or None, colour to set or None); None when it changes nothing."""
    import colorsys
    rgb = _rgb(e.ink.colour)
    coloured = bool(rgb) and colorsys.rgb_to_hls(*rgb)[2] >= 0.2 and (grey is not None)
    weight = 400 if e.ink.weight >= 500 else None
    colour = grey if coloured else None
    return (weight, colour) if weight or colour else None


def place_words(screen, e):
    """Where a part stands on the screen, in words: 'at the bottom right', 'at the top', 'in the middle'."""
    cx, cy = (e.box[0] + e.box[2]) / 2 / max(screen.width, 1), (e.box[1] + e.box[3]) / 2 / max(screen.height, 1)
    v = "top" if cy < 0.33 else "bottom" if cy > 0.66 else ""
    h = "left" if cx < 0.33 else "right" if cx > 0.66 else ""
    return "in the middle" if not v and not h else "at the " + " ".join(x for x in (v, h) if x)


def ground_behind(screen, e):
    """The colour behind a part: the fill of its nearest holder that has one, else the commonest ground of the texts."""
    from collections import Counter
    holder = screen.get(e.parent) if e.parent else None
    while holder is not None:
        if holder.fill:
            return holder.fill
        holder = screen.get(holder.parent) if holder.parent else None
    grounds = Counter(t.ink.ground for t in screen.texts() if t.ink.ground)
    return grounds.most_common(1)[0][0] if grounds else "#ffffff"


def text_colour(screen):
    from collections import Counter
    colours = Counter(t.ink.colour for t in screen.texts() if t.ink.colour)
    return colours.most_common(1)[0][0] if colours else None


def outline_of(screen, e):
    """The outline that a filled button becomes: no fill, a 1 px line and the label in the button's present fill when that reaches 3:1 on the ground behind it, else in the screen's text colour."""
    ground, fill = _rgb(ground_behind(screen, e)), _rgb(e.fill)
    colour = e.fill if fill and ground and contrast_of(fill, ground) >= 3.0 else text_colour(screen)
    return "no fill, 1 px line and label in %s" % colour if colour else None


def cut_order(screen, part):
    """The texts of a dense part in the order they are taken out: the smallest first, then the palest (lowest contrast), then the lowest on the screen.
    Returns [] when no order exists (all of one size and one contrast)."""
    texts = [t for t in screen.texts() if t.id.startswith(part.id + ".")]
    keys = {(round(t.ink.size, 1), round(float(t.ink.contrast), 1)) for t in texts}
    if len(keys) < 2:
        return []
    return sorted(texts, key=lambda t: (t.ink.size, float(t.ink.contrast), -t.box[1], -t.box[0]))


def main_reason(screen, main_id, solid_ids):
    """Why one filled button is the main one, in the rule's own terms (engine/rules/actions.py main_button), or None when the pick is a tie or a fallback."""
    from collections import Counter
    solid = [screen.get(i) for i in dict.fromkeys(solid_ids) if screen.get(i) is not None]
    m = screen.get(main_id)
    if m is None or m not in solid:
        return None
    rows = [e for e in solid if e.kind == "button-primary" and screen.get(e.parent) is not None and screen.get(e.parent).kind == "button-row"]
    if rows:
        return "it is the main button of a row of actions" if rows == [m] else None
    words = Counter((e.text or "").strip().lower() for e in solid)
    free = [e for e in solid if words[(e.text or "").strip().lower()] < 3 and not any(w in e.id for w in ("pagination", "list-item", "table-", "tabs", "menu"))]
    if m not in free:
        return None
    strength = lambda e: -(sum(int(c[k:k + 2], 16) for k in (0, 2, 4)) / 3) if re.fullmatch(r"[0-9a-fA-F]{6}", (e.fill or "").lstrip("#")) and (c := e.fill.lstrip("#")) else 0
    best = max(strength(e) for e in free)
    return "it has the strongest fill of the buttons that are not repeated in a list or table" if [e for e in free if strength(e) == best] == [m] else None


def select_ids(screen, lead, fact, ids):
    """The parts that a change lists: a label that is a code stays out of the sentence-case change; the bold-and-colour change lists exactly the
    texts to set plain (the smallest first), as many as brings the share down to its limit."""
    rule, key = lead["rule"], lead["key"]
    if rule not in FRAME_RULES:                       # a row is an element, never a holder of other things
        ids = [i for i in ids if screen.get(i) is not None and screen.get(i).level not in HOLDER_LEVELS]
    if rule == "COPY-4" and key == "case":
        return [i for i in ids if screen.get(i) is not None and not is_code(screen, screen.get(i)) and is_words(screen.get(i).text)
                and sentence_case(screen.get(i).text) != core_words(screen.get(i).text)]
    if rule == "HIER-8" and key == "budget" and fact is not None and ids:
        found = re.search(r"emphasis: (\d+) of (\d+)", fact.says or "")
        limit = fact.want[1] if fact.want and len(fact.want) == 2 else None
        if found and limit is not None:
            amount = min(len(ids), int(found.group(1)) - int(int(found.group(2)) * limit / 100))
            grey = neutral_grey(screen)
            ids = [i for i in ids if screen.get(i) is not None and screen.get(i).ink and style_change(screen.get(i), grey)]
            small = sorted((i for i in ids), key=lambda i: (screen.get(i).ink.size if screen.get(i).ink else 0, screen.get(i).box[1]))
            return small[:amount] if amount >= 1 else []
    return ids


TARGET_NOUN = {"colour": "colour", "value": "value", "word": "words", "style": "style", "outline": "outline", "count": "count"}


def target_of(screen, lead, e, row, grey, goal):
    """What the part must become, by script: {"kind", "value"} or None when the engine cannot compute it (the change is then possible)."""
    rule, key = lead["rule"], lead["key"]
    if row["measure"] == "contrast" and e.ink and e.ink.colour and e.ink.ground and isinstance(goal, (tuple, list)) and goal and goal[0] is not None:
        hexcode = reach_contrast(e.ink.colour, e.ink.ground, goal[0])
        return {"kind": "colour", "value": hexcode, "reaches": round(contrast_of(_rgb(hexcode), _rgb(e.ink.ground)), 2)} if hexcode else None
    if (rule, key) in (("COLOR-3", "few"), ("COLOR-8", "role"), ("HIER-11", "order")):
        return {"kind": "colour", "value": grey} if grey else None
    if (rule, key) == ("HIER-8", "budget"):
        change = style_change(e, grey) if e.ink else None
        if not change:
            return None
        return {"kind": "style", "value": " and ".join(x for x in ("weight %d" % change[0] if change[0] else "", "colour %s" % change[1] if change[1] else "") if x)}
    if (rule, key) == ("COPY-4", "case"):
        return {"kind": "word", "value": sentence_case(e.text)} if e.text and is_words(e.text) else None
    if (rule, key) == ("TYPE-4", "measure") and isinstance(row.get("value"), (int, float)) and isinstance(goal, (tuple, list)) and len(goal) == 2:
        lo, hi = goal
        return {"kind": "value", "value": "%s characters a line" % number(hi if hi is not None and row["value"] > hi else lo)}
    if (rule, key) == ("LAY-5", "floats"):
        return {"kind": "value", "value": "on an edge of the part near it"}
    if rule == "NAV-3":
        return {"kind": "word", "value": "its name beside it"}
    if (rule, key) == ("AFFORD-10", "one"):
        value = outline_of(screen, e)
        return {"kind": "outline", "value": value} if value else None
    if isinstance(row.get("value"), (int, float)) and row.get("want") is not None and row.get("sign") in ("\u2265", "\u2264", "="):
        return {"kind": "value", "value": "%s%s" % (number(row["want"]), ("" if row["unit"].startswith(":") else " ") + row["unit"] if row.get("unit") else "")}
    return None


# ---------------------------------------------------------------- the build
def shared_part(q, screen):
    return {"id": q["id"], "ids": q["ids"], "name": q["name"], "kind": q["kind"], "count": q["count"],
            "box": to_share(q["box"], screen.width, screen.height), "boxes": [to_share(b, screen.width, screen.height) for b in q["boxes"]]}


MARK_OF = {"DENS": "calm", "SPACE": "calm", "HIER": "order", "COPY": "clear", "NAV": "clear"}     # the whole-page mark of a rule's family
STANDS_OUT_P = 0.90          # a strength that stands out needs this p
STANDS_OUT_MARK = 1.5        # and no whole-page mark of its family under this (of 3)
CROWDED_MARK = 1.0           # a calm mark under this with no density or space rule broken gives a change of its own
CROWDED_RULE = "DENS-3"
LITTLE_RULE = "CRAFT-7"
MIN_CROWD_LOSS = 0.5         # a crowding loss or a floor under this is too small to be a change of its own


def stands_out(rule_id, p, marks):
    mark = ((marks or {}).get(MARK_OF.get(rule_id.split("-")[0], ""), {}) or {}).get("v")
    return p >= STANDS_OUT_P and (mark is None or mark >= STANDS_OUT_MARK)


def measured_losses():
    """calibration.json `measured_losses`: the constants of the crowding loss and of the floor for a layer that holds little."""
    import json
    from .paths import ENGINE_DATA
    with open(ENGINE_DATA.parent / "calibration.json", encoding="utf-8") as handle:
        return json.load(handle)["measured_losses"]


def crowding_loss(n_texts, cfg=None):
    """The loss of crowding: 0 up to `texts_calm` texts, then a straight line to `max_loss` at `texts_full` texts, flat after. No jump anywhere."""
    cfg = cfg or measured_losses()["crowding"]
    share = (n_texts - cfg["texts_calm"]) / float(cfg["texts_full"] - cfg["texts_calm"])
    return cfg["max_loss"] * min(1.0, max(0.0, share))


def working_layer(screen, cfg=None):
    """The open layer (dialog, popover, drawer) that covers `layer_share` of the window, else None: it is the part that is judged."""
    cfg = cfg or measured_losses()["little"]
    area = float(screen.width * screen.height) or 1.0
    layers = [e for e in screen.elements if e.kind in ("dialog", "popover", "modal", "drawer", "sheet") and e.level != "atom" and e.w * e.h >= cfg["layer_share"] * area]
    return max(layers, key=lambda e: e.w * e.h, default=None)


def little_floor(screen, cfg=None):
    """(floor loss, the layer, its texts): a layer that holds fewer than `texts_full` texts has a loss of at least `floor_loss` falling in a line to 0 at that count."""
    cfg = cfg or measured_losses()["little"]
    layer = working_layer(screen, cfg)
    if layer is None:
        return 0.0, None, 0
    n = sum(1 for t in screen.texts() if t.id.startswith(layer.id + "."))
    return cfg["floor_loss"] * max(0.0, 1.0 - n / float(cfg["texts_full"])), layer, n


def crowded_change(screen, decision, entries, marks):
    """(group, words) of the change 'The screen is crowded', or None. The measure is the number of texts the screen holds (the reading, lines of a
    paragraph one text, a text under another none); its loss is `crowding_loss`; the densest parts by texts for each part of the screen's area are named."""
    rule = decision.verdicts.get(CROWDED_RULE)
    cfg = measured_losses()["crowding"]
    texts = screen.texts()
    loss = crowding_loss(len(texts), cfg)
    if rule is None or rule["v"] in ("not_visible",) or loss < MIN_CROWD_LOSS:
        return None
    area = float(screen.width * screen.height) or 1.0
    frames = []
    for e in screen.elements:
        if e.level == "atom" or e.w * e.h > 0.6 * area:
            continue
        n = sum(1 for t in texts if t.id.startswith(e.id + "."))
        if n >= 6:
            frames.append((n / (e.w * e.h / area), n, e))
    chosen = []
    for _, n, e in sorted(frames, key=lambda f: -f[0]):
        if not any(e.id.startswith(c[1].id + ".") or c[1].id.startswith(e.id + ".") for c in chosen):
            chosen.append((n, e))
        if len(chosen) == 5:
            break
    if not chosen:
        return None
    calm = cfg["texts_calm"]
    held = sum(n for n, _ in chosen)
    cut = min(held, max(1, len(texts) - calm))                         # the texts to take out bring the screen to the calm count (or as far as its densest parts reach)
    ids = [e.id for _, e in chosen]
    counts = sorted(n for n, _ in chosen)
    texts_out = {"name": "The page is crowded", "now": "The page is crowded: it holds %d texts, and 95 in 100 reference pages hold %d or fewer. Its %d densest parts hold %s texts."
                 % (len(texts), calm, len(chosen), "%d" % counts[0] if counts[0] == counts[-1] else "%d to %d" % (counts[0], counts[-1])),
                 "do": "Cut the texts of %s to the count in %s, taking out the smallest texts first, then the palest." % ("this part" if len(chosen) == 1 else "these %d parts" % len(chosen), "its row" if len(chosen) == 1 else "their row"),
                 "done": "The page holds at most %d texts." % calm, "why": "Many things on one screen leave the eye no place to rest."}
    evidence = []
    for n, e in chosen:
        keep_n = max(0, n - round(cut * n / held))
        order = cut_order(screen, e)
        out_texts = order[:n - keep_n] if order else []
        shown = [{"name": own_words(screen, t) or part_label(t), "box": list(t.box)} for t in out_texts[:12]]
        evidence.append({"part": e.id, "name": own_words(screen, e), "kind": kind_word(e), "box": list(e.box), "measure": "texts", "value": n, "unit": "texts", "sign": "", "want": None,
                         "holder": True, "target": {"kind": "count", "value": "%d text%s" % (keep_n, "" if keep_n == 1 else "s")},
                         "cut": shown, "cut_rest": max(0, len(out_texts) - 12), "cut_rule": "the smallest texts first, then the palest"})
    unit = {"rule": CROWDED_RULE, "key": "crowd", "entry": entries.get(CROWDED_RULE) or {}, "qp": None, "sure": True, "facts": [], "lead": None, "at": ids,
            "prop": "", "dir": "", "ask": None}
    named_parts = parts_of(screen, ids)
    evidence = [dict(next(x for x in evidence if x["part"] == q["id"]), name=q["name"]) for q in named_parts]
    words = {"lead": unit, "elements": ids, "fact": None, "goal": (None, calm), "evidence": evidence, "parts_named": named_parts, "keep": [],
             "figure": {"now": len(texts), "want": (None, calm), "unit": "texts"}, "sure_text": True, "loss": loss, **texts_out}
    return [unit], words


def little_change(screen, decision, entries, base_loss):
    """(group, words, loss) of the possible change 'The screen shows little to judge', or None: an open layer that holds under `texts_full` texts has a loss floor."""
    floor, layer, n = little_floor(screen)
    rule = decision.verdicts.get(LITTLE_RULE)
    extra = floor - base_loss
    if layer is None or rule is None or extra < MIN_CROWD_LOSS:
        return None
    cfg = measured_losses()["little"]
    unit = {"rule": LITTLE_RULE, "key": "little", "entry": entries.get(LITTLE_RULE) or {}, "qp": None, "sure": False, "facts": [], "lead": None, "at": [layer.id],
            "prop": "", "dir": "", "ask": None}
    named = parts_of(screen, [layer.id])
    evidence = [{"part": layer.id, "name": (named[0]["name"] if named else own_words(screen, layer)), "kind": kind_word(layer), "box": list(layer.box), "measure": "texts", "value": n,
                 "unit": "texts", "sign": "", "want": None, "holder": True, "target": {"kind": "count", "value": "%d texts" % cfg["texts_full"]}}]
    texts_out = {"name": "The page shows little to judge",
                 "now": "The open %s holds %d text%s, so most rules cannot be judged on it; a page that shows so little is scored no higher than a loss of %d allows."
                 % (kind_word(layer), n, "" if n == 1 else "s", round(floor)),
                 "do": "Read this page again in a state that shows its content: the %s needs at least %d texts to be judged." % (kind_word(layer), cfg["texts_full"]),
                 "done": "The page shows enough to be judged.", "why": "A window with almost nothing in it cannot show most faults, so it cannot score as a full, well made screen does."}
    words = {"lead": unit, "elements": [layer.id], "fact": None, "goal": (cfg["texts_full"], None), "evidence": evidence, "parts_named": named, "keep": [],
             "figure": {"now": n, "want": (cfg["texts_full"], None), "unit": "texts"}, "sure_text": False, **texts_out}
    return [unit], words, extra


HEX = re.compile(r"#[0-9a-fA-F]{6}")


def number(x):
    return ("%.1f" % x).rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


def ceiling_changes(screen, decision, entries, weights):
    """The change that names a disqualifying fault (a verdict with `disqualifying`, a measured `figure` and its `limit`: score.ceiling_of), one for each such verdict, the
    lowest ceiling first. It is a sure change: a figure with its limit, the parts named in the verdict's `at`, a plain sentence. Its points are the rise of the score when the fault is fixed."""
    out = []
    for rule_id, v in sorted(decision.verdicts.items()):
        cap = scoring.ceiling_of(v)
        if cap is None:
            continue
        figure, limit, unit = v["figure"], v["limit"], (v.get("unit") or "").strip()
        tail = (" " + unit) if unit else ""
        measure = (v.get("measure") or "The measured fault").strip().rstrip(".")
        whole = float(figure).is_integer() and float(limit).is_integer()
        want = (limit - 1) if whole else limit              # the figure that lifts the ceiling stands UNDER the limit (score.ceiling_of caps from the limit up): one target, said the same way everywhere
        want_text = ("%s%s or fewer" % (number(want), tail)) if whole else ("under %s%s" % (number(limit), tail))
        goal = ("%s%s" % (number(want), tail)) if whole else want_text
        found = [screen.get(i) for i in v.get("at") or [] if screen.get(i)]
        parts = [shared_part({"id": e.id, "ids": [e.id], "name": e.name, "kind": e.kind, "count": 1, "box": e.box, "boxes": [e.box]}, screen) for e in found]
        evidence = [{"part": e.id, "name": e.name, "kind": e.kind, "box": [round(x, 1) for x in e.box], "measure": measure, "value": figure, "unit": unit, "sign": "=", "want": want,
                     "holder": False, "target": {"kind": "value", "value": goal}} for e in found]
        rise = scoring.exact(scoring.after_fixing(decision.verdicts, [rule_id]), weights) - scoring.exact(decision.verdicts, weights)
        cap_text = int(cap)
        now = "%s is %s%s. While this stands, the score cannot pass %d." % (measure, number(figure), tail, cap_text)
        if v.get("say"):                                    # a detector that writes its own plain sentence (zones.py)
            now = "%s While this stands, the score cannot pass %d." % (v["say"].rstrip(), cap_text)
        do = v.get("do") or "Bring it down to %s." % want_text
        name = (v.get("title") or "%s: %s%s" % (measure, number(figure), tail)).strip()   # the title names the fault, never its consequence
        why = "From %s%s the score cannot pass %d. Each step above that lowers the limit, down to %d at %s%s." % (
            number(limit), tail, int(scoring.CEILING["at_limit"]), int(scoring.CEILING["at_double"]), number(2 * limit), tail)
        box = v.get("box")
        if box and not parts:                               # a zone of the picture, not parts of the tree: one part that is the zone itself (shares of the picture)
            parts = [{"id": "zone-%s" % rule_id, "ids": [], "name": "Band of controls", "kind": "zone", "count": 1, "box": box, "boxes": [box]}]
            evidence = [{"part": parts[0]["id"], "name": "Band of controls", "kind": "zone", "box": [round(box[0] * screen.width, 1), round(box[1] * screen.height, 1), round(box[2] * screen.width, 1), round(box[3] * screen.height, 1)],
                         "measure": measure, "value": figure, "unit": unit, "sign": "=", "want": want, "holder": False, "target": {"kind": "value", "value": goal}}]
        done = (v.get("done") or "%s: %s." % (measure, want_text)).strip()
        out.append({
            "cap": cap, "id": 0, "rank": 0, "level": "first", "title": name, "seen": now, "change": "%s %s" % (do, done),
            "gain": "%s The score rises by %.1f points." % (done, rise), "points": round(rise, 1), "rules": [rule_id], "where": [p["box"] for p in parts] or [[0, 0, 1, 1]],
            "frames": [], "from": "measured", "p": v["p"], "name": name, "now": now, "do": do, "done": done,
            "why": why,
            "rule": {"id": rule_id, "say": (entries.get(rule_id) or {}).get("say") or data.rules()[rule_id]["title"].rstrip(".")}, "also": [],
            "ask": "%s.ceiling" % rule_id, "figure": {"now": figure, "want": want, "unit": unit}, "at": [e.id for e in found], "evidence": evidence,
            "parts": parts, "keep": [], "group": None, "kind": None, "count": 0})
    out.sort(key=lambda c: c["cap"])
    for c in out:
        del c["cap"]
    return out


def zone_measured(v):
    """A verdict that stands on a measured zone of the picture (zones.py): a disqualifying fault with a ceiling, or a mass of text found by both answers."""
    return scoring.ceiling_of(v) is not None or v.get("zone") == "both"


def zone_text_changes(screen, decision, entries, weights):
    """(sure, possible): the change for a mass of text with no structure (a verdict with `zone`). "both": a sure change worth the rule's loss; "one": the same change to check, no points."""
    sure, check = [], []
    for rule_id, v in sorted(decision.verdicts.items()):
        if v.get("zone") not in ("both", "one") or not v.get("box"):
            continue
        both = v["zone"] == "both"
        box, figure, limit, unit = v["box"], v["figure"], v["limit"], v["unit"]
        part = {"id": "zone-%s" % rule_id, "ids": [], "name": "Mass of text", "kind": "zone", "count": 1, "box": box, "boxes": [box]}
        evidence = [{"part": part["id"], "name": "Mass of text", "kind": "zone", "box": [round(box[0] * screen.width, 1), round(box[1] * screen.height, 1), round(box[2] * screen.width, 1), round(box[3] * screen.height, 1)],
                     "measure": v["measure"], "value": figure, "unit": unit, "sign": "=", "want": limit, "holder": False, "target": {"kind": "value", "value": "%s %s" % (number(limit), unit)}}]
        rise = (scoring.exact(scoring.after_fixing(decision.verdicts, [rule_id]), weights) - scoring.exact(decision.verdicts, weights)) if both else 0.0
        done = "The text stands in groups, each with a heading."
        item = {"id": 0, "rank": 0, "level": "first" if both else "possible", "title": "Break the mass of text into groups", "seen": v["say"], "change": "%s %s" % (v["do"], done),
                "gain": ("%s The score rises by %.1f points." % (done, rise)) if both else "", "points": round(rise, 1), "rules": [rule_id], "where": [box], "frames": [],
                "from": "measured" if both else "judged", "p": v["p"] if both else 0.5, "name": "Break the mass of text into groups", "now": v["say"], "do": v["do"], "done": done,
                "why": "A wall of text with no heading or group is hard to read.", "rule": {"id": rule_id, "say": (entries.get(rule_id) or {}).get("say") or data.rules()[rule_id]["title"].rstrip(".")},
                "also": [], "ask": "%s.mass" % rule_id, "figure": {"now": figure, "want": limit, "unit": unit}, "at": [], "evidence": evidence, "parts": [part], "keep": [], "group": None, "kind": None, "count": 0}
        (sure if both else check).append(item)
    return sure, check


def one_colour_per_part(screen, improvements):
    """Across the sure changes of one reading a part has one colour target. The change shown first sets it; a later change that sets the colour of the same
    part takes that colour when it already meets the later rule, else the nearest colour of the same hue that meets every rule that touches the part (a filled
    button that becomes an outline has the ground of its holder behind its label, not its fill). All the rows of the part then carry that one colour. The row
    is kept (not dropped) so that the counts in the sentences stay true."""
    touched = defaultdict(list)
    for imp in improvements:
        for row in imp.get("evidence", []):
            target = row.get("target") or {}
            found = HEX.search(str(target.get("value", ""))) if target.get("kind") in ("colour", "outline", "style") else None
            if found:
                touched[row["part"]].append((imp, row, found.group(0).lower()))
    for part, rows in touched.items():
        if len(rows) < 2 or len({c for _, _, c in rows}) < 2:
            continue
        e = screen.get(part)
        outlined = any(r["target"]["kind"] == "outline" for _, r, _ in rows)
        behind = ground_behind(screen, e) if e is not None else None
        colour = rows[0][2]
        for imp, row, _ in rows:
            kind, ground, limit = row["target"]["kind"], None, None
            if kind == "outline":
                ground, limit = behind, 3.0
            elif row.get("measure") == "contrast":
                want = (imp.get("figure") or {}).get("want") or (None,)
                limit = want[0] if want and isinstance(want[0], (int, float)) else None
                ground = behind if outlined else (e.ink.ground if e is not None and e.ink else None)
            if limit and ground and _rgb(colour) and _rgb(ground) and contrast_of(_rgb(colour), _rgb(ground)) < limit:
                colour = reach_contrast(colour, ground, limit) or colour
        for imp, row, old in rows:
            target = row["target"]
            target["value"] = HEX.sub(colour, str(target["value"]), count=1)
            if row.get("measure") == "contrast" and e is not None and e.ink and e.ink.ground:
                ground = behind if outlined else e.ink.ground
                if _rgb(colour) and _rgb(ground):
                    target["reaches"] = round(contrast_of(_rgb(colour), _rgb(ground)), 2)


TWINS = (("SPACE-6.size", "AFFORD-6.size"),            # a control smaller than a finger, said by two rules
         ("DEPTH-4.classes", "AFFORD-3.distinct"),     # one kind of control that looks like another kind
         ("GEST-5.cards", "DENS-3.ink"),               # a card inside a card
         ("CRAFT-11.read", "COLOR-6.floor"),           # pale text
         ("COLOR-6.floor", "TYPE-5.contrast"),            # the lowest contrast of text, measured by two rules
         ("A11Y-1.icon", "AFFORD-9.icons"),            # an icon button with no word
         ("TYPE-1.twins", "XCON-3.scale"),             # two text sizes that are almost one
         ("TYPE-5.size", "TYPE-1.twins"))              # the same small texts, said as too small and as sizes that look alike

FIRST_STAYS = (("TYPE-5.size", "TYPE-1.twins"),)    # of these pairs the first change stays, whatever the model said: the second is the same texts told as a style fault


def related(a, b):
    """Two element ids that name the same part or a part and what it holds."""
    return a == b or a.startswith(b + ".") or b.startswith(a + ".")


def merge_twins(all_units, decision, weights):
    """One fact is charged once: when two rules of a TWINS pair both fail on the same parts, the surer change stays (a sure one, else the higher question
    probability, else the heavier rule) and the other is dropped; a rule left with no change counts nothing. Returns the units that stay."""
    gone = set()
    same_advice = [(a, b) for i, a in enumerate(all_units) for b in all_units[i + 1:] if a["rule"] != b["rule"] and a.get("ask") and b.get("ask") and a["ask"]["name"] == b["ask"]["name"] and not same_act(a, b)]       # joined units are one change already
    for first, second in list(TWINS) + [(None, None)]:                   # the listed pairs, then any two rules that give the same advice (the same title) on the same parts
        pairs = same_advice if first is None else \
            [(a, b) for a in all_units for b in all_units if "%s.%s" % (a["rule"], a["key"]) == first and "%s.%s" % (b["rule"], b["key"]) == second]
        for a, b in pairs:
            if id(a) in gone or id(b) in gone or not any(related(x, y) for x in a["at"] for y in b["at"]):
                continue
            if (first, second) in FIRST_STAYS:                  # the measured, plain advice stays whoever judged it (TYPE-5.size over TYPE-1.twins)
                gone.add(id(b))
                continue
            judged = lambda u: u["key"] not in decision.verdicts[u["rule"]].get("by_measure", ())          # the model said it: a question that only the measure made fail never outranks it
            rank = lambda u: (judged(u), u["lead"] is not None, u["sure"], decision.verdicts[u["rule"]].get("judged_p", {}).get(u["key"], u["qp"] or 0), weights.get(u["rule"], 2))          # a change with a measure beats one without
            gone.add(id(b) if rank(a) >= rank(b) else id(a))
    left = [u for u in all_units if id(u) not in gone]
    for u in all_units:
        if id(u) in gone and not any(w["rule"] == u["rule"] for w in left):
            v = decision.verdicts[u["rule"]]
            if v["v"] in ("broken", "partly", "unsure"):
                v.update(v="not_visible", p=1.0, real={}, why="the same fact is charged under another rule")
    return left


EMPTY_SLOT = re.compile(r"(?:^|\s)[,.:;](?:\s|$)")           # 'On : write', 'reaches .', 'beside each of .', 'Change this part to ,'
DOUBLED = re.compile(r"\b(\w+)\s+\1\b", re.I)                    # 'the the', '1 1 part'
DOUBLED_UNIT = re.compile(r"\b\d+(?:\.\d+)? (\w+) (?:[\w-]+ ){0,2}?\1\b", re.I)      # '5 items top-level items'
EMPTY_FIGURE = re.compile(r"(?:^|\s):1\b|\b(?:holds?|has|have|keeps?|than|most|least) (?:items|texts|parts|buttons|places|nodes|links|px|pixels) or (?:fewer|more|less)\b|\b(?:at least|at most|only|reaches|than) (?:px|pixels|percent)\b", re.I)      # a figure slot left empty: 'reaches :1', 'holds items or fewer'
ONLY_NEEDS = re.compile(r"only (\d+(?:\.\d+)?)\D.{0,80}?needs? (\d+(?:\.\d+)?)")


def broken_text(*texts):
    """A sentence that is never shown: an empty slot, a doubled word, or figures that contradict each other ('only 21.9 ... needs 9')."""
    if len(texts) == 4 and not (texts[2] or "").strip():           # a change with nothing to do is no change
        return True
    for text in texts:                                  # each field alone: the end of one and the start of the next are no doubled word
        if text and (EMPTY_SLOT.search(text) or DOUBLED.search(text) or DOUBLED_UNIT.search(text) or EMPTY_FIGURE.search(text) or any(float(a) >= float(b) for a, b in ONLY_NEEDS.findall(text))):
            return True
    return False


GENERIC_HOLDERS = ("section", "list", "toolbar", "card", "card-grid", "accordion", "stat-row", "button-row")      # holders that a screen has in many places, whatever the tagging found


def findable(screen, q):
    """A part a person can find: it has its own words, or a place or a number in its name ('Title, row 2 of the list', '2nd button'), or it is a text, or the one part of its kind on the screen (the top bar). A bare kind ('Section', 'List', 'Toolbar', 'Card') says nothing about which one."""
    if q.get("own") or "," in q["name"] or re.search(r"\(\d+ of \d+\)", q["name"]):
        return True
    e = screen.get(q["id"])
    if e is not None and e.level == "atom" and (e.text or "").strip():             # a text that is on the screen is found by reading (its words are too long to quote)
        return True
    if e is not None and e.kind in GENERIC_HOLDERS:                                      # a layout holder with no words: the picture shows several, the name tells none
        return False
    return e is not None and sum(1 for o in screen.elements if o.kind == e.kind) == 1                  # the one of its kind on the screen names itself


def build(picture_size, screen, decision, part_of, grouped=(), marks=None):
    """(improvements, strengths, good). Writes `improvement`, `seen` and `where` into decision.verdicts."""
    entries = all_rules()
    weights = {r: v["weight"] for r, v in data.rules().items()}
    
    def shares(ids):
        return [to_share(screen.get(i).box, screen.width, screen.height) for i in ids[:12] if screen.get(i)]

    for name, marked in decision.places.items():          # what the model marked, saved per question before any check drops a change (a dropped change is then a lookup)
        rule_id, _, key = name.partition(".")
        if rule_id in decision.verdicts:
            decision.verdicts[rule_id].setdefault("places", {})[key] = [i for i, _ in marked][:30]
    measured_decides(decision, entries, screen)
    all_units = merge_twins(units(decision, screen, entries), decision, weights)
    sure_groups, maybe, dropped = [], [u for u in all_units if not u["sure"]], []
    for group in joined([u for u in all_units if u["sure"]]):
        w = words_of(screen, group, decision, weights)
        if w["broken"]:                                # a sentence with an empty slot, a doubled word or figures that contradict: never shown, costs nothing
            dropped.append(group)
        elif w["sure_text"] and complete(w):
            sure_groups.append((group, w))
        else:                                          # no part, no figure or a stock sentence: a doubtful remark, no points
            maybe += group
    maybe_groups = []
    for group in joined(maybe):
        w = words_of(screen, group, decision, weights)
        (dropped if w["broken"] else maybe_groups).append(group if w["broken"] else (group, w))
    hidden = [x for x in maybe_groups if x[1]["parts_named"] and not any(findable(screen, q) for q in x[1]["parts_named"])]
    maybe_groups = [x for x in maybe_groups if not any(x is h for h in hidden)]          # a doubtful change whose parts nobody can find ("Section", "List", "Toolbar") is not shown
    named = {u["rule"] for g, w in sure_groups + maybe_groups if w["elements"] for u in g}
    for g, w in hidden:                                         # and it costs nothing, unless another change of the rule names a part: the rule is not visible (as a rule whose sentence could not be written)
        for u in g:
            v = decision.verdicts[u["rule"]]
            if u["rule"] not in named and u["rule"] not in (CROWDED_RULE, LITTLE_RULE) and v["v"] in ("broken", "partly", "unsure") and not zone_measured(v):
                v.update(v="not_visible", p=1.0, real={}, why="no part of it can be found on the screen")
    for v in decision.verdicts.values():
        v.pop("loss", None)
    for g, w in maybe_groups:                                 # a doubtful remark that names no part of this screen can be neither seen nor done: it stays a question and costs nothing
        for u in g:
            if not w["elements"] and u["rule"] not in named and u["rule"] not in (CROWDED_RULE, LITTLE_RULE):
                decision.verdicts[u["rule"]]["loss"] = 0.0
    crowd = crowded_change(screen, decision, entries, marks)
    if crowd:                                                        # the loss of crowding replaces what the rule cost before (calibration.json measured_losses)
        decision.verdicts[CROWDED_RULE].update(v="broken", p=max(decision.verdicts[CROWDED_RULE]["p"], 0.7), loss=crowd[1]["loss"])
        sure_groups.append(crowd)
    shown = {u["rule"] for g, _ in sure_groups for u in g} | {u["rule"] for g, _ in maybe_groups for u in g}
    for rule_id in {u["rule"] for g in dropped for u in g} - shown:
        if decision.verdicts[rule_id]["v"] in ("broken", "partly", "unsure") and not zone_measured(decision.verdicts[rule_id]):          # its only changes could not be written: the rule counts nothing
            decision.verdicts[rule_id].update(v="not_visible", p=1.0, real={}, why="its sentence could not be written")
    kept_rules = {u["rule"] for g, _ in sure_groups for u in g} | {r for r, v in decision.verdicts.items() if zone_measured(v)}          # a disqualifying fault carries its own measured figure and limit
    for rule_id in set(decision.verdicts) - kept_rules:
        if decision.verdicts[rule_id]["v"] in ("broken", "partly"):
            decision.verdicts[rule_id]["v"] = "unsure"            # the score never moves by a remark that no figure supports
    others = {r: {"v": v["v"], "p": v["p"], **({"loss": v["loss"]} if "loss" in v else {})} for r, v in decision.verdicts.items() if r != LITTLE_RULE}
    little = little_change(screen, decision, entries, scoring.totals(others, weights)[0])
    if little:                                                       # a layer that holds little: a floor under the loss, as a doubtful change of its own
        decision.verdicts[LITTLE_RULE].update(v="broken", p=1.0, loss=little[2])
        maybe_groups.append(little[:2])
    view = {r: {"v": v["v"], "p": v["p"], **({"loss": v["loss"]} if "loss" in v else {})} for r, v in decision.verdicts.items()}
    count = defaultdict(int)                            # failed questions of each rule: its points are shared between them
    def carried(u):
        """A rule whose cost is a measured loss (crowding, a layer that holds little) charges that loss to its own change only."""
        return "loss" in decision.verdicts[u["rule"]] and u["key"] not in ("crowd", "little")

    for g in [g for g, _ in sure_groups] + [g for g, _ in maybe_groups]:
        for u in g:
            if not carried(u):
                count[u["rule"]] += 1
    rule_points = {r: scoring.points(view, weights, [r]) for r in count}     # a rule that costs nothing in the score (kept, not visible) gives 0
    items = []
    for group, w in sure_groups:
        rule = w["lead"]["rule"]
        items.append({**w, "rule": rule, "also": sorted({u["rule"] for u in group} - {rule}), "units": group,
                      "raw": sum(rule_points[u["rule"]] / count[u["rule"]] for u in group if not carried(u)),
                      "p": round(max(decision.verdicts[u["rule"]]["p"] for u in group), 3), "boxes": shares(w["elements"])})
    possible_items = []
    for group, w in maybe_groups:                        # doubtful remarks: they carry the points of the rules they speak of (score + all points = 100)
        rule = w["lead"]["rule"]
        possible_items.append({**w, "rule": rule, "also": sorted({u["rule"] for u in group} - {rule}), "units": group,
                               "raw": sum(rule_points[u["rule"]] / count[u["rule"]] for u in group if not carried(u)),
                               "p": round(max(u["qp"] or 0 for u in group), 3), "boxes": shares(w["elements"])})
    for item, value in zip(items + possible_items, scoring.round_points([i["raw"] for i in items + possible_items])):
        item["points"] = value
    items.sort(key=lambda item: -item["points"])
    possible_items.sort(key=lambda i: -i["p"])
    improvements, possible = [], []
    for rank, item in enumerate(items + possible_items, 1):
        is_possible = item in possible_items
        fact = item["fact"]
        gain = "%s%s." % (item["done"].rstrip(".") + ". " if item["done"] else "", "The score rises by %.1f points" % item["points"])
        figure = item["figure"]
        frames = list(dict.fromkeys(part_of[i] for i in item["elements"] if i in part_of))[:6]
        whole = item["units"][0]["key"] == "crowd"            # a change of the whole screen has no group and no kind
        group, kind, count = groups_module.locate(grouped, item["elements"]) if grouped and item["elements"] and not whole else (None, None, 0)
        now = item["now"]
        rules = [item["rule"]] + item["also"]
        improvements.append({
            "id": rank, "rank": rank, "level": "first" if rank <= FIRST else "then" if rank <= THEN else "detail",
            "title": item["name"], "seen": now, "change": " ".join(x for x in (item["do"], item["done"]) if x), "gain": gain,
            "points": item["points"], "rules": rules, "where": item["boxes"] or [[0, 0, 1, 1]], "frames": frames,
            "from": "measured" if fact is not None else "judged", "p": item["p"],
            "name": item["name"], "now": now, "do": item["do"], "done": item["done"], "why": item["why"],
            "rule": {"id": item["rule"], "say": (entries.get(item["rule"]) or {}).get("say") or data.rules()[item["rule"]]["title"].rstrip(".")},
            "also": item["also"], "ask": "%s.%s" % (item["rule"], item["units"][0]["key"]) if item["units"][0]["key"] else item["rule"],
            "figure": figure, "at": item["elements"], "evidence": item["evidence"],
            "parts": [shared_part(q, screen) for q in item["parts_named"]], "keep": [shared_part(q, screen) for q in item["keep"]],
            "group": group["id"] if group else None, "kind": kind["id"] if kind else None, "count": count})
        if is_possible:
            improvements[-1].update(rank=len(possible) + 1, id="p%d" % (len(possible) + 1), level="possible", gain="")
            possible.append(improvements.pop())
            continue
        for r in rules:
            v = decision.verdicts[r]
            if "improvement" not in v:
                v["improvement"], v["where"], v["seen"] = rank, item["boxes"] or [[0, 0, 1, 1]], item["now"]
    strengths = []
    crowd = [screen.get(i) for imp in improvements if imp["ask"] == CROWDED_RULE + ".crowd" for i in imp["at"] if screen.get(i)]
    in_crowd = lambda e: any(c.box[0] - 1 <= e.box[0] and c.box[1] - 1 <= e.box[1] and e.box[2] <= c.box[2] + 1 and e.box[3] <= c.box[3] + 1 for c in crowd)
    for rule_id, v in decision.verdicts.items():
        if v["v"] != "kept":
            continue
        entry = entries.get(rule_id) or {}
        at_all = [i for f in v["facts"] if not decide.failed(f) for i in f.at if screen.get(i)]
        at = [i for i in at_all if not on_media(screen, screen.get(i)) and not in_crowd(screen.get(i))][:3]
        if at_all and crowd and not at and all(in_crowd(screen.get(i)) for i in at_all):      # every place lies in a part that the crowded change names
            v["where"], v["seen"] = [], sentence(clip((entry.get("kept") or data.rules()[rule_id]["title"]).rstrip("."), 200))
            continue
        if marks is not None and not stands_out(rule_id, v["p"], marks):          # kept, but not enough to stand out: no strength is shown for it
            v["seen"], v["where"] = sentence(clip((entry.get("kept") or data.rules()[rule_id]["title"]).rstrip("."), 200)), []
            continue
        if at_all and not at:                              # every place of the strength lies inside a film or photo, on no text and no button
            v["where"], v["seen"] = [], sentence(clip((entry.get("kept") or data.rules()[rule_id]["title"]).rstrip("."), 200))
            continue
        text = (entry.get("kept") or data.rules()[rule_id]["title"]).rstrip(".")
        strengths.append({"rule": rule_id, "title": clip(text, 60), "seen": sentence(clip(text, 200)), "where": shares(at)})
        v["seen"], v["where"] = strengths[-1]["seen"], strengths[-1]["where"]
    ranked = sorted((s for s in strengths if s["where"]), key=lambda s: -weights[s["rule"]] * decision.verdicts[s["rule"]]["p"])
    good = [{"title": s["title"], "seen": s["seen"], "rules": [s["rule"]], "where": s["where"]} for s in ranked[:5]]
    decision.possible = possible
    one_colour_per_part(screen, improvements)
    capped = ceiling_changes(screen, decision, entries, weights)
    text_sure, text_check = zone_text_changes(screen, decision, entries, weights)
    front = capped + text_sure
    if front:                                           # a disqualifying fault, then a measured mass of text, are listed first, above the other sure changes; every rank and `improvement` marker moves down
        for v in decision.verdicts.values():
            if isinstance(v.get("improvement"), int):
                v["improvement"] += len(front)
        improvements[:0] = front
        for rank, imp in enumerate(improvements, 1):
            imp.update(rank=rank, id=rank, level="first" if rank <= FIRST else "then" if rank <= THEN else "detail")
        for imp in front:
            decision.verdicts[imp["rules"][0]]["improvement"] = imp["rank"]
    for item in text_check:                             # found by one answer only: a change to check, no cost
        item.update(rank=len(possible) + 1, id="p%d" % (len(possible) + 1), level="possible")
        possible.append(item)
    decision.possible = possible
    return improvements, strengths, good
