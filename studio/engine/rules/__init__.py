"""Every rule as the decision model is asked about it: one file for each subject (contract: DECIDE.md). Read with `all_rules()`."""
import importlib
import os
import pkgutil
import re
from pathlib import Path
from functools import lru_cache


@lru_cache(maxsize=1)
def all_rules():
    """{rule id: entry} of every subject file in this folder."""
    out = {}
    for module in sorted(m.name for m in pkgutil.iter_modules(__path__) if not m.name.startswith("_")):
        for rule_id, entry in importlib.import_module(f"{__name__}.{module}").RULES.items():
            if rule_id in out:
                raise ValueError("Two files hold %s." % rule_id)
            out[rule_id] = entry
    out.update(_own_words_entries(out))
    return out


ADDED = re.compile(r"added by .+? on \d{4}-\d\d-\d\d")
RUNNING = "Needs the running page"


def person_rules():
    """{rule id: {rule, right, wrong, seen}} of the rules that a PERSON added through the rule service: their grounding line says "added by <who> on <date>".
    Only these get a question made from their own words. The rules of the library that have no entry were left out on purpose (a bundle, a speed budget:
    one still picture cannot show them) and stay out. `seen` is "running" when the person's rule says "Needs the running page" in its grounding."""
    repo = Path(os.environ.get("RULESVC_REPO") or Path(__file__).resolve().parents[3])
    out = {}
    for path in sorted((repo / "rules").glob("*.md")):
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        for block in re.split(r"(?m)^### ", text)[1:]:
            rid = re.match(r"([A-Z0-9]+-\d+) ", block)
            ground = re.search(r"\*\*Grounding\.\*\*\s*(.*)", block)
            if not rid or not ground or not ADDED.search(ground.group(1)):
                continue
            def field(label):
                m = re.search(r"^\*\*" + re.escape(label) + r"\.?\*\*\.?\s*(.*?)(?=^\*\*[^\n]{1,60}\*\*|\Z)", block, flags=re.M | re.S)
                return m.group(1).strip() if m else ""
            out[rid.group(1)] = {"rule": field("Rule"), "right": field("✓ RIGHT"), "wrong": field("✗ WRONG"), "seen": "running" if RUNNING in ground.group(1) else "still"}
    return out


def _own_words_entries(have):
    return {i: own_words_entry(r) for i, r in person_rules().items() if i not in have and r["rule"]}


def own_words_entry(rule):
    """The entry of a rule that a person added: its own `rule` sentence is the question, its `right` example the yes, its `wrong` example the no.
    A rule that a still picture cannot show (`seen` "running") is kept and never asked."""
    return {"seen": rule.get("seen", "still"), "about": (), "ask": [{"key": "own", "q": "Does the screen follow this rule? %s" % rule["rule"], "yes": rule["right"] or "The screen follows the rule.",
                                                                     "no": rule["wrong"] or "The screen breaks the rule."}], "own_words": True}
