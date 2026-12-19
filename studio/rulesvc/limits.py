"""Reads the limits of a rule sentence by code: "at least 16 px apart", "no more than 3 rows", "between 4 and 8 words", "44 px or more".
Each limit is {id, op, n, unit, quantity, scope, at:[from, to], text}; `at` is the span of the words that say the limit, so a screen can mark them
and a draft can put the typed value in their place. `quantity` stays None here: the decision model names it (see draft.py)."""
import re

NUM = r"(\d+(?:\.\d+)?)"
UNITS = [("to 1", "to 1"), (":1", "to 1"), ("milliseconds", "ms"), ("millisecond", "ms"), ("ms", "ms"), ("seconds", "s"), ("second", "s"), ("secs", "s"), ("sec", "s"),
         ("percent", "%"), ("%", "%"), ("px", "px"), ("words", "words"), ("word", "words"), ("rows", "rows"), ("row", "rows"), ("times", "times"), ("s", "s")]
UNIT_RE = "(?:" + "|".join(re.escape(u) if not u[0].isalpha() else r"\b" + u + r"\b" for u, _ in UNITS) + ")"
UNIT_MAP = dict(UNITS)
GE = r"at least|no less than|not less than|a minimum of|minimum of|minimum|min\.?|over|more than|above|greater than|no fewer than"
LE = r"at most|no more than|not more than|up to|a maximum of|maximum of|maximum|max\.?|no longer than|no bigger than|no larger than"
LT = r"under|below|less than|fewer than"
EQ = r"exactly|precisely"
STOP = set("a an the are is be of and or to in on at for with no not each every that this it its as by from".split())


def _unit(raw): return UNIT_MAP.get(raw.lower().strip(), raw.strip())


def _num(x, unit):
    """whole numbers only (the Lean values are whole): a fraction of seconds becomes milliseconds"""
    f = float(x)
    if f == int(f): return int(f), unit
    if unit == "s": return int(round(f * 1000)), "ms"
    return None, unit


def _find(sentence):
    """[(start, end, op, [numbers as text], unit text, strict)] in the order of the sentence, no span inside another"""
    s = sentence; found = []
    for m in re.finditer(r"\bbetween\s+%s\s*(%s)?\s*(?:and|to)\s+%s\s*(%s)?" % (NUM, UNIT_RE, NUM, UNIT_RE), s, re.I):
        found.append((m.start(), m.end(), "range", [m.group(1), m.group(3)], m.group(4) or m.group(2) or "", False))
    for words, op, strict in ((GE, "≥", False), (LE, "≤", False), (LT, "<", False), (EQ, "=", False)):
        for m in re.finditer(r"\b(?:%s)\s+%s\s*(%s)?" % (words, NUM, UNIT_RE), s, re.I):
            strict = bool(re.match(r"(over|more than|above|greater than)", m.group(0), re.I))
            found.append((m.start(), m.end(), op, [m.group(1)], m.group(2) or "", strict))
    for words, op in ((r"or more|or higher|or bigger|or larger|or above|or longer|or wider|or taller", "≥"), (r"or less|or fewer|or lower|or smaller|or under|or shorter|or narrower", "≤")):
        for m in re.finditer(r"%s\s*(%s)\s+(?:%s)" % (NUM, UNIT_RE, words), s, re.I):
            found.append((m.start(), m.end(), op, [m.group(1)], m.group(2), False))
    found.sort(key=lambda f: (f[0], -(f[1] - f[0]))); out = []
    for f in found:
        if out and f[0] < out[-1][1]: continue
        out.append(f)
    return out


def _name(sentence, start, end, op, taken, prev_end=0):
    before = [w for w in re.findall(r"[A-Za-z]+", sentence[prev_end:start]) if w.lower() not in STOP][-2:]
    after = [w for w in re.findall(r"[A-Za-z]+", sentence[end:end + 40].split(" and ")[0]) if w.lower() not in STOP][:1]
    words = (before + after) or ["limit"]
    base = words[0].lower() + "".join(w.capitalize() for w in words[1:]) + {"≥": "Min", "≤": "Max", "<": "Under", "=": "Is", "range": "Range"}[op]
    name, i = base, 2
    while name in taken: name = "%s%d" % (base, i); i += 1
    return name


def read_limits(sentence, taken=()):
    """The limits of one sentence, in order. `taken`: value ids that exist, so that a new id is free."""
    out = []; taken = set(taken)
    for start, end, op, nums, unit_raw, strict in _find(sentence):
        unit = _unit(unit_raw) if unit_raw else ""; n = []
        for x in nums:
            v, unit = _num(x, unit)
            if v is None: n = []; break
            n.append(v)
        if not n: continue
        if len(n) == 2 and n[0] > n[1]: n.reverse()
        vid = _name(sentence, start, end, op, taken, out[-1]['at'][1] if out else 0); taken.add(vid)
        out.append({"id": vid, "op": op, "n": n, "unit": unit, "quantity": None, "scope": "any", "at": [start, end], "text": sentence[start:end], "strict": strict})
    return out
