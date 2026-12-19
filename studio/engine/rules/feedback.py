"""Subject: feedback, status and motion (FEED-1 to FEED-16). Most of these need time, a press or the code: only the still halves are asked."""
import re

from .data_money import TOL, Q, bound, entry, fact, far, ids, last, lim, meets, say, spread

CHIPS = ("tag", "badge", "flag")


def _rows(s):
    return [e for e in s.elements if e.kind == "list-item" or re.match(r"(line|row)-\d+$", last(e))]


GENERIC = {"please", "wait", "loading", "working", "busy", "just", "a", "moment", "one", "second", "hold", "on"}


def _num_words(text):
    """Words of a text that say something about the stage (no 'please wait')."""
    return len([w for w in re.findall(r"[^\W\d_]{2,}", (text or "").lower()) if w not in GENERIC])


# ================================================================ FEED-2
def facts_feed_2(s):
    out = []
    for w in s.of("progress", "status-bar") + [e for e in s.of("progress-bar", "progress-ring") if not any(e.id.startswith(p.id + ".") for p in s.of("progress", "status-bar"))]:
        inner = [e for e in s.inside(w.id) if e.text.strip()] + ([w] if w.text.strip() else [])
        stage = [e for e in inner if _num_words(e.text) >= 1]
        marks = [e for e in s.inside(w.id) if e.kind in ("progress-bar", "progress-ring", "stepper")] + ([w] if w.kind in ("progress-bar", "progress-ring") else [])
        counts = [e for e in inner if re.search(r"\d+\s*(%|of|/)|step \d|\d+ left|about \d+", e.text, re.I)]
        out.append(fact("%d lines describe the stage of the wait" % len(stage), "a text names the current stage", bool(stage), ids(stage or [w]), "add", len(stage), ("stage text",)))
        out.append(fact("%d progress marks and %d lines with a figure of advancement" % (len(marks), len(counts)), "a sign of advancement", bool(marks or counts), ids(marks + counts or [w]), "add", len(marks) + len(counts), ("progress",)))
        break
    return out


# ================================================================ FEED-4
def facts_feed_4(s):
    out = []
    for sk in s.of("skeleton"):
        blocks = [e for e in s.inside(sk.id) if e.level == "atom" and not e.text.strip()] or [e for e in s.inside(sk.id)]
        like = {}
        for b in blocks:
            like.setdefault(b.like or last(b).rsplit("-", 1)[0], []).append(b)
        worst = max(like.values(), key=lambda g: spread([b.h for b in g]), default=[])
        out.append(fact("%d placeholders; like blocks differ in height by %s px" % (len(blocks), say(round(spread([b.h for b in worst]), 1))), "the same height as the content that replaces them", spread([b.h for b in worst]) <= TOL, ids(worst), "height", round(spread([b.h for b in worst]), 1), (None, TOL), "px"))
        break
    frame = s.of("top-bar", "side-nav", "page-header", "tabs", "search-field")
    sks = s.of("skeleton")
    if sks:
        held = [f for f in frame if any(f.id.startswith(k.id + ".") for k in sks)]
        out.append(fact("%d of %d frame parts stand inside the loading region" % (len(held), len(frame)), "the frame shows while only the data waits", not held, ids(held), "place", len(held), (None, 0)))
        cover = sum(k.w * k.h for k in sks) / (s.width * s.height) if s.width and s.height else 0
        out.append(fact("Placeholders cover %d%% of the screen" % round(100 * cover), "", None, ids(sks), "fill", round(cover, 2)))
    return out


# ================================================================ FEED-6
def facts_feed_6(s):
    out = []
    for m in s.of("empty-state", "alert", "dialog"):
        inner = s.inside(m.id)
        btn = [e for e in inner if e.kind in ("button", "button-primary", "link")]
        body = [e for e in inner if e.kind in ("body", "subtitle", "caption", "text-block") and e.text.strip()]
        pic = [e for e in inner if e.kind in ("illustration", "icon", "image")]
        words = sum(len(e.text.split()) for e in inner if e.text.strip())
        out.append(fact("%d words, %d lines of body, %d pictures, %d buttons" % (words, len(body), len(pic), len(btn)), "", None, ids(btn + body + pic), "add", len(btn)))
        out.append(fact("%d buttons or links for the next act" % len(btn), "the next action is offered", bool(btn), ids(btn or [m]), "add", len(btn), ("button",)))
        break
    return out


# ================================================================ FEED-9
def facts_feed_9(s):
    out = []
    chips = [e for e in s.elements if e.kind in CHIPS and e.text.strip()]
    by_text = {}
    for c in chips:
        by_text.setdefault(c.text.strip().lower(), []).append(c)
    looks = {t: (g[0].fill, g[0].ink.colour if g[0].ink else "", any(k.kind == "icon" for k in s.inside(g[0].id))) for t, g in by_text.items()}
    need = lim("FEED-9", "feedStateChannels")
    pairs = [(a, b, sum(x != y for x, y in zip(looks[a], looks[b]))) for i, a in enumerate(looks) for b in list(looks)[i + 1:]]
    if pairs:
        worst = min(pairs, key=lambda p: p[2])
        out.append(fact("%d states; the closest pair differs in %d ways (fill, colour, icon)" % (len(by_text), worst[2]), bound(need, "ways"), meets(worst[2], need), ids([by_text[worst[0]][0], by_text[worst[1]][0]]), "colour", worst[2], need, "ways"))
    rows = _rows(s)
    if len(rows) > 1:
        per = []
        for r in rows:
            cs = [c for c in chips if c.id.startswith(r.id + ".")]
            cols = {re.sub(r"-\d+$", "", last(c)) + str(round(c.box[0] / 40)) for c in cs}
            per.append((r, cs, cols))
        multi = [r for r, cs, cols in per if len(cols) >= 2]
        withchip = [r for r, cs, _ in per if cs]
        out.append(fact("%d of %d rows carry chips in two or more columns" % (len(multi), len(rows)), "chips in one column only", not multi, ids(multi), "remove", len(multi), (None, 0), "rows"))
        out.append(fact("%d of %d rows carry a chip" % (len(withchip), len(rows)), "only rows whose state asks for an act", len(withchip) < len(rows), ids(withchip), "remove", len(withchip), (None, len(rows) - 1), "rows"))
    return out


# ================================================================ FEED-14
def facts_feed_14(s):
    out = []
    for c in s.of("carousel"):
        pause = [e for e in s.inside(c.id) + [x for x in s.elements if x.parent == c.parent] if re.search(r"pause|stop|⏸", e.text or "", re.I) or (e.kind in ("icon-button", "button") and re.search(r"pause|stop", e.name or "", re.I))]
        out.append(fact("Carousel with %d pause controls" % len(pause), "a visible pause", bool(pause), ids(pause or [c]), "add", len(pause), ("pause",)))
    return out


RULES = {
    "FEED-1": far("needs the wait timed", "Match the feedback to the wait", "Feedback matches the wait", ("progress",)),
    "FEED-2": entry(("progress", "progress-bar", "progress-ring", "status-bar"), [
        Q("stage", "Does the wait say in words which stage is happening?",
          "A line names the stage, such as 'Confirming payment'.", "Only 'Please wait' or a bare spinner stands on the screen.",
          name="Name the stage of the wait", now="The wait {at} does not say what is happening.", now0="The wait only says 'Please wait'.",
          do="On {at}: write the stage, such as 'Confirming payment'.", done="The wait names its stage",
          why="A silent wait feels broken, and people press again."),
        Q("advance", "Does the wait show how far it has gone (a bar, steps or a percent)?",
          "A bar, a step count or a percent shows the advance.", "Nothing shows how far the wait has come.",
          name="Show how far the wait has gone", now="The wait {at} shows no bar, steps or percent.", now0="Nothing shows how far the wait has come.",
          do="On {at}: add a progress bar or a step count.", done="The wait shows how far it has gone",
          why="Readers cannot tell how long is left.")], facts_feed_2,
        "Name the stage in {at}", "A wait shows its stage and its advance",
        say="A wait shows what is happening and how far it has gone.", tags={'describe the stage': 'stage', 'progress marks': 'advance'}),
    "FEED-3": far("needs a press and a timed answer", "Show the result at once, then confirm", "The result shows at the press"),
    "FEED-4": entry(("skeleton",), [
        Q("shape", "Do the placeholders have the shape of the content that will replace them?",
          "Placeholders match each part of the final layout, row by row.", "Placeholders are a blank area or a lone spinner, so the content will make the page jump.",
          name="Match the placeholders to the content", now="Placeholders in {at} differ in height by up to {now} px.", now0="Placeholders do not match the shape of the content.",
          do="On {at}: give each placeholder the height of the content it replaces.", done="Placeholders match the final layout",
          why="When the content arrives, the page jumps."),
        Q("frame", "Do the header and the menus show while only the data region waits?",
          "The frame stands in place; only the data is a placeholder.", "The whole page, header included, is a placeholder or blank.",
          name="Keep the header out of the loading", now="Header or menu parts inside the loading region: {at}.", now0="The header and menus are part of the loading region.",
          do="On {at}: draw the header and menus at once. Let only the data wait.", done="Header and menus show while data loads",
          why="A blank frame makes the page feel slow.")], facts_feed_4,
        "Give {at} the shape of its final content", "Loading keeps the layout still",
        say="Grey placeholders have the shape of the content, and the header stays in place.", tags={'placeholders;': 'shape', 'frame parts': 'frame'}),
    "FEED-5": far("needs motion over time", "Move things along their own path", "Motion shows where things go"),
    "FEED-6": entry(("empty-state", "alert", "dialog"), [
        Q("care", "Is this end or error screen made with care, more than a bare default message?",
          "It has its own title, words and look, at the polish of the rest of the flow.", "It is a bare grey default such as 'Setup complete'.",
          name="Give the ending its own design", now="The ending {at} is a bare default message.", now0="The ending is a bare default message.",
          do="On {at}: give the screen a title, a short summary and an icon or picture.", done="The ending looks as made as the first screens",
          why="People remember how a flow ends."),
        Q("sum", "Does it say what happened?",
          "It sums up what happened, with its figures.", "It gives no summary of what happened.",
          name="Sum up what happened", now="The ending {at} does not say what happened.", now0="The ending does not say what happened.",
          do="On {at}: add one line saying what was done, with its figures.", done="The ending says what happened",
          why="Readers cannot tell if the act worked."),
        Q("next", "Does it offer the next action?",
          "A button offers the next step.", "It ends with no next step.",
          name="Offer the next step", now="The ending {at} offers no next step.", now0="The ending offers no next step.",
          do="On {at}: add one button for the next step, such as 'Add your first order'.", done="One button offers the next step",
          why="Readers reach a dead end and leave.")], facts_feed_6,
        "Add a summary and a next action to {at}", "Endings are made with care",
        say="The last screen sums up what was done and offers one clear next step.", tags={'next act': 'next'}),
    "FEED-7": far("needs hover and press states", "Draw every state of a control", "Controls answer hover and press"),
    "FEED-8": far("needs the code of the page", "Use the library's own motion", "Motion follows the library"),
    "FEED-9": entry(("list", "table", "list-item"), [
        Q("alike", "Does each state of an object look different from the others in at least two ways?",
          "Pending, active, done and failed differ in colour and in icon or word.", "Two states, such as pending and active, share one look.",
          name="Give each state its own look", now="The two closest states differ in {now} way(s): {at}.", now0="Two states share one look.",
          do="On {at}: change the colour and add an icon so each state looks different.", done="Each state differs in two ways",
          why="Readers take a pending item for an active one."),
        Q("columns", "Are chips kept to one column, with the other columns in plain text?",
          "Only the state column may carry a chip.", "Chips fill several columns of one row.",
          name="Keep chips to one column", now="Rows with chips in several columns: {at}.", now0="Chips fill several columns of a row.",
          do="On {at}: keep a chip only in the state column. Set the other columns in plain text.", done="Chips stand in one column only",
          why="Chips in every column turn the table into noise."),
        Q("some", "Does a soft chip stand only on the rows whose state asks for an act, not on every row?",
          "Normal rows are plain; only the one that asks for an act has a chip.", "Every row of the list carries a chip.",
          name="Chip only the rows that need action", now="Rows that carry a chip: {at}.", now0="Every row of the list carries a chip.",
          do="On {at}: remove the chip from normal rows. Keep it on rows that need action.", done="Only rows that need action carry a chip",
          why="When every row has a chip, none stands out.")], facts_feed_9,
        "Give each state of {at} its own look", "Each state reads as itself",
        say="Each state has its own look, and a chip marks only the state that needs action.", tags={'closest pair': 'alike', 'two or more columns': 'columns', 'rows carry a chip': 'some'}),
    "FEED-10": far("needs the curve of the motion", "Ease arrivals out", "Arrivals slow down"),
    "FEED-11": far("needs the code of the motion", "Move only transform and opacity", "Only cheap properties move"),
    "FEED-12": far("needs the page loading over time", "Show data final at first paint", "Data appears final"),
    "FEED-13": far("needs a click during motion", "Let clicks land during motion", "Motion never makes a person wait"),
    "FEED-14": entry(("carousel",), [
        Q("pause", "Does each carousel or rotating notice show a visible pause control?",
          "A pause control sits beside the moving content.", "The carousel moves with no visible way to pause it.",
          name="Add a pause to the carousel", now="The carousel {at} has no visible pause.", now0="The carousel has no visible pause.",
          do="On {at}: add a pause button beside the moving content.", done="The carousel has a visible pause button",
          why="Readers cannot stop it to read.")], facts_feed_14,
        "Add a pause control to {at}", "Moving content can be paused",
        say="Anything that moves by itself has a visible pause."),
    "FEED-15": far("needs data updating over time", "Keep old values while new ones load", "Updates keep the reader's place"),
    "FEED-16": far("sound and touch are not in a picture", "Tie each sound to a real event", "Sound marks real events"),
}

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'FEED-1': 'The longer the wait, the more the screen shows: a bar, then an estimate and Cancel.',
    'FEED-3': 'A safe, likely act such as a like shows its result at once; failure undoes it.',
    'FEED-5': 'Things that move or leave do so quickly, so people see where they went.',
    'FEED-7': 'Every control answers a hover and a press at once, by one small colour change.',
    'FEED-8': "Motion comes from the product's one set of animations, not from new ones made by hand.",
    'FEED-10': 'Things arrive fast and slow to a stop; nothing bounces unless the person threw it.',
    'FEED-11': 'Motion changes only colour, fade or position, and a hover never changes size or place.',
    'FEED-12': 'A page shows its data final with one short fade at most; nothing reveals on scroll.',
    'FEED-13': 'Every click lands, even mid-animation, and the control changes on the click.',
    'FEED-15': 'When data refreshes, old values stay in view, and no row moves under the pointer.',
    'FEED-16': 'A sound plays only for a real event, once, beside a visible change.',
}.items():
    RULES[_id]["say"] = _say
