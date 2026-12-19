"""Builds the data files of the engine from the Lean app data.

    python -m engine.build_data

Reads app/data/{rules,rules-new,atlas}.js of the repository and writes
engine/data/rules.json and engine/data/atlas.json, small, with only what the
engine reads. Run it again when the rules or the atlas change."""
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
APP_DATA = REPO / "app" / "data"
OUT = Path(__file__).resolve().parent / "data"


def read_js(name):
    text = (APP_DATA / name).read_text(encoding="utf-8")
    text = text[text.index("{"):].replace("<\\/", "</")
    return json.JSONDecoder().raw_decode(text)[0]


def clean(text):
    """The rule text without source marks, code ticks and extra blanks."""
    text = re.sub(r"\s*`?\[derived[^\]]*\]`?", "", text or "")
    text = re.sub(r"\s*\*?\((?:source: )?[^()]{0,80}\bp{1,2}\.[^()]*\)\*?", "", text)
    return re.sub(r"\s+", " ", re.sub(r"[`*]", "", text)).strip()


def weight_of(full):
    found = re.search(r"\*\*Weight\.\*\*\s*(high|med|low)", full or "")
    return {"high": 3, "med": 2, "low": 1}.get(found.group(1), 2) if found else 2


def rules_from_markdown():
    """The rules of rules/*.md by id. app/data can be older than the Lean source: this fills the rules it lacks."""
    out = {}
    for path in sorted((REPO / "rules").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for block in re.split(r"(?m)^### (?=[A-Z0-9]+-\d+ )", text)[1:]:
            head, _, body = block.partition("\n")
            found = re.match(r"([A-Z0-9]+-\d+) \W+ (.+)", head)
            if not found:
                continue
            def field(label):
                match = re.search(r"\*\*%s\.?\*\*\s*(.+)" % label, body)
                return clean(match.group(1)) if match else ""
            out[found.group(1)] = {
                "title": clean(re.sub(r"\s*\[[^\]]*\]\s*$", "", found.group(2))),
                "group": path.stem.replace("-", " ").capitalize(),
                "rule": field("Rule"), "wrong": field("✗ WRONG"), "right": field("✓ RIGHT"), "weight": weight_of(body)}
    return out


def build_rules():
    app = read_js("rules.js")
    app.update(read_js("rules-new.js"))
    out = {}
    for rule_id, r in app.items():
        out[rule_id] = {
            "title": clean(r["title"]), "group": r.get("group", ""),
            "rule": clean(r["rule"]), "wrong": clean(r["wrong"]),
            "right": clean(r["right"]), "weight": weight_of(r.get("full")),
        }
    markdown = rules_from_markdown()
    for rule_id, r in markdown.items():
        if rule_id not in out and r["rule"]:
            out[rule_id] = r
    return {i: r for i, r in out.items() if i in markdown}      # the rules of ../rules and no other (older app data holds rules that no longer exist)


def build_atlas():
    atlas = read_js("atlas.js")
    comps = [{k: c[k] for k in ("i", "n", "l", "g", "w", "f", "r") if k in c} for c in atlas["comps"]]
    atoms = [{k: a[k] for k in ("i", "n", "g", "w") if k in a} for a in atlas["atoms"]]
    templates = [{k: t[k] for k in ("i", "n", "w", "p", "l", "fn", "f", "sc") if k in t} for t in atlas["tpl"]]
    variants = {i: {"k": v["k"], "n": v["n"], "l": v.get("l", ""), "c": v.get("c", 0)} for i, v in atlas["vars"].items()}
    svgs = {t["i"]: t["svg"][0] for t in atlas["tpl"] if t.get("svg")}
    return {"comps": comps, "atoms": atoms, "tpl": templates, "vars": variants, "levels": atlas["levels"]}, svgs


def number(runs, unit):
    """One number from the digit runs of how a value is written: [4, 5, 1] with unit ':1' is 4.5; [1, 5] is 1.5; [14] is 14."""
    runs = list(runs)
    if unit == ":1" and len(runs) == 3:
        runs = runs[:2]
    if len(runs) == 1:
        return float(runs[0])
    if len(runs) == 2:
        return float("%d.%d" % tuple(runs))
    return None


def decode_value(v):
    """{"rel", "n", "unit", "what"}: n is (low, high) with None on an open side, or a list of numbers for oneOf."""
    runs, rel, unit = v["n"], v["op"], v["unit"]
    n = None
    if rel in ("range", "between"):
        n = [float(r) for r in runs] if len(runs) == 2 else \
            [number(runs[:2], unit), number(runs[2:], unit)] if len(runs) == 4 else [float(r) for r in runs[:2]]
        n = (n[0], n[1]) if len(n) >= 2 else None
    else:
        one = number(runs, unit)
        if one is not None:
            n = {"≥": (one, None), "≤": (None, one), "<": (None, one), "=": (one, one), "≈": (one, one)}.get(rel)
    if rel in ("oneOf", "never") or n is None:
        n = [float(r) for r in runs]
    return {"rel": {"≥": "atLeast", "≤": "atMost", "<": "under", "=": "exactly", "≈": "about", "range": "between"}.get(rel, rel), "n": n, "unit": unit}


def build_limits(rule_ids):
    """{rule id: {value id: {rel, n, unit}}} from the Lean source, the same reading as rulesvc."""
    sys.path.insert(0, str(REPO / "studio"))
    from rulesvc import read
    out = {}
    for rule_id in rule_ids:
        values = {v["id"]: decode_value(v) for v in read._values(str(REPO), rule_id)}
        if values:
            out[rule_id] = values
    return out


def main():
    OUT.mkdir(exist_ok=True)
    atlas, svgs = build_atlas()
    for name, data in (("rules.json", build_rules()), ("atlas.json", atlas), ("template_svg.json", svgs), ("limits.json", build_limits(sorted(build_rules())))):
        path = OUT / name
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(name, path.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
