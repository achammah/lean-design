"""Subject: diagrams (DIAG-1 to DIAG-4). A diagram is a `diagram` element; its boxes are its direct children, its lines are
children of the kinds edge, line, connector or arrow. Lines are thin boxes; a bent line is several thin pieces."""
from .data_money import TOL, Q, bound, entry, fact, ids, lim, lo, meets, say

LINES = ("edge", "line", "connector", "arrow")
TEXTS = ("label", "caption", "title", "legend", "legend-block", "key", "body", "subtitle", "eyebrow")


def parts(s, d):
    kids = [e for e in s.inside(d.id) if e.parent == d.id]
    lines = [e for e in kids if e.kind in LINES]
    nodes = [e for e in kids if e.kind not in LINES and e.kind not in TEXTS]
    return nodes, lines


def _horizontal(e):
    return e.w >= e.h


def _thin(e):
    return min(e.w, e.h) <= 3 * TOL


def _word_text(s, e):
    return (e.text or " ".join(k.text for k in s.inside(e.id) if k.text)).strip()


def _touch(a, b, slack=TOL):
    return a.box[0] <= b.box[2] + slack and b.box[0] <= a.box[2] + slack and a.box[1] <= b.box[3] + slack and b.box[1] <= a.box[3] + slack


# ================================================================ DIAG-1
def facts_diag_1(s):
    out = []
    cap = lim("CRAFT-6", "craftDiagramNodesMax")
    for d in s.of("diagram"):
        nodes, lines = parts(s, d)
        titles = [e for e in s.elements if e.kind in ("title", "subtitle") and (e.parent == d.id or (e.box[3] <= d.box[1] + TOL and d.box[1] - e.box[3] <= 2 * max(e.h, 1) + 40 and e.box[0] <= d.box[2]))]
        t = titles[0].text.strip() if titles else ""
        out.append(fact("Title of the diagram: %s (%d words)" % ("'%s'" % t[:40] if t else "none", len(t.split())), "the title says which question it answers", bool(t) and len(t.split()) > 1, ids(titles or [d]), "words", len(t.split()), (2, None), "words"))
        out.append(fact("%d boxes and %d lines" % (len(nodes), len(lines)), bound(cap, "boxes"), meets(len(nodes), cap), ids(nodes), "count", len(nodes), cap, "boxes"))
        break
    return out


# ================================================================ DIAG-2
def facts_diag_2(s):
    out = []
    short = lo(lim("DIAG-2", "diagramLineBend"))
    for d in s.of("diagram"):
        nodes, lines = parts(s, d)
        ortho = [l for l in lines if _thin(l)]
        through = []
        for l in ortho:
            a0, a1 = (l.box[0], l.box[2]) if _horizontal(l) else (l.box[1], l.box[3])
            for n in nodes:
                n0, n1 = (n.box[0], n.box[2]) if _horizontal(l) else (n.box[1], n.box[3])
                cross = (n.box[1] + TOL < l.box[3] and l.box[1] < n.box[3] - TOL) if _horizontal(l) else (n.box[0] + TOL < l.box[2] and l.box[0] < n.box[2] - TOL)
                if cross and a0 < n0 - TOL and a1 > n1 + TOL:
                    through.append((l, n))
        out.append(fact("%d lines pass through a box they do not join" % len(through), "none", not through, ids([x for p in through for x in p]), "order", len(through), (None, 0), "lines"))
        shared = []
        for i, a in enumerate(ortho):
            for b in ortho[i + 1:]:
                if _horizontal(a) != _horizontal(b):
                    continue
                if _horizontal(a):
                    same = abs((a.box[1] + a.box[3]) / 2 - (b.box[1] + b.box[3]) / 2) <= TOL
                    run = min(a.box[2], b.box[2]) - max(a.box[0], b.box[0])
                else:
                    same = abs((a.box[0] + a.box[2]) / 2 - (b.box[0] + b.box[2]) / 2) <= TOL
                    run = min(a.box[3], b.box[3]) - max(a.box[1], b.box[1])
                if same and run > 2 * TOL:
                    shared.append((a, b, run))
        out.append(fact("%d pairs of lines run on top of each other" % len(shared), "none", not shared, ids([x for p in shared for x in p[:2]]), "place", len(shared), (None, 0), "pairs"))
        if short is not None:
            jogs = []
            for l in ortho:
                length = l.w if _horizontal(l) else l.h
                ends = [o for o in ortho if o is not l and _touch(l, o)]
                if 2 * TOL < length < short and len(ends) >= 2 and not any(_touch(l, n) for n in nodes):
                    jogs.append(l)
            out.append(fact("%d bent pieces shorter than %s px" % (len(jogs), say(short)), "middle pieces at least %s px" % say(short), not jogs, ids(jogs), "width", min([(j.w if _horizontal(j) else j.h) for j in jogs] or [0]), (short, None), "px"))
        break
    return out


# ================================================================ DIAG-3
def facts_diag_3(s):
    out = []
    for d in s.of("diagram"):
        nodes, lines = parts(s, d)
        if not nodes:
            continue
        rows = []
        for n in sorted(nodes, key=lambda e: (e.box[1] + e.box[3]) / 2):
            c = (n.box[1] + n.box[3]) / 2
            for r in rows:
                if abs(r[0] - c) <= max(n.h, 1) / 2:
                    r[1].append(n)
                    break
            else:
                rows.append([c, [n]])
        main = max(rows, key=lambda r: len(r[1]))[1]
        out.append(fact("%d boxes in %d rows; the longest row holds %d" % (len(nodes), len(rows), len(main)), "the usual course is one row", len(main) > len(nodes) / 2, ids([n for n in nodes if n not in main]), "order", len(main), (len(nodes) // 2 + 1, None), "boxes"))
        qs = [n for n in nodes if _word_text(s, n).endswith("?")]
        weak = [n for n in qs if len([l for l in lines if _touch(l, n)]) < 2]
        if qs:
            out.append(fact("%d decision boxes, %d with fewer than two lines out" % (len(qs), len(weak)), "each decision has two or more lines", not weak, ids(weak or qs), "add", len(weak), (None, 0)))
        break
    return out


# ================================================================ DIAG-4
def facts_diag_4(s):
    out = []
    cap = lim("DIAG-4", "diagramStressedParts")
    for d in s.of("diagram"):
        nodes, lines = parts(s, d)
        words = [e for e in s.inside(d.id) if e.kind in ("label", "caption") and e.text.strip()]
        near = lambda w, l: abs((w.box[0] + w.box[2]) / 2 - (l.box[0] + l.box[2]) / 2) <= l.w / 2 + w.h and abs((w.box[1] + w.box[3]) / 2 - (l.box[1] + l.box[3]) / 2) <= l.h / 2 + w.h  # a label stands within one text line of its line
        bare = [l for l in lines if not any(near(w, l) for w in words)]
        if lines:
            out.append(fact("%d of %d lines carry no words" % (len(bare), len(lines)), "each line names what moves", not bare, ids(bare), "words", len(bare), (None, 0), "lines"))
        fills = [n.fill for n in nodes]
        common = max(set(fills), key=fills.count) if fills else ""
        loud = [n for n in nodes if n.fill != common or n.shadow]
        out.append(fact("%d boxes carry emphasis" % len(loud), bound(cap, "boxes"), meets(len(loud), cap), ids(loud), "fill", len(loud), cap, "boxes"))
        key = [e for e in s.inside(d.id) if e.kind == "legend-block" or e.kind == "legend"]
        keys = [k for g in key for k in (s.inside(g.id) or [g]) if k.kind not in ("legend", "legend-block")] or key
        drawn = {l.border for l in lines if l.border}
        if key:
            out.append(fact("Key lists %d kinds; %d line styles are drawn" % (len(keys), len(drawn)), "the key holds what is drawn and no more", len(keys) == len(drawn), ids(key), "count", len(keys), (len(drawn), len(drawn)), "kinds"))
        break
    return out


RULES = {
    "DIAG-1": entry(("diagram",), [
        Q("title", "Does the title say which question the diagram answers (not only the name of the system)?",
          "The title is a question or a claim, such as 'What happens when a payment fails'.", "The title only names the system, such as 'Architecture'.",
          name="Write the question as the title", now="The title of {at} names the system, not a question.", now0="The title only names the system.",
          do="On {at}: retitle it as its question, such as 'What happens when a payment fails'.", done="The title says which question it answers",
          why="Readers cannot tell what the drawing is meant to show."),
        Q("few", "Does every box and line serve that one answer, with nothing that could go?",
          "Each part serves the answer; extra questions have their own view.", "The drawing holds all that is known, and a second question hides in it.",
          name="Cut the boxes the answer does not need", now="Boxes in the diagram: {now}. The most is {want}.", now0="The drawing holds more boxes than its answer needs.",
          do="Cut the boxes from {now} to {want} or fewer; move the rest to a second view.", done="Every box serves the one answer",
          why="Too many boxes hide the answer.")], facts_diag_1,
        "Name the question in the title of {at}", "A diagram answers one question",
        say="A diagram answers one question, and its title says which.", tags={'Title of': 'title', 'boxes and': 'few'}),
    "DIAG-2": entry(("diagram",), [
        Q("pass", "Can each line be followed from end to end without passing through a box it does not join?",
          "No line crosses a strange box.", "A line runs through a box that it does not join.",
          name="Reroute the line around the box", now="Lines that pass through a box they do not join: {at}.", now0="A line runs through a box it does not join.",
          do="On {at}: move the line or the box so that no line crosses a strange box.", done="No line passes through a box",
          why="Readers cannot tell which box the line joins."),
        Q("own", "Does each line have its own path and its own place on the edge of a box, with no two lines on top of each other?",
          "Lines are spread over the edge and never share a piece.", "Several lines enter a box at one point and share their path.",
          name="Give each line its own path", now="Lines that run on top of each other: {at}.", now0="Several lines share one path.",
          do="On {at}: spread the lines over the edge of the box, one place for each.", done="Every line has its own path",
          why="Merged lines cannot be followed.")], facts_diag_2,
        "Reroute the lines of {at}", "Every line is followed at once",
        say="Every line has its own path and passes through no box it does not join.", tags={'pass through': 'pass', 'on top of each other': 'own', 'bent pieces': 'own'}),
    "DIAG-3": entry(("diagram",), [
        Q("usual", "Does the usual course run in one direction on one line of boxes, with waits and refusals beside it?",
          "The usual course reads as one straight line; exceptions stand beside it.", "Success, refusal and second try are mixed in one zigzag.",
          name="Put the usual path on one line", now="Boxes that stand off the main row: {at}.", now0="The usual path zigzags with the exceptions.",
          do="On {at}: line the usual steps up in one row. Put refusals and retries below it.", done="The usual path is one row of boxes",
          why="Mixed in, the exceptions hide the usual case."),
        Q("decide", "Does each decision box have two or more named lines out of it?",
          "Each question box has a line for each answer, and each line names it.", "A decision has one line out, or lines with no answer on them.",
          name="Name the lines out of a decision", now="Decision boxes with fewer than two lines out: {at}.", now0="A decision box has fewer than two lines out.",
          do="On {at}: draw one line out for each answer and write the answer on it.", done="Each decision has a named line per answer",
          why="A question with one way out hides the other case.")], facts_diag_3,
        "Put the usual course of {at} on one line", "The usual path runs one way",
        say="The usual path is one straight line; refusals and retries stand beside it.", tags={'boxes in': 'usual', 'decision boxes': 'decide'}),
    "DIAG-4": entry(("diagram",), [
        Q("words", "Does each line carry words that name what moves (a thing such as 'invoice', not 'sends')?",
          "Each line is labelled with the thing that moves.", "Lines have no words, or only 'sends' and 'uses'.",
          name="Write what moves on each line", now="Lines with no words: {at}.", now0="Lines carry no words.",
          do="On {at}: write the thing that moves on each line, such as 'invoice'.", done="Each line names what moves",
          why="Without words, readers guess what each line means."),
        Q("key", "Does the key list the kinds that are drawn and no others?",
          "The key matches the drawing.", "The key names a kind that is not drawn, or leaves one out.",
          name="Make the key match the drawing", now="The key lists {now} kinds, which does not match the drawing {at}.", now0="The key does not match the drawing.",
          do="On {at}: list in the key only the line styles that are drawn.", done="The key lists exactly what is drawn",
          why="A key with absent kinds teaches marks in vain."),
        Q("few", "Do at most the limit of parts stand out with a strong colour or a shadow?",
          "One or two parts stand out.", "Many parts are loud, so none leads.",
          name="Let two boxes at most stand out", now="Boxes that stand out: {at}. The most is {want}.", now0="Many boxes stand out.",
          do="On {at}: give a strong colour to two boxes at most. Draw the others plain.", done="Two boxes at most stand out",
          why="When many boxes shout, none leads.")], facts_diag_4,
        "Label the lines of {at}", "Marks have one meaning",
        say="Each line names what moves, the key lists what is drawn, and few boxes stand out.", tags={'carry no words': 'words', 'Key lists': 'key', 'carry emphasis': 'few'}),
}
