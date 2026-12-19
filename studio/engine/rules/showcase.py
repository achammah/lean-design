"""Questions and calculations for the subject "showcase pages" (3 rules). Helpers come from layout_balance.py.
These rules speak of a showcase page; on an app screen the kinds they ask about are not there, so nothing is asked."""
import re

from .layout_balance import PX, _area, _check, _cx, _cy, _fact, _hi, _ids, _lim, _lo, _merge, _n, _pl, _q, _want

ACTIONS = ("button-primary", "button", "link")


def _hero(s):
    h = s.of("hero")
    return h[0] if h else None


def _viewport_height(s):
    v = _lim("SHOW-1", "showFirstScreenSize")
    h = v[1] if isinstance(v, (list, tuple)) and len(v) > 1 else None
    return min(s.height, h) if h else s.height


# ---- SHOW-1 --------------------------------------------------------------------------------------------------
def facts_show_1(s):
    out = []
    hero = _hero(s)
    if hero is not None:
        acts = [e for e in s.inside(hero.id) if e.kind in ACTIONS]
        filled = [e for e in acts if e.kind == "button-primary"]
        lt, ok = _check("SHOW-1", "showHeroActionsMax", "max", len(acts))
        out.append(_fact("The hero holds %s, %d of them filled" % (_pl(len(acts), "action"), len(filled)), lt, ok, _ids(acts[int(_hi(_lim("SHOW-1", "showHeroActionsMax")) or len(acts)):]), "count", len(acts), _want("SHOW-1", "showHeroActionsMax", "max"), "actions"))
        facts = [e for e in s.inside(hero.id) if e.kind in ("value", "price", "time", "count") or (e.text and re.search(r"\d", e.text) and e.kind in ("label", "title", "subtitle", "body"))]
        out.append(_fact("The hero shows %d number%s, price%s or date%s" % (len(facts), "" if len(facts) == 1 else "s", "" if len(facts) == 1 else "s", "" if len(facts) == 1 else "s"), "", None, _ids(facts), "add", len(facts), None, "facts"))
    for b in s.of("top-bar"):
        filled = [e for e in s.inside(b.id) if e.kind == "button-primary"]
        lt, ok = _check("SHOW-1", "showTopBarFilledMax", "max", len(filled))
        out.append(_fact("The top bar holds %d filled button%s" % (len(filled), "" if len(filled) == 1 else "s"), lt, ok, _ids(filled[int(_hi(_lim("SHOW-1", "showTopBarFilledMax")) or len(filled)):]), "count", len(filled), _want("SHOW-1", "showTopBarFilledMax", "max"), "buttons"))
    vh = _viewport_height(s)
    boxes = sorted((max(0, e.box[1]), min(vh, e.box[3])) for e in s.elements if e.level == "atom" and e.box[1] < vh and e.kind != "divider")
    if boxes and vh > 0:
        gaps, cur, start = [], 0.0, 0.0
        for y0, y1 in boxes:
            if y0 - cur > 0: gaps.append(y0 - cur)
            cur = max(cur, y1)
        if vh - cur > 0: gaps.append(vh - cur)
        top = max(gaps) if gaps else 0.0
        share = 100 * top / vh
        lt, ok = _check("SHOW-1", "showEmptyBandShare", "max", share, "%")
        out.append(_fact("The largest empty band takes %d%% of the first screen" % round(share), lt, ok, [], "add", round(share), _want("SHOW-1", "showEmptyBandShare", "max"), "%"))
    return out


# ---- SHOW-2 --------------------------------------------------------------------------------------------------
def facts_show_2(s):
    hero = _hero(s)
    if hero is None: return []
    vis = [e for e in s.inside(hero.id) if e.kind in ("image", "media", "video", "illustration", "map", "player")]
    if not vis: return []
    v = max(vis, key=_area)
    share = 100.0 * v.w / hero.w if hero.w else 0
    lt, ok = _check("SHOW-2", "showHeroVisualShareMin", "min", share, "%")
    out = [_fact("The visual takes %d%% of the hero width" % round(share), lt, ok, [v.id], "width", round(share), _want("SHOW-2", "showHeroVisualShareMin", "min"), "%")]
    txt = [e for e in s.inside(hero.id) if e.level == "atom" and e.text and not e.id.startswith(v.id + ".") and e.id != v.id]
    if txt and hero.h:
        top, bottom = min(e.box[1] for e in txt), max(e.box[3] for e in txt)
        off = abs((top + bottom) / 2 - _cy(v)) / hero.h * 100
        lt2, ok2 = _check("SHOW-2", "showHeroCentreOffset", "max", off, "%")
        out.append(_fact("The text block centre is %d%% of the hero height from the visual centre" % round(off), lt2, ok2, _ids(txt[:6]) + [v.id], "place", round(off), _want("SHOW-2", "showHeroCentreOffset", "max"), "%"))
    return out


# ---- SHOW-3 --------------------------------------------------------------------------------------------------
def _bands(s):
    return sorted([e for e in s.children("") if e.kind in ("hero", "section", "site-footer", "panel", "logo-row", "quote", "pricing-card", "card-grid", "feed")], key=lambda e: e.box[1])


def facts_show_3(s):
    bands = _bands(s)
    if len(bands) < 2: return []
    dens = [len([a for a in s.inside(b.id) if a.level == "atom"]) / max(_area(b), 1.0) for b in bands]
    ref = sorted(dens)[len(dens) // 2]
    dense = [d >= ref for d in dens]
    run = best = 0
    at, cur = [], []
    for b, d in zip(bands, dense):
        if d: cur.append(b); run += 1
        else: run, cur = 0, []
        if run > best: best, at = run, list(cur)
    out = [_fact("%d of %d bands are dense; the longest run of dense bands is %d" % (sum(dense), len(bands), best), "no two dense bands in a row", best <= 1, _ids(at), "kind", best, (None, 1), "bands")]
    last = bands[-1]
    acts = [e for e in s.inside(last.id) if e.kind in ("button-primary", "button")]
    out.append(_fact("The last band is %s and holds %d action%s" % (last.kind.replace("-", " "), len(acts), "" if len(acts) == 1 else "s"), "an action or a summary, not footer links alone", bool(acts) or last.kind != "site-footer", [last.id], "add", len(acts), (1, None), "actions"))
    return out


RULES = {
    "SHOW-1": {"seen": "still", "about": ("hero", "top-bar"),
               "ask": [_q("start", "Can the main task start in working form on the first screen, not behind a Learn more?",
                          "The form, search or slots that start the main task are there on the first screen.",
                          "The first screen offers a slogan and buttons but no working start of the main task."),
                       _q("name", "Can a stranger name the one thing this page offers after one look?",
                          "One thing is clear after one look.",
                          "The first screen shows a mood, not a thing."),
                       _q("fact", "Does the first screen show one hard fact, such as a price, a place or a date?",
                          "One number, place, price or date stands in view.",
                          "No hard fact stands on the first screen."),
                       _q("acts", "Does the hero hold one main action and at most one other?",
                          "One filled action in the hero, and at most one second action.",
                          "The hero holds three or more actions."),
                       _q("bar", "Does the top bar hold one filled button, with log in as a text link?",
                          "One filled button in the top bar; log in is a link.",
                          "The top bar holds several filled buttons."),
                       _q("band", "Is the first screen free of a large empty band?",
                          "No empty band takes a large share of the height.",
                          "A large empty band stands on the first screen.")],
               "facts": facts_show_1, "fix": "Keep one filled button in the hero", "kept": "The first screen works and says one thing"},
    "SHOW-2": {"seen": "still", "about": ("hero",),
               "ask": [_q("visual", "Does the hero visual take half the width or more, or sit large under the text?",
                          "The visual has real width, or the hero is plain text with no picture.",
                          "A small thumbnail sits under a centred stack of text."),
                       _q("centre", "Is the text block centred on the height of the visual?",
                          "The text block is centred beside the visual.",
                          "The text sits high or low beside the visual."),
                       _q("calm", "Does text over a scene sit on the calm part of the picture?",
                          "Scene text sits on the calm part, above the middle.",
                          "Scene text sits on the busy part of the picture.")],
               "facts": facts_show_2, "fix": "Widen the hero picture", "kept": "The hero visual has real width"},
    "SHOW-3": {"seen": "still", "about": ("section", "hero", "site-footer"),
               "ask": [_q("pace", "Do plain bands break up the dense ones?",
                          "Dense bands alternate with plain ones.",
                          "Dense bands follow one another with no plain band between."),
                       _q("proof", "Does each heading's promise have a picture or a live example beside it?",
                          "Each claim is shown; only a price list, an FAQ, a specs table or a form stands without a picture.",
                          "Headings promise things that no picture or example on the screen shows."),
                       _q("close", "Does the page end on a real close, such as an action or a summary?",
                          "The last band holds a main action or a summary.",
                          "The page ends on footer links alone.")],
               "facts": facts_show_3, "fix": "Put a plain band between {at}", "kept": "Pacing and proof hold the visitor"},
}


TEXT = {
    ("SHOW-1", "start"): ("Start the main task on the first screen", "The first screen offers no working start of the main task.", "The first screen offers a slogan and buttons, but no form or search.",
                          "Put the working form, search or slots in the hero, in place of a Learn more.", "The main task starts on the first screen", "A visitor who must click again to start often leaves."),
    ("SHOW-1", "name"): ("Say one thing on the first screen", "A stranger cannot name the one thing this page offers.", "The first screen shows a mood, not a thing.",
                         "Write one plain headline that names what the page offers.", "One thing is clear after one look", "A visitor decides in seconds whether the page is for them."),
    ("SHOW-1", "fact"): ("Show one hard fact", "No price, place or date stands on the first screen.", "The first screen holds no number, place, price or date.",
                         "Add one hard fact to the hero, such as a price or a date.", "One hard fact stands in view", "A hard fact makes the offer real."),
    ("SHOW-1", "acts"): ("Keep one filled button in the hero", "The hero holds {now} actions, and {n} are too many: {at}.", "The hero holds too many actions.",
                         "Keep the main action filled. Remove {at}, or make it a plain link.", "The hero holds one main action", "With many buttons, nobody knows which to press first."),
    ("SHOW-1", "bar"): ("Keep one filled button in the top bar", "The top bar holds {now} filled buttons. {n} too many: {at}.", "The top bar holds several filled buttons.",
                        "Keep one filled. Draw {at} as a text link.", "The top bar has one filled button", "Two filled buttons in a row compete for the same press."),
    ("SHOW-1", "band"): ("Fill the empty band", "The largest empty band takes {now} of the first screen.", "A large empty band stands on the first screen.",
                         "Close the empty band, now {now} of the first screen, or fill it with content.", "No large empty band on the first screen", "An empty band pushes the offer below the fold."),
    ("SHOW-2", "visual"): ("Enlarge the hero picture", "The picture takes {now} of the hero width.", "A small picture sits under a stack of centred text.",
                           "Widen {at} so it takes {want} of the hero width, with the text beside it.", "The picture takes half the width", "A thumbnail looks like an afterthought and shows nothing."),
    ("SHOW-2", "centre"): ("Centre the text on the picture", "The text block is {now} of the hero height off the middle of the picture.", "The text sits high or low beside the picture.",
                           "Move the text block so its middle meets the middle of {at}.", "The text is centred beside the picture", "A text block at the wrong height leaves a gap on one side."),
    ("SHOW-2", "calm"): ("Move the text to the calm part", "Text sits on the busy part of the scene.", "Scene text sits on a busy part of the picture.",
                         "Move the text to the calm part of the picture, above the middle.", "Text sits on the calm part", "Words on a busy part are hard to read."),
    ("SHOW-3", "pace"): ("Break the dense bands", "{now} dense bands follow one another.", "Dense bands follow one another with no rest between.",
                         "Put a plain band, such as a short quote, between {at}.", "No two dense bands touch", "A page of dense bands tires the reader and is skimmed."),
    ("SHOW-3", "proof"): ("Show what each heading promises", "A heading promises something that no picture or example shows.", "A claim in a heading has no picture beside it.",
                          "Add a picture or live example beside the heading.", "Each claim is shown", "A claim with no proof is easy to doubt."),
    ("SHOW-3", "close"): ("End the page on an action", "The last band is {at} and holds {now} actions.", "The page ends on footer links alone.",
                          "On {at}: add a closing band with one main action above the footer.", "The page ends on an action", "A page that ends on links leaves the visitor with no next step."),
}

SAY = {
    "SHOW-1": "The first screen starts the main task, says one thing, and holds one main button.",
    "SHOW-2": "The hero picture takes half the width, with the text centred beside it.",
    "SHOW-3": "A long page breaks dense bands with plain ones, and ends on an action.",
}
_merge(RULES, TEXT, SAY)

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('SHOW-1', 'start'), ('SHOW-1', 'name'), ('SHOW-1', 'fact'), ('SHOW-2', 'calm'), ('SHOW-3', 'proof')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
