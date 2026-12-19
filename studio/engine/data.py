"""The shipped data: the rules and the atlas (components, atoms, layout templates). Built by engine.build_data."""
import json
import re
from functools import lru_cache

from .paths import ENGINE_DATA

SKIPPED_SUBJECTS = ()   # how to review, and speed: no picture shows them


def cut(text, limit):
    text = text or ""
    return text if len(text) <= limit else text[:limit].rsplit(" ", 1)[0] + " ..."


def short(text, limit=160):
    """The first sentence, cut at a clause when it is longer than the limit, so that it still reads whole."""
    sentence = re.split(r"(?<=[.!?])\s", (text or "").strip(), maxsplit=1)[0].rstrip(".")
    if len(sentence) <= limit:
        return sentence if sentence.endswith(("?", "!")) else sentence + "."
    for mark in ("; ", ": ", ", ", " and ", " or "):
        at = sentence.rfind(mark, int(limit * 0.45), limit)
        if at > 0:
            return sentence[:at].rstrip(",;:") + "."
    return sentence[:limit].rsplit(" ", 1)[0] + "…"


def safe_key(text):
    return re.sub(r"[^A-Za-z0-9_-]", "_", text)


@lru_cache(maxsize=1)
def rules():
    """{rule id: {title, group, rule, wrong, right, weight}} of the rules that a picture can show."""
    with open(ENGINE_DATA / "rules.json", encoding="utf-8") as handle:
        every = json.load(handle)
    return {i: r for i, r in every.items() if i.split("-")[0] not in SKIPPED_SUBJECTS}


@lru_cache(maxsize=1)
def atlas():
    with open(ENGINE_DATA / "atlas.json", encoding="utf-8") as handle:
        data = json.load(handle)
    data["comp"] = {c["i"]: c for c in data["comps"]}
    data["atom"] = {a["i"]: a for a in data["atoms"]}
    data["template"] = {t["i"]: t for t in data["tpl"]}
    return data


def templates(*groups):
    """The layout templates of the given groups: frames, arrangements, pages, sites, special."""
    return [t for t in atlas()["tpl"] if t["p"] in groups]


def choice_options(items):
    """Criteria of a choice question from templates: {safe key: 'Name: what it is'}."""
    return {safe_key(t["i"]): "%s: %s" % (t["n"], cut(t["w"], 110)) for t in items}


def template_by_key(key):
    return next((t for t in atlas()["tpl"] if safe_key(t["i"]) == key), None)


def rule_question(rule_id, about="design"):
    """The question that asks Decision 2 for the verdict on one rule."""
    r = rules()[rule_id]
    return {
        "type": "choice",
        "instructions": "A reviewer checks one rule on the %s in the picture. The rule: %s. %s Which verdict fits what can be seen?"
                        % (about, r["title"].rstrip("."), cut(r["rule"], 420)),
        "criteria": {
            "follows": "What can be seen follows the rule. Like: %s" % cut(r["right"], 240),
            "breaks": "What can be seen breaks the rule. Like: %s" % cut(r["wrong"], 240),
            "not_visible": "The picture does not show what this rule is about, so nobody can tell.",
        },
    }


@lru_cache(maxsize=1)
def template_svgs():
    """{template id: SVG of its drawing}"""
    with open(ENGINE_DATA / "template_svg.json", encoding="utf-8") as handle:
        return json.load(handle)
