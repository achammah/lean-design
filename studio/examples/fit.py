"""Does a reader's fault fit the rule it was filed under?

    python -m examples.fit            asks once for every reader "no" not asked yet, writes data/examples/fit.json

For each screen, ONE request to the decision model with the screen and, for each fault a reader found, a choice between
the rule it was filed under and the rules whose plain sentence (app/scenes) shares the most words with the reader's sentence.
build_index reads fit.json only: a rebuild asks nothing and costs nothing. The cost is logged in spend.jsonl like a reading."""
import json
import re
import time

from PIL import Image

from . import HOME, safe_key

FIT = HOME / "fit.json"
CANDIDATES = 8           # rules offered besides the one the fault was filed under
WORD = re.compile(r"[a-z]{3,}")
STOP = set("the and for with that this are not its has have from one only each than more into what when which their there they them was were been will can any all but out".split())


def words(text):
    """The words of a text, cut to their first five letters (icon, icons; label, labels, labelled)."""
    return {w[:5] for w in WORD.findall((text or "").lower()) if w not in STOP}


def key_of(screen, rule_id, ask):
    return "%s|%s|%s" % (screen, rule_id, ask)


def candidates(rule_id, why, sentences, allowed):
    mine = words(why)
    scored = sorted(((len(mine & words(s)) / (1 + len(words(s))) ** 0.5, r) for r, s in sentences.items() if r in allowed and r != rule_id),
                    reverse=True)
    return [rule_id] + [r for _, r in scored[:CANDIDATES]]


def load():
    try:
        return json.loads(FIT.read_text())
    except (OSError, ValueError):
        return {}


def ask(faults, sentences, allowed, picture_of, match=None):
    """faults: [(screen, rule id, ask, why)]. Asks what fit.json does not hold yet; returns the whole fit table."""
    from engine import vision
    from .build import log_spend
    table = load()
    by_screen = {}
    for screen, rule_id, ask_key, why, *_ in faults:
        if key_of(screen, rule_id, ask_key) not in table:
            by_screen.setdefault(screen, []).append((rule_id, ask_key, why))
    for screen, items in sorted(by_screen.items()):
        questions, offered, why_of = {}, {}, {}
        for n, (rule_id, ask_key, why) in enumerate(items):
            options = candidates(rule_id, why, match or sentences, allowed)
            qkey = "f%d" % n
            offered[qkey] = (rule_id, ask_key, options)
            why_of[qkey] = why
            questions[qkey] = {"type": "choice",
                               "instructions": 'A careful reader wrote this about the screen: "%s" Which design rule does exactly this fault break? '
                                               'Choose the rule whose sentence names this fault, not one it merely touches.' % why,
                               "criteria": {safe_key(r): sentences[r] for r in options}}
        with Image.open(picture_of(screen)) as image:
            picture = image.convert("RGB")
        picture.thumbnail((1500, 1500))
        decider = vision.Decider()
        started = time.time()
        answers = decider.ask(picture, questions)
        log_spend({"id": "fit-" + screen, "cost": round(decider.dollars, 5), "seconds": round(time.time() - started, 1),
                   "ok": not decider.errors, "at": time.strftime("%Y-%m-%d %H:%M:%S")})
        for qkey, (rule_id, ask_key, options) in offered.items():
            answer = answers.get(qkey)
            if not answer:
                continue
            by_key = {safe_key(r): r for r in options}
            probs = {by_key[k]: round(float(p), 3) for k, p in answer.get("probabilities", {}).items() if k in by_key}
            table[key_of(screen, rule_id, ask_key)] = {"filed": rule_id, "probabilities": probs, "why": why_of[qkey]}
        FIT.write_text(json.dumps(table, indent=1))
        print("%s: %d faults, $%.4f, %s" % (screen, len(offered), decider.dollars, decider.errors[:1] or "ok"), flush=True)
    return table


FITS_AT = 0.5


def short_sentence(rule_id, sentences):
    """The plain sentence of a rule: its scene sentence, cut to its first sentence."""
    text = sentences.get(rule_id, "")
    return re.split(r"(?<=[.;:])\s", text, maxsplit=1)[0].rstrip(";:") or text


def confirm(table, sentences, picture_of):
    """Second question for each fault, on the rule it now belongs to: does the reader's sentence name a fault that this
    rule's plain sentence speaks about? Stored as table[key]["fits"] (the yes)."""
    from engine import vision
    from .build import log_spend
    by_screen = {}
    for key, entry in table.items():
        if "fits" not in entry and entry.get("why"):
            by_screen.setdefault(key.split("|")[0], []).append(key)
    for screen, keys in sorted(by_screen.items()):
        questions = {}
        for n, key in enumerate(keys):
            home = home_rule(table[key])
            questions["c%d" % n] = {"type": "noul",
                                    "instructions": 'A careful reader wrote this about the screen: "%s" Does this fault break the rule "%s"? '
                                                    'Answer yes only when the rule speaks about this very kind of fault.' % (table[key]["why"], short_sentence(home, sentences)),
                                    "criteria": {"true_description": "The rule names this kind of fault.",
                                                 "false_description": "The fault is real but the rule speaks about something else."}}
        with Image.open(picture_of(screen)) as image:
            picture = image.convert("RGB")
        picture.thumbnail((1500, 1500))
        decider = vision.Decider()
        started = time.time()
        answers = decider.ask(picture, questions)
        log_spend({"id": "fits-" + screen, "cost": round(decider.dollars, 5), "seconds": round(time.time() - started, 1),
                   "ok": not decider.errors, "at": time.strftime("%Y-%m-%d %H:%M:%S")})
        for n, key in enumerate(keys):
            answer = answers.get("c%d" % n)
            if answer and "noul" in answer:
                table[key]["fits"] = round(float(answer["noul"]), 3)
                table[key]["fits_rule"] = home_rule(table[key])
        FIT.write_text(json.dumps(table, indent=1))
        print("%s: %d checked, $%.4f, %s" % (screen, len(keys), decider.dollars, decider.errors[:1] or "ok"), flush=True)
    return table


def fits(entry):
    """True when the fault may be shown under its home rule: not yet checked (None), or a yes of at least FITS_AT."""
    return entry.get("fits") is None or entry["fits"] >= FITS_AT


def home_rule(entry, margin=0.1):
    """The rule a fault belongs to: the one it was filed under, unless another rule is clearly likelier."""
    probs = entry.get("probabilities") or {}
    filed = entry["filed"]
    if not probs:
        return filed
    best = max(probs, key=probs.get)
    return best if best != filed and probs[best] >= probs.get(filed, 0) + margin else filed


def main():
    from .build import TRUTH, reader_faults, plain_sentences, showable_rules
    from .build import rule_entries
    sentences = plain_sentences()
    allowed = showable_rules()
    entries = rule_entries()
    match = {r: " ".join([sentences.get(r, "")] + [a["q"] + " " + a["no"] for a in entries.get(r, {}).get("ask", [])]) for r in sentences}
    picture_of = lambda screen: TRUTH / (screen + ".png")
    table = ask(reader_faults(), sentences, allowed, picture_of, match)
    faults = {key_of(f[0], f[1], f[2]): f[3] for f in reader_faults()}
    for key, entry in table.items():
        entry.setdefault("why", faults.get(key, ""))
    confirm(table, sentences, picture_of)


if __name__ == "__main__":
    main()
