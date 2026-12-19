"""One plain sentence for each value of the library, written by a text model from what the value holds and from the rule's own words around it, kept in names/sentences.json.
A sentence is a template with {sign} and {value}: the code puts the sign word and the figure (from the value's citation) in, so the model never writes a number.
python3 -I -m rulesvc.sentences [--all]      writes the sentences that are missing (or all)"""
import json, os, re, sys, time
from . import read, conditions as C, live

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sentences.json")
BATCH = 14
SIGN_WORD = {"atLeast": "at least", "atMost": "at most", "exactly": "exactly", "between": "within", "about": "about", "under": "under"}


# the sign words of the values whose Lean sign does not say the direction of their words; the Lean values are not changed
SIGN_OVERRIDE = {"feedStaggeredItemsMax": "at most about", "feedBlankMax": "about"}
# sentences written by hand where the generated sentence has a wrong subject, direction or figure: value id -> (template, sign, value).
# sign and value None keep the filled ones. The Lean values are not changed.
FIXED = {
    "colorFieldReach": ("A picked colour field covers the top {sign} {value} percent of the screen height before fading", None, None),
    "colorInkNever": ("Text {sign} uses pure black {value}", "never", "#000"),
    "colorMidToneFill": ("A strong colour fill that carries text is a fault when its lightness is {value}", "", None),
    "copyLabelWordsMax": ("A label, a status or a heading on an app screen is {sign} {value} words long, not counting a figure beside it", None, None),
    "copySentenceLabelsMax": ("An app screen holds {sign} {value} labels that read as a complete sentence", None, None),
    "dataRelativeTimeDays": ("A date is written as time ago for an age of {sign} {value} days, and as an absolute date after that", None, None),
    "dataSeriesSplitLimit": ("A chart with more than {value} lines that cross is split into several small charts", "", "5 to 6"),
    "dataDayStepSpan": ("A time chart steps by days for a span of {sign} {value} days, and by months beyond that", None, None),
    "densRareControlsFullWeightMax": ("A screen shows {sign} {value} rarely used controls at the same strength as everyday ones", None, None),
    "errCancelSeconds": ("A cancel takes effect {sign} {value}", "within", None),
    "feedClsPass": ("A page shift during loading is {value}", "", "about 0, or under 0.1"),
    "gestHueCountMax": ("One category is drawn in {sign} {value} distinct colours", "up to", "6 or 7"),
    "typoWeightsHeavy": ("In the heavy look on an app screen, font weights are {value}", "", "400 and 500 for text, and 700 for headings"),
    "layFocalPointsMax": ("A screen has {sign} {value} strong focal points outside the reading path, and more than that is a fault", None, None),
    "layTabletViewports": ("A tablet screen is checked for cut boxes at the window sizes {value}", "", "820×1180 px and 768×1024 px"),
    "perfPixelRatioMax": ("A canvas effect caps its pixel ratio at {value} times the screen's pixels per side", "", "2"),
    "tableMidPosToOffset": ("The most important item in a list {sign} sits in the positions {value}", "never", "3 through n−2"),
    "typoLightAccentRolesMax": ("An app screen gives the semi-bold weight 600 to {sign} {value} kinds of text", None, None),
}

# a hint for the model, for values whose figure is easy to misread
HINTS = {"hierGreyShadesLeverMin": "This is the number of text greys from which greys count as a way to set text apart (a floor), not a limit on greys.",
         "dataLabelValueRunMax": "This is the count from which lines of Label: Value at equal weight are a fault; write it as a fault.",
         "feedStaggeredItemsMax": "A ceiling. The sign word will read \"at most about\": write the sentence with {sign} {value} and do not add \"at most\" yourself.",
         "feedBlankMax": "A ceiling. The sign word will read \"about\": write \"A screen stays blank white for longer than {sign} {value} while loading\"."}
CRAFT = re.compile(r"\b(tier|scale|full-bleed|bleed|off the grid|grid|stiffness|spring|damping|weight range|stagger|easing|token|viewport|hairline|leading|kerning|glyph|ligature|elevation|affordance|skeleton|fixture|lever|chunk|hue|oklch|hsl|alpha|rem|em|ink|lock|roles?)\b", re.I)


def load():
    try: t = json.load(open(FILE, encoding="utf-8"))
    except (OSError, ValueError): t = {}
    t.update({k: v[0] for k, v in FIXED.items()})       # a hand-written sentence outranks the model's
    return t


def _context(rule_text, fig):
    if fig:
        i = rule_text.find(fig.split(" ")[0])
        if i >= 0: return rule_text[max(0, i - 170): i + 120].replace("\n", " ")
    return rule_text[:240].replace("\n", " ")


def _items(root):
    from .parts import _names
    names = _names(); allv = read.values(root); quant = C._quantities(); seen = {}; rules = {c["id"]: read.get_rule(c["id"], root) for c in read.list_rules(root)}
    for rid, r in rules.items():
        for v in r["source"]["values"]:
            if v["id"] in seen: continue
            info = allv[v["id"]]; fig = C._cited(root, v["id"], v["forms"]) or C._figure(info["rel"], v["forms"], v["unit"]); nm = names.get(v["id"], {})
            seen[v["id"]] = {"id": v["id"], "rule": rid, "name": nm.get("name", ""), "says": nm.get("says", ""), "what": info["what"], "sign": SIGN_WORD.get(info["rel"], info["rel"]), "rel": info["rel"],
                             "value": fig, "scope": C.WHERE.get(v["scope"], "any screen"), "part": (quant.get(v["quantity"]) or {}).get("part"),
                             "around": _context(r["rule"] + " " + r["test"], fig), "hint": HINTS.get(v["id"], "")}
    return list(seen.values())


PROMPT = """You write one plain sentence for each design limit below, for a shop owner who reads no code. For each item return a TEMPLATE, a sentence with two blanks written exactly {sign} and {value}.
The code puts the sign word (given as "sign": at least, at most, exactly, within, about, under) in {sign} and the figure with its unit (given as "value") in {value}. You never write a number.
Rules for the template:
- One sentence with a subject and a verb. The subject is the thing the limit is about. No colon, no brackets, no label followed by a figure.
- Say what is limited and where, in words a shop owner uses: "A screen has {sign} {value} filled buttons", "A button on a touch screen is {sign} {value} high and wide", "Two buttons stand {sign} {value} apart".
- Start with a capital letter. Use "{sign} {value}" together unless the sign is "one of" or "never" (then write only {value}, for example "A button is {value} high").
- Look at the rule words around the figure ("around"). When the figure says from which point a FAULT counts (the rule calls that count bad), write it as a fault, and write the or-more or or-fewer yourself without {sign}: "It is a fault when {value} or more facts look identical". Use "or more" for sign at least, "or fewer" for at most, "under" for under.
- When the figure defines a word (what counts as small text), say it: "Text under {value} counts as small text" must not use {sign}.
- When several limits of one subject differ by place or kind (text on the web, a note on a phone), name that place or kind so that no two read the same.
- The place comes from "scope", never wider: scope "a phone" means a phone only (not "a touch screen", a tablet is one too); "an app screen" and "a web page" likewise. When scope is "any screen" and the words name a device, say that device.
- A word of the craft is never left bare. Write what a person sees or measures, and give the plain meaning in the same sentence: "a font weight of 400 or 500, the normal and medium thickness", "a spring that settles fast (its stiffness is how hard it pulls back)", "starts at 95% of its size" for a scale, "a picture that runs to the screen edges" for full-bleed, "a 4 px grid" for the grid. A sentence must say what to look at on the screen.
- When an item has a "hint", follow it.
Answer with a JSON object: {"<id>": "<template>", ...} for every id, nothing else.

Items:
"""


def write(root=None, only_missing=True, emit=print, ids=None):
    root = read.repo(root); have = load(); items = [i for i in _items(root) if (i["id"] in ids if ids else not (only_missing and i["id"] in have))]
    vision = live._vision(); model = vision.newest_flash(); cost = 0.0
    if not model: raise SystemExit("no text model answers for this key")
    for k in range(0, len(items), BATCH):
        chunk = items[k:k + BATCH]; body = PROMPT + json.dumps([{x: i[x] for x in ("id", "name", "says", "what", "sign", "value", "scope", "part", "around", "hint")} for i in chunk], ensure_ascii=False, indent=0)
        out, dollars, err = vision.write_json(model, body, thinking="low"); cost += dollars
        if err or not isinstance(out, dict): emit("batch %d: %s" % (k // BATCH, err or "no object")); continue
        for i in chunk:
            t = out.get(i["id"])
            if isinstance(t, str) and valid(t, i["rel"]): have[i["id"]] = t.strip()
        json.dump(have, open(FILE, "w", encoding="utf-8"), indent=0, ensure_ascii=False); emit("%d of %d" % (min(k + BATCH, len(items)), len(items)))
    emit("cost about $%.3f" % cost); return have


def valid(t, rel):
    t = t.strip()
    if ": " in t or "(" in t or len(t.split()) < 4 or not t[:1].isupper() or "{value}" not in t: return False
    if rel in ("atLeast", "atMost", "exactly", "between", "about", "under") and "{sign}" not in t and not re.search(r"or (more|fewer|less)|under \{value\}|counts as", t): return False
    return not re.search(r"\d", t.replace("{value}", "").replace("{sign}", ""))


UNIT_AFTER = {"%": "%", "°": "°"}
NOT_NOUNS = {"px", "pt", "ms", "em", "rem", "s", "to", "of", "as", "is", "was", "has", "does", "this", "its", "less", "plus", "across", "status", "class", "focus"}


def prepare(rel, forms, unit, sign, value, template=""):
    """The two strings that fill {sign} and {value}: the sign word and the figure with its unit, as they stand in the sentence.
    A range is written "low to high" with no sign word; a sign with two numbers takes the bound that it names (at most: the larger, at least: the smaller)."""
    f = forms[0] if forms else []
    if rel == "between": sign = ""
    elif rel in ("atMost", "under") and re.search(r"\d\s*(?:to|–|-)\s*\d", value): value = re.sub(r"(\d+(?:\.\d+)?)\s*(?:to|–|-)\s*(\d+(?:\.\d+)?)", r"\2", value, 1)
    elif rel == "atLeast" and re.search(r"\d\s*(?:to|–|-)\s*\d", value): value = re.sub(r"(\d+(?:\.\d+)?)\s*(?:to|–|-)\s*(\d+(?:\.\d+)?)", r"\1", value, 1)
    after = re.search(r"\{value\}\s*([A-Za-z%°×]+)", template or "")
    spoken = bool(after) and after.group(1).lower() in {"px", "pt", "seconds", "second", "ms", "milliseconds", "percent", "%", "degrees", "°", "em", "rem", "times", "×", "x", "pixels", "points"}
    if unit in ("px", "pt", "%", "°", "ms", "s", "em", "rem") and unit not in value and not spoken:      # the unit that the value holds is always written
        value = value + (unit if unit in UNIT_AFTER else " " + unit)
    return sign, value


def _singular(word):
    if word.lower() in NOT_NOUNS or not word.endswith("s") or word.endswith(("ss", "us", "is")): return word
    if word.endswith("ies"): return word[:-3] + "y"
    if word.endswith(("ches", "xes", "sses", "shes")): return word[:-2]
    return word[:-1]


def render(template, sign, value):
    s = template.replace("{sign} ", (sign + " ") if sign else "").replace("{sign}", sign).replace("{value}", value)
    s = re.sub(r"\s{2,}", " ", s).rstrip(".")
    s = re.sub(r"\b(\d+) ?s\b", lambda m: "%s seconds" % m.group(1) if m.group(1) != "1" else "1 second", s)
    s = re.sub(r"(\d)\s*[–-]\s*(\d)", r"\1 to \2", s)
    s = re.sub(r"\bwithin (\d+) or (\d+)", r"\1 or \2", s)
    def one(m):      # after a filled 1 the counted noun is singular: "1 kind", "1 visual way"
        words = m.group(2).split(" "); out = []; done = False
        for w in words:
            if not done and w.lower() not in NOT_NOUNS and re.fullmatch(r"[A-Za-z]+s", w) and not w.endswith(("ss", "us", "is")):
                w = _singular(w); done = True
            out.append(w)
        return m.group(1) + " ".join(out)
    s = re.sub(r"(?<![\d.:/])(\b1 )((?:[A-Za-z]+ ){0,2}[A-Za-z]+s)(?=$|,| (?:such|at|across|to|of|in|on|for|that|within|per|from|when|before|after|with|and|or|made|showing|ahead)\b)", one, s)
    return s.rstrip(".")


def redo_ids(root=None):
    """The values to write again: those whose scope is a device or a kind of screen, those with a hint, and those whose sentence holds a bare word of the craft"""
    root = read.repo(root); have = load(); out = []
    for i in _items(root):
        t = have.get(i["id"], "")
        if i["scope"] != "any screen" or i["id"] in HINTS or CRAFT.search(t) or CRAFT.search(i["name"]): out.append(i["id"])
    return out


if __name__ == "__main__":
    if "--redo" in sys.argv: write(ids=set(redo_ids()))
    else: write(only_missing="--all" not in sys.argv)
