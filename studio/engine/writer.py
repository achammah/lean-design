"""The writing model: one call that writes the improvements in the words of THIS screen and reads the whole screen
once for faults that the classifier kept or left unsure.

`writer` setting: None = the newest Gemini Flash-class model of the live model list (vision.newest_flash);
"none" = no writing model (the sentences are composed from frame names and words, improve.fallback_texts);
any other text = that model id.

The model sees the picture with numbered frames, the frames with their words, the improvements to write (with the
rules they come from, as input only) and the titles of the rules that are not broken. It answers JSON:
{"improvements": [{"id", "title", "seen", "change", "gain"}], "candidates": [{"rule", "frame", "title", "seen", "change", "gain"}]}.
A candidate is only a claim: Decision 2 rules on it (see `confirm`) before it enters the verdicts."""
import json

from . import data, vision

NO_WRITER = "none"
MAX_CANDIDATES = 15
SAMPLES = (0.2, 0.9)       # the subject read at medium thinking is read twice, at two temperatures; the others once
CONFIRM_AT = 0.5          # a candidate enters the verdicts when Decision 2 finds the remark true with at least this probability

STYLE = """How to write:
- title: a short statement of the fault on THIS screen, 60 characters at most.
- seen: name the visible things with their texts in quotes, copied exactly as they stand on the screen. One or two sentences.
- change: one act to make on this screen, naming the thing to change.
- gain: what the person who uses the screen gets, one short sentence.
- Plain words. Never quote or paraphrase the text of a rule, never name a rule or its id in these texts, never mention a model, a classifier or a verdict.
- Do not use long dashes."""

WRITE_JOB = """You review a screen for a designer. The picture shows the screen with numbered frames.
Write the texts of each improvement in "improvements". The rules are given only so that you know which fault is meant.
%s
Answer with JSON only: {"improvements": [{"id": <id>, "title": "", "seen": "", "change": "", "gain": ""}]}"""

SCAN_JOB = """You review a screen for a designer. The picture shows the screen with numbered frames; the words of the screen are listed with the frame they stand in.
Your one subject now: %s
Look with great care at this subject only. Read every text and every figure of the list of words, and compare them with each other and with the picture.
Report every fault of this subject that you can point at, up to %d, each with the visible words or figures in quotes and the id of the rule from the list "rules"
that fits it best. Another reader checks each candidate on the picture, so report what you see, small faults too. Two faults in two places are two candidates.
Report nothing that you cannot see.
%s
Answer with JSON only: {"candidates": [{"rule": "<rule id>", "frame": <frame number or null>, "title": "", "seen": "", "change": "", "gain": ""}]}"""

# one call for each subject; the rules offered are those of the groups named
SUBJECTS = [
    ("how figures, money, dates and units are written: spaces and separators, the size of cents, one thing written two ways, "
     "dates or amounts that do not agree with each other (a date with a time beside plain dates, a due date before the sent date)", ("LOC", "DATA", "XCON", "COPY"), "medium"),
    ("names and wording: one state or thing with several names, words that repeat on every line, labels that are long, vague, cryptic or not plain, "
     "headers with odd prefixes", ("COPY", "XCON", "LOC", "DENS"), "low"),
    ("what can be pressed: a line, card, word or figure that looks pressable but is not, or is pressable and looks like a label or plain text; "
     "targets that are small; a missing search field; a logo or icon without a name; where a row or an invoice line shows that it opens", ("AFFORD", "NAV", "GEST", "SPACE", "A11Y"), "low"),
    ("emphasis: which thing is strongest by colour, weight or size, and whether it is the thing that matters (open items over finished items); "
     "colours that carry no meaning; type sizes and weights that jump", ("HIER", "COLOR", "TYPE", "DEPTH", "DATA"), "low"),
    ("space and layout: large empty zones, a list that ends and leaves empty area, a column with nothing in it, counts such as '5 of 13' with room left, "
     "crowded or cut text, uneven gaps and alignment", ("LAY", "DENS", "TABLE", "CRAFT", "SPACE"), "low"),
    ("one state with two looks: tabs against filters, selected against active, status written as bar, word, pill or dash in different lines, "
     "the same kind of control drawn two ways", ("XCON", "FEED", "FORM", "COMP", "CHOICE", "GEST"), "low"),
]


def frame_lines(parts):
    out = []
    for p in parts:
        words = [a["t"] for a in p["atoms"] if a["t"]][:12]
        out.append({"frame": p["id"], "name": p["name"], "words": words})
    return out


def prompt(screen_name, parts, items):
    todo = [{"id": n, "frame": item.get("frame"), "rules": [{"id": r, "title": data.rules()[r]["title"],
                                                              "says": data.short(data.rules()[r]["rule"], 200)} for r in item["rules"][:4]]}
            for n, item in enumerate(items) if item.get("needs_text")]
    return "%s\n\nThe job of the screen: %s\n\nFrames: %s\n\nImprovements to write: %s" % (
        WRITE_JOB % STYLE, screen_name, json.dumps(frame_lines(parts), ensure_ascii=False), json.dumps(todo, ensure_ascii=False))


def write_texts(model, numbered, screen_name, parts, items):
    """Writes the texts into the items that need them (one call). Returns (dollars, error or None)."""
    if not any(i.get("needs_text") for i in items):
        return 0.0, None
    answer, dollars, error = vision.write_json(model, prompt(screen_name, parts, items), numbered)
    if not isinstance(answer, dict):
        return dollars, error or "the writer gave no JSON object"
    for entry in answer.get("improvements") or []:
        try:
            item = items[int(entry["id"])]
        except (KeyError, ValueError, IndexError, TypeError):
            continue
        if not item.get("needs_text"):
            continue
        texts = {k: entry[k].strip() for k in ("title", "seen", "change", "gain") if isinstance(entry.get(k), str) and entry[k].strip()}
        if {"title", "seen", "change"} <= set(texts):
            item.update(texts)
            item["from"] = "written"
            item["needs_text"] = False
    return dollars, None


def word_lines(parts, words):
    """'frame number: text' for each word, in reading order, so that the model reads exact strings."""
    from .boxes import inside
    lines = []
    for w in words[:400]:
        frame = next((p["id"] for p in sorted(parts, key=lambda p: (p["b"][2] - p["b"][0]) * (p["b"][3] - p["b"][1]))
                      if inside(w["box"], p["b"], 0.8)), None)
        lines.append("%s: %s" % ("-" if frame is None else frame, w["t"]))
    return lines


def scan_subject(model, numbered, parts, words, subject, temperature=0.2):
    text, groups, thinking = subject
    ids = [r for r in data.rules() if r.split("-")[0] in groups]
    rules = "; ".join("%s: %s" % (r, data.rules()[r]["title"]) for r in ids)
    prompt_text = "%s\n\nFrames: %s\n\nWords (frame: text): %s\n\nrules: %s" % (
        SCAN_JOB % (text, MAX_CANDIDATES, STYLE), json.dumps(frame_lines(parts), ensure_ascii=False), " | ".join(word_lines(parts, words)), rules)
    answer, dollars, _error = vision.write_json(model, prompt_text, numbered, temperature, thinking)
    found = []
    for c in ((answer or {}).get("candidates") or []) if isinstance(answer, dict) else []:
        if isinstance(c, dict) and c.get("rule") in ids and all(isinstance(c.get(k), str) and c[k].strip() for k in ("title", "seen", "change")):
            found.append({"rule": c["rule"], "frame": c.get("frame") if isinstance(c.get("frame"), int) else None,
                          "title": c["title"].strip(), "seen": c["seen"].strip(), "change": c["change"].strip(),
                          "gain": str(c.get("gain") or "").strip()})
    return found, dollars


def scan(model, image, parts, words, others):
    """Faults the classifier missed: the whole picture is read once for each subject, all at the same time.
    Returns (candidates, dollars). They are claims; `confirm` lets Decision 2 rule on each one."""
    from concurrent.futures import ThreadPoolExecutor
    from .improve import draw_numbers
    numbered = draw_numbers(image, parts, side=2000)
    jobs = [((t, tuple(g), level), temperature) for t, g, level in SUBJECTS for temperature in (SAMPLES if level != "low" else SAMPLES[:1])]
    with ThreadPoolExecutor(len(jobs)) as pool:
        results = list(pool.map(lambda job: scan_subject(model, numbered, parts, words, *job), jobs))
    found, dollars, seen = [], sum(d for _, d in results), set()
    for candidates, _ in results:
        for c in candidates:
            key = (c["rule"], c["frame"])
            if c["rule"] in others and key not in seen:       # two readings that report the same thing count once
                seen.add(key)
                found.append(c)
    return found, dollars


STRENGTH_JOB = """You review a screen for a designer. The picture shows the screen with numbered frames.
For EVERY rule of the list "rules" that this screen keeps, write what keeps it on THIS screen. The rules are kept already; find the visible thing that keeps each one.
Skip a rule only when nothing on the screen shows it. Expect to write at least 25 of them.
- title: the strength in a short phrase, 50 characters at most.
- seen: ONE sentence that names the visible things with their texts in quotes, copied exactly as they stand on the screen.
- frame: the number of the frame that shows it, or null.
- Plain words. Never quote or paraphrase the text of a rule, never name a rule or its id in these texts, never mention a model. No long dashes.
Answer with JSON only: {"strengths": [{"rule": "<rule id>", "frame": <frame number or null>, "title": "", "seen": ""}]}"""
MAX_STRENGTHS = 45


def write_strengths(model, numbered, parts, kept_rules):
    """Strengths in the words of the screen: [{"rule", "frame", "title", "seen"}] for the kept rules. Returns (list, dollars)."""
    rules = [{"id": r, "title": data.rules()[r]["title"], "says": data.short(data.rules()[r]["rule"], 160)} for r in kept_rules[:MAX_STRENGTHS]]
    text = "%s\n\nFrames: %s\n\nrules: %s" % (STRENGTH_JOB, json.dumps(frame_lines(parts), ensure_ascii=False), json.dumps(rules, ensure_ascii=False))
    answer, dollars, _error = vision.write_json(model, text, numbered)
    out, taken = [], set()
    for e in ((answer or {}).get("strengths") or []) if isinstance(answer, dict) else []:
        if isinstance(e, dict) and e.get("rule") in kept_rules and e["rule"] not in taken and \
                all(isinstance(e.get(k), str) and e[k].strip() for k in ("title", "seen")):
            taken.add(e["rule"])
            out.append({"rule": e["rule"], "frame": e.get("frame") if isinstance(e.get("frame"), int) else None,
                        "title": e["title"].strip(), "seen": e["seen"].strip()})
    return out, dollars


def truth_questions(remarks):
    """Is the remark true on the picture? A question of fact: Decision 2 separates true remarks (0.9 and more) from
    wrong ones (0.2 and less) better than a verdict on the rule (measured on the same candidates)."""
    return {"r%d" % n: {"type": "noul", "instructions":
            "The picture shows a user interface with numbered frames. Is this remark about the picture true, "
            "with its words, figures and places right? \"%s\"" % text[:400]} for n, text in enumerate(remarks)}


def verify(decider, numbered, items, candidates, strengths=()):
    """One call to Decision 2 for all remarks the writing model made: the `seen` of each written improvement and of each candidate.
    Returns (confirmed candidates merged per rule, the written items whose remark is not true, the strengths that are true). Only what is true enters the verdicts."""
    written = [i for i in items if i["from"] == "written"]
    remarks = [i["seen"] for i in written] + [c["seen"] for c in candidates] + [x["seen"] for x in strengths]
    if not remarks:
        return [], [], []
    answers = decider.ask(numbered, truth_questions(remarks))
    true = lambda n: (answers.get("r%d" % n) or {}).get("noul", 1.0 if n < len(written) else 0.0)   # a failed call keeps the items, drops the candidates
    untrue = [i for n, i in enumerate(written) if true(n) < CONFIRM_AT]
    by_rule = {}
    for n, c in enumerate(candidates, len(written)):
        if true(n) >= CONFIRM_AT:
            by_rule.setdefault(c["rule"], []).append({**c, "p": round(true(n), 3)})
    merged = []
    for rule_id, group in by_rule.items():       # several faults of one rule are one improvement with several places
        group.sort(key=lambda c: -c["p"])
        lead = dict(group[0])
        lead["seen"] = " ".join(c["seen"] for c in group[:3])
        lead["change"] = " ".join(c["change"] for c in group[:2])
        lead["frames"] = [c["frame"] for c in group if c["frame"] is not None][:6]
        merged.append(lead)
    start = len(written) + len(candidates)
    true_strengths = [x for n, x in enumerate(strengths, start) if true(n) >= CONFIRM_AT or "r%d" % n not in answers]
    return merged, untrue, true_strengths
