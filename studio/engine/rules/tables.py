"""Subject: tables-and-lists. Code counts rows, edges, precision and marks; the decision model judges the table."""
import re
from collections import Counter

from .spacing import overlap
from .typography import (A, TOL, at_least, at_most, cluster_by, column_groups, fact, fmt, is_number, limit, saturation, texts,
                         tone_eq, within, worst_first)

CHROME = ("title", "section-header", "filter-bar", "pagination", "tabs", "toolbar", "column-head", "search-field", "button-row")
MARKS = ("icon", "avatar", "image", "tag", "badge", "dot", "flag", "logo", "plot-spark", "checkbox")
BLOCKS = ("table", "list")


def rows_of(s, block):
    """The rows of a table or list: its children that are lines, not chrome."""
    kids = [e for e in s.children(block.id) if e.kind not in CHROME and e.w > 0 and (e.level == "molecule" or e.kind == "list-item")]
    return [e for e in kids if e.kind == "list-item"] or kids


def blocks(s):
    return [b for b in s.of(*BLOCKS)]


# ---------------------------------------------------------------- TABLE-1
def facts_table_1(s):
    out = []
    least_rows = limit("TABLE-1", "tableListDiffMinItems", 10, "lo")
    floor = limit("TABLE-1", "spaceTouchFloor" if s.device in ("phone", "tablet") else "spacePointerFloor",
                  44 if s.device in ("phone", "tablet") else 32, "lo")
    for b in blocks(s):
        R = rows_of(s, b)
        if len(R) >= least_rows:
            marked = [r for r in R if any(x.kind in MARKS for x in s.inside(r.id))]
            out.append(fact("List of %d rows: %d carry an icon, picture or chip" % (len(R), len(marked)), "every row carries one",
                            len(marked) == len(R), [r.id for r in R if r not in marked][:12] or [b.id], "icon", len(marked),
                            (len(R), None), "rows"))
        if R:
            h = sorted(r.h for r in R)
            low = h[0]
            out.append(fact("Row height: %s px at the smallest, %s px in the middle" % (fmt(low), fmt(h[len(h) // 2])),
                            at_least(floor, "px"), low >= floor - TOL, [r.id for r in sorted(R, key=lambda r: r.h) if r.h < floor - TOL], "height",
                            round(low, 1), (floor, None), "px"))
        people = [r for r in R if any(x.kind == "avatar" for x in s.inside(r.id))]
        if people:
            nameless = [r for r in people if not any(x.kind in ("name", "title", "label") and x.text for x in s.inside(r.id))]
            out.append(fact("Rows with a picture or initials and no name: %d of %d" % (len(nameless), len(people)), "none", not nameless,
                            [r.id for r in nameless], "add", len(nameless), (None, 0), "rows"))
        break
    cut = [e for e in texts(s, "value", "price", "count", "total", "time", "delta") if e.text.rstrip().endswith(("…", "..."))]
    allcut = [e for e in texts(s) if e.text.rstrip().endswith(("…", "..."))]
    if allcut:
        out.append(fact("Cut-off texts: %d, of which %d are figures or dates" % (len(allcut), len(cut)), "no figure or date cut off", not cut,
                        [e.id for e in cut] or [e.id for e in allcut], "width", len(cut), (None, 0), "texts"))
    return out


# ---------------------------------------------------------------- TABLE-2
def number_of(text):
    t = re.sub(r"[^\d.,\-−]", "", text or "").replace("−", "-")
    t = t.replace(",", "") if re.search(r"\d,\d{3}\b", t) else t.replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def facts_table_2(s):
    out = []
    rows_least = limit("TABLE-2", "tableSortMinRows", 10, "lo")
    for b in blocks(s):
        inside = [e for e in texts(s) if e.id.startswith(b.id + ".") and is_number(e.text)]
        cols = [c for c in column_groups(inside) if len(c) >= rows_least]
        if not cols:
            continue
        states = []
        for c in cols:
            v = [number_of(e.text) for e in sorted(c, key=lambda e: e.box[1])]
            if None in v:
                continue
            if all(x >= y for x, y in zip(v, v[1:])):
                states.append(("falls", c))
            elif all(x <= y for x, y in zip(v, v[1:])):
                states.append(("rises", c))
            else:
                states.append(("unsorted", c))
        if not states:
            continue
        ordered = [st for st in states if st[0] != "unsorted"]
        out.append(fact("Number columns in order: %d of %d (%s)" % (len(ordered), len(states), ", ".join(k for k, _ in states)),
                        "at least one number column in a set order", bool(ordered), [e.id for _, c in states for e in c][:12],
                        "order", len(ordered), (1, None), "columns"))
        heads = [e for e in s.inside(b.id) if e.kind == "column-head"]
        if heads:
            marked = [h for h in heads if any(x.kind in ("icon", "chevron", "grip") and x.parent == h.parent and x.box[0] >= h.box[2] - TOL
                                              and overlap(x.box[1], x.box[3], h.box[1], h.box[3]) > 0 for x in s.inside(b.id))]
            out.append(fact("Column heads with a sort mark: %d of %d" % (len(marked), len(heads)), "the main number column has one",
                            bool(marked), [h.id for h in heads], "add", len(marked), (1, None), "heads"))
        break
    return out


# ---------------------------------------------------------------- TABLE-3
def facts_table_3(s):
    least = limit("TABLE-3", "tablePositionMinItems", 7, "lo")
    out = []
    for m in s.of("menu", "list", "side-nav"):
        R = sorted(rows_of(s, m) or [e for e in s.children(m.id) if e.kind in ("list-item", "link", "tab")], key=lambda e: e.box[1])
        if len(R) < least:
            continue

        def look(r):
            i = r.ink or next((x.ink for x in s.inside(r.id) if x.ink and x.text), None)
            return (r.fill, (i.colour.lower() if i and i.colour else ""), (i.weight if i else 0))
        same = lambda a, b: tone_eq(a[0], b[0]) and tone_eq(a[1], b[1]) and a[2] == b[2]
        common = cluster_by([look(r) for r in R], same)[0][0]
        odd = [(k + 1, r) for k, r in enumerate(R) if not same(look(r), common)]
        out.append(fact("List of %d items: items set apart sit at place %s" % (len(R), ", ".join(str(k) for k, _ in odd) or "none"),
                        "", None, [r.id for _, r in odd] or [m.id], "place", odd[0][0] if odd else None, None, "place"))
        break
    return out


# ---------------------------------------------------------------- TABLE-4
def facts_table_4(s):
    out = []
    for b in s.of("table"):
        heads = [e for e in s.inside(b.id) if e.kind == "column-head"]
        if not heads:
            continue
        T = [e for e in texts(s) if e.id.startswith(b.id + ".") and e.kind != "column-head"]
        by = {}
        for e in T:
            by.setdefault(e.parent, []).append(e)
        stacked = [P for P, L in by.items() if len(L) == 2 and abs(L[0].box[0] - L[1].box[0]) <= 2 * TOL
                   and overlap(L[0].box[1], L[0].box[3], L[1].box[1], L[1].box[3]) <= 0 and s.get(P) and s.get(P).w < 0.5 * b.w]
        out.append(fact("Columns: %d; cells holding two stacked lines: %d" % (len(heads), len(stacked)), "", None,
                        [h.id for h in heads][:12], "count", len(heads), None, "columns"))
        break
    return out


# ---------------------------------------------------------------- TABLE-5
def decimals(text):
    m = re.search(r"[.,](\d{1,2})(?!\d)\D*$", text or "")
    return len(m.group(1)) if m and not re.search(r"\d[.,]\d{3}\D*$", text or "") else 0


def unit_of(text):
    return re.sub(r"[\d\s.,+\-−]", "", text or "")


def facts_table_5(s):
    N = [e for e in texts(s) if is_number(e.text) and e.ink.align != "centre"]
    cols = [c for c in column_groups(N) if len(c) >= 3]
    out = []
    if cols:
        spread = limit("TABLE-5", "edgeSpread", 1, "hi")
        rows = []
        for c in cols:
            r = max(e.box[2] for e in c) - min(e.box[2] for e in c)
            l = max(e.box[0] for e in c) - min(e.box[0] for e in c)
            rows.append((r, l, c))
        worst = max(rows, key=lambda x: x[0])
        out.append(fact("Number columns: right edges differ by up to %s px" % fmt(worst[0]), at_most(spread, "px"),
                        worst[0] <= spread, [e.id for r in sorted(rows, key=lambda x: -x[0]) if r[0] > spread for e in r[2]], "align",
                        "left" if worst[1] <= TOL and worst[0] > TOL else "ragged", ("right",), ""))
        mixed = [(len({decimals(e.text) for e in c}), c) for c in cols if len({decimals(e.text) for e in c}) > 1]
        out.append(fact("Columns that mix decimal places: %d of %d" % (len(mixed), len(cols)), "one precision per column", not mixed,
                        [e.id for _, c in mixed for e in c], "words", len(mixed), (None, 0), "columns"))
        units = [c for c in cols if len({unit_of(e.text) for e in c}) > 1]
        out.append(fact("Columns that mix unit notations: %d of %d" % (len(units), len(cols)), "one notation per column", not units,
                        [e.id for c in units for e in c], "words", len(units), (None, 0), "columns"))
    for b in s.of("table"):
        sat = limit("TABLE-5", "fillSaturation", 0.3, "lo")
        fills = [e for e in s.inside(b.id) if e.fill and saturation(e.fill) >= sat and e.level != "organism"]
        if fills:
            out.append(fact("Cells with a green, amber or red fill: %d" % len(fills), "none", False, [e.id for e in fills],
                            "fill", len(fills), (None, 0), "cells"))
        break
    return out


# ---------------------------------------------------------------- TABLE-6
def facts_table_6(s):
    out = []
    empty = [e for e in s.of("empty-state") if not within(s, e, "dialog", "popover")]
    for em in empty[:1]:
        chrome = [e for e in s.elements if e.kind in ("filter-bar", "tabs", "search-field", "search", "select", "toolbar")
                  and e.box[3] <= em.box[1] + TOL and not within(s, e, "top-bar", "side-nav", "dialog")
                  and overlap(e.box[0], e.box[2], em.box[0], em.box[2]) > 0 and em.box[1] - e.box[3] <= 400]
        out.append(fact("Controls standing over an empty list: %d" % len(chrome), "none", not chrome, [e.id for e in chrome] or [em.id],
                        "remove", len(chrome), (None, 0), "controls"))
    lone = [t for t in s.of("tabs") if len([x for x in s.inside(t.id) if x.kind in ("tab", "segment")]) == 1]
    allt = s.of("tabs")
    if allt:
        out.append(fact("Tab rows with one tab: %d of %d" % (len(lone), len(allt)), "none", not lone, [t.id for t in lone] or [t.id for t in allt],
                        "remove", len(lone), (None, 0), "rows"))
    return out


# ---------------------------------------------------------------- TABLE-7
def facts_table_7(s):
    least = limit("TABLE-7", "tableSelectedCuesMin", 2, "lo")
    out = []
    for a in [e for e in s.elements if e.state in ("active", "selected") and e.kind in ("list-item", "tab", "card", "segment") or
              (e.state in ("active", "selected") and e.level == "molecule")]:
        sibs = [e for e in s.elements if e is not a and e.parent == a.parent and e.kind == a.kind and e.state not in ("active", "selected")]
        if not sibs:
            continue
        ia = a.ink or next((x.ink for x in s.inside(a.id) if x.ink and x.text), None)
        ib = [x.ink for x in s.inside(sibs[0].id) if x.ink and x.text][:1] or ([sibs[0].ink] if sibs[0].ink else [])
        common = lambda f: Counter(f(e) for e in sibs).most_common(1)[0][0]
        cues = []
        if not tone_eq(a.fill, sibs[0].fill):
            cues.append("fill")
        if not tone_eq(a.border, sibs[0].border):
            cues.append("outline")
        if ia and ib and ia.weight != ib[0].weight:
            cues.append("weight")
        if len([x for x in s.inside(a.id) if x.kind in ("icon", "chevron")]) > len([x for x in s.inside(sibs[0].id) if x.kind in ("icon", "chevron")]):
            cues.append("icon")
        if abs(a.h - common(lambda e: round(e.h))) > 2 * TOL:
            cues.append("size")
        out.append(fact("Chosen item differs from its siblings in %d ways%s" % (len(cues), (": " + ", ".join(cues)) if cues else ""),
                        at_least(least, "ways"), len(cues) >= least, [a.id], "fill", len(cues), (least, None), "ways"))
        break
    return out


# ---------------------------------------------------------------- TABLE-8
def facts_table_8(s):
    least = limit("TABLE-8", "repeatLeast", 3, "lo")
    out = []
    for b in blocks(s):
        R = rows_of(s, b)
        if len(R) < least:
            continue
        acts = Counter()
        for r in R:
            for x in s.inside(r.id):
                if x.kind in ("button", "link", "button-primary") and x.text:
                    acts[x.text.strip()] += 1
        ticks = [r for r in R if any(x.kind == "checkbox" for x in s.inside(r.id))]
        if acts:
            top, n = acts.most_common(1)[0]
            if n >= least:
                out.append(fact("Same act on %d rows (\"%s\"); rows with a tick box: %d" % (n, top[:30], len(ticks)),
                                "a way to choose several rows", bool(ticks), [r.id for r in R][:12], "add", len(ticks), (1, None), "tick boxes"))
        break
    return out


# ---------------------------------------------------------------- TABLE-9
def facts_table_9(s):
    pairs, swapped = 0, []
    for lab in texts(s, "label"):
        vals = [v for v in texts(s, "value", "price", "count", "total", "time") if v.parent == lab.parent and v is not lab
                and overlap(lab.box[1], lab.box[3], v.box[1], v.box[3]) > 0.5 * min(lab.h, v.h)]
        if vals:
            pairs += 1
            if vals[0].box[0] < lab.box[0] - TOL:
                swapped.append(lab)
    if not pairs:
        return []
    return [fact("Fact lines: %d, with the value left of its label: %d" % (pairs, len(swapped)), "label left, value right", not swapped,
                 [e.id for e in swapped], "order", len(swapped), (None, 0), "lines")]


RULES = {
    "TABLE-1": {
        "seen": "still", "about": ("table", "list"), "say": "Rows of a long list differ, are tall enough to press, and show full figures.",
        "ask": [
            A("icons", "Does each row of a long text list carry an icon, a picture or a chip?", "Each row has a small visual to find it by.",
              "A long list is bare text, row after row.", "Add an icon to each row", "At {at}, the row carries no icon, picture or chip.",
              "A long list is bare text, row after row.", "Add a small icon or picture at the start of {at}.", "Each row has a small visual",
              "A long list of bare text is slow to scan.", ("List of",)),
            A("height", "Is every row tall enough to press?", "Rows are comfortably tall.", "Some rows are very thin.",
              "Make thin rows taller", "At {at}, the row is only {now} tall. Rows need {want}.", "Some rows are very thin.",
              "Set the row height of {at} to {want}.", "Every row is tall enough to press", "Thin rows are hard to hit with a finger or a pointer.",
              ("Row height",)),
            A("cut", "Is every figure and date shown in full?", "Amounts and dates are never cut.", "A figure or a date is cut off.",
              "Show figures and dates in full", "At {at}, the text is cut off.", "A figure or a date is cut off.",
              "Widen the column of {at} so it shows in full. Shorten names, never figures.", "Figures and dates show in full",
              "A cut-off amount can be misread.", ("Cut-off texts",)),
            A("names", "Does every person or company in a list appear by name?", "Each one is named in text.",
              "Only discs of initials stand for people.", "Show the name of each person",
              "At {at}, a picture or initials stand with no name.", "Only discs of initials stand for people.",
              "Add the name next to the picture in {at}.", "Each person has a name", "Initials alone do not tell who is who.", ("Rows with a picture",))],
        "facts": facts_table_1, "fix": "Add an icon to each row of {at}", "kept": "Rows are easy to tell apart"},
    "TABLE-2": {
        "seen": "still", "about": ("table", "list"), "say": "A table is in a meaningful order, and its main number column can be sorted.",
        "ask": [
            A("order", "Is the table in a meaningful order, with the largest, most urgent or latest first?", "The default order tells the story.",
              "The order looks arbitrary, so the key row is buried.", "Sort the table by its main number",
              "No number column is sorted from top to bottom.", "The order looks arbitrary, so the key row is buried.",
              "Sort the rows by the main number, largest first.", "The most important row comes first",
              "A key row buried in the middle gets missed.", ("Number columns in order",)),
            A("sort", "Can the main number column be sorted from its head?", "The head shows a sort mark.", "No column head offers a sort.",
              "Add a sort arrow to the main column", "No column head shows a sort mark.", "No column head offers a sort.",
              "Add a sort arrow to the head of the main number column.", "The main column can be sorted",
              "Without sorting, people scan every row to find the largest.", ("Column heads with a sort mark",))],
        "facts": facts_table_2, "fix": "Sort {at} by its main number", "kept": "The default order is meaningful"},
    "TABLE-3": {
        "seen": "still", "about": ("menu", "list", "side-nav"), "say": "In a long list, the most risky item stands first or last, or is set apart.",
        "ask": [A("ends", "In a list of seven or more, does the risky item stand first, last or apart?", "The risky item is at an end or in its own block.",
                  "It sits mid-list and looks like its neighbours.", "Move the risky item to an end", "A risky item sits in the middle of a long list.",
                  "It sits mid-list and looks like its neighbours.", "Move the risky item to the first or last place, or into its own block.",
                  "The risky item stands at an end", "A risky item lost in the middle gets pressed by mistake.")],
        "facts": facts_table_3, "fix": "Move the key item of {at} to an end", "kept": "Key items stand at the ends"},
    "TABLE-4": {
        "seen": "still", "about": ("table",), "say": "Fields that belong together share one cell, unless each needs its own sort.",
        "ask": [A("merge", "Are related fields that need no sort of their own merged into one two-line cell?", "Paired fields share a cell.",
                  "Every pair of fields has its own flat column.", "Merge paired fields into one cell",
                  "Related fields each have a column of their own.", "Every pair of fields has its own flat column.",
                  "Merge the paired columns, such as name and role, into one two-line cell.", "Paired fields share a cell",
                  "Too many columns make a table wide and hard to scan.")],
        "facts": facts_table_4, "fix": "Merge the paired columns of {at}", "kept": "Paired fields share a cell"},
    "TABLE-5": {
        "seen": "still", "about": ("table", "list"), "say": "Figures end on one right edge, with one number of decimals and one unit style.",
        "ask": [
            A("right", "Do the figures of each column end on the same right edge?", "Every amount, count or share ends on one right edge.",
              "Amounts start on the left or are centred, so digits do not line up.", "Align figures on the right",
              "At {at}, the figures do not end on one edge. They differ by {now}.", "The figures of a column do not end on one right edge.",
              "Align the figures of {at} to the right.", "Figures end on one right edge", "Digits that do not line up cannot be compared at a glance.",
              ("Number columns: right edges",)),
            A("decimals", "Does each column keep one number of decimals?", "Every figure of a column has the same decimals.",
              "A column mixes figures with and without decimals.", "Use one number of decimals per column",
              "At {at}, the column mixes numbers with different decimals.", "A column mixes figures with different decimals.",
              "Show every figure of {at} with the same number of decimals.", "One number of decimals per column",
              "Mixed decimals make big and small amounts look alike.", ("Columns that mix decimal",)),
            A("unit", "Does each column keep one unit style?", "Every figure of a column has the same unit style.",
              "A column mixes plain numbers with currency signs.", "Use one unit style per column",
              "At {at}, the column mixes unit styles.", "A column mixes unit styles.", "Write the unit of {at} the same way in every row.",
              "One unit style per column", "A sign on one row and none on the next looks unplanned.", ("Columns that mix unit",)),
            A("plain", "In a comparison table, are cells plain, with no green, amber or red fills?", "Cells have no fill.", "Cells are filled green, amber or red.",
              "Remove coloured cell fills", "At {at}, the cell is filled green, amber or red.", "Cells are filled green, amber or red.",
              "Remove the fill of {at}. Mark the best value of each row in bold.", "Cells have no colour fill",
              "Coloured cells make a table look like a traffic light and hide the figures.", ("Cells with a green",))],
        "facts": facts_table_5, "fix": "Line the figures of {at} up on the right", "kept": "Figures end on one right edge"},
    "TABLE-6": {
        "seen": "still", "about": (), "say": "Filters, sorting and tabs appear only when there is something to act on.",
        "ask": [
            A("chrome", "Over an empty list, is the screen free of filters, sorting, tabs and search?",
              "An empty list shows only its headline and its main action.", "Controls stand over a list with nothing in it.",
              "Hide controls over an empty list", "At {at}, controls stand over a list with nothing in it.", "Controls stand over a list with nothing in it.",
              "Hide {at} until the list has a first item.", "An empty list shows no controls", "Controls that can do nothing confuse people.",
              ("Controls standing over",)),
            A("lone", "Is a tab row hidden when there is only one tab?", "No tab row for a single view.", "A lone tab stands over its panel.",
              "Remove a tab row with one tab", "At {at}, the tab row holds one tab.", "A lone tab stands over its panel.", "Remove the tab row of {at}.",
              "No tab row for one view", "A tab row with one tab offers no choice.", ("Tab rows with one tab",))],
        "facts": facts_table_6, "fix": "Hide the controls over {at}", "kept": "No controls over an empty list"},
    "TABLE-7": {
        "seen": "still", "about": ("list", "table", "tabs"), "say": "The chosen row is plain to see, marked in at least two ways.",
        "ask": [A("cues", "Can the chosen row be told at a glance, by two cues or more?", "The chosen row differs in several ways.",
                  "The chosen row is only a slightly darker shade.", "Mark the chosen row in two ways",
                  "At {at}, the chosen item differs from the others in only {now}.", "The chosen row is only a slightly darker shade.",
                  "Give {at} a light tint and a thin outline, or a bold title.", "The chosen row is plain to see",
                  "A faint mark leaves people unsure which row is chosen.", ("Chosen item differs",))],
        "facts": facts_table_7, "fix": "Add a second mark to {at}", "kept": "The chosen row is plain to see"},
    "TABLE-8": {
        "seen": "still", "about": ("table", "list"), "say": "A list with one act on every row lets people choose several rows and act once.",
        "ask": [A("many", "Where each row has the same act, can several rows be chosen at once?", "A tick box lets people choose many rows.",
                  "Each row has its own act and no way to choose several.", "Let people choose several rows",
                  "At {at}, every row has the same button, and no tick box.", "Each row has its own act and no way to choose several.",
                  "Add a tick box to each row of {at}. Show the act and the count in a bar above the list.", "Several rows can be chosen at once",
                  "Repeating the same act on forty rows costs forty clicks.", ("Same act on",))],
        "facts": facts_table_8, "fix": "Add tick boxes to {at}", "kept": "Several rows can be chosen"},
    "TABLE-9": {
        "seen": "still", "about": ("description-list", "list", "table", "card"), "say": "In a list of facts, each label stands left and its value right.",
        "ask": [A("sides", "In a list of facts, does each label stand left and its value right?", "Label left, value right, on every line.",
                  "A value stands at the left and its label at the right.", "Put labels left and values right",
                  "At {at}, the value stands left of its label.", "A value stands at the left and its label at the right.",
                  "Swap {at}: label at the left, value at the right.", "Label left, value right on every line",
                  "Values on the wrong side break the order people expect.", ("Fact lines",))],
        "facts": facts_table_9, "fix": "Put the label of {at} left and the value right", "kept": "Label left, value right"},
}

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('TABLE-2', 'order'), ('TABLE-2', 'sort'), ('TABLE-3', 'ends'), ('TABLE-4', 'merge')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
