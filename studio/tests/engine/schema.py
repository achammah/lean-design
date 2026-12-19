"""A plain check of an Assessment against studio/CONTRACT.md. Returns a list of problems, empty when it fits."""
from engine import data

VERDICTS = {"broken", "partly", "kept", "not_visible", "unsure"}
MARK_KEYS = {"bar", "clear", "order", "calm", "craft"}


def fact_problems(i):
    """A sure change names its parts, one evidence row for each with a value, a figure with its measure and its limit; a change of the whole
    screen has no group and no kind."""
    out = []
    figure = i.get("figure")
    if not i.get("parts"):
        out.append("change %s lists no part" % i["id"])
    if not figure or figure.get("now") is None or figure.get("want") is None:
        out.append("change %s has no figure with a measure and a limit" % i["id"])
    if not (i.get("done") or "").strip():
        out.append("change %s has no finish line (done)" % i["id"])
    ev = i.get("evidence") or []
    if len(ev) != len(i.get("parts") or []):
        out.append("change %s has %d evidence rows for %d parts" % (i["id"], len(ev), len(i.get("parts") or [])))
    if any(x.get("value") in (None, "") for x in ev):
        out.append("change %s has an evidence row with no value" % i["id"])
    from engine import consolidate
    rule_id = (i.get("rule") or {}).get("id", "")
    if any(not x.get("target") or x["target"].get("value") in (None, "") or not x["target"].get("kind") for x in ev):
        out.append("change %s has an evidence row with no target" % i["id"])
    if rule_id not in consolidate.FRAME_RULES and any(x.get("holder") for x in ev):
        out.append("change %s has a row that is a holder, and its rule is no frame rule" % i["id"])
    if i.get("ask", "").endswith(".crowd") and any(not x.get("cut") or len(x["cut"]) > 12 or not x.get("cut_rule") for x in ev):
        out.append("change %s: a crowded row has no list of the texts to take out (at most 12), or no rule" % i["id"])
    if i.get("ask", "") == "AFFORD-10.one" and any(not x["target"]["value"].startswith("no fill, 1 px line and label in #") for x in ev if x.get("target")):
        out.append("change %s: an outline target is not computed from the button" % i["id"])
    if i.get("ask", "").endswith(".crowd") and (i.get("group") or i.get("kind")):
        out.append("change %s speaks of the whole screen and has a group or kind" % i["id"])
    return out


def is_box(box):
    return isinstance(box, list) and len(box) == 4 and all(isinstance(v, (int, float)) for v in box) \
        and 0 <= box[0] <= box[2] <= 1 and 0 <= box[1] <= box[3] <= 1


def problems(a):
    out = []
    need = lambda cond, text: out.append(text) if not cond else None
    for key in ("id", "at", "size", "seconds", "cost", "system", "models", "screen", "frame", "arrangement", "device", "score",
                "marks", "tally", "frames", "improvements", "good", "verdicts"):
        need(key in a, "missing key %s" % key)
    if out:
        return out
    need(len(a["size"]) == 2, "size")
    need(a["score"] is None or 0 <= a["score"] <= 100, "score outside 0..100")
    need(set(a["models"]) == {"frames", "names", "writer"}, "models keys")
    need(a["device"] in ("desktop", "phone", "tablet", "other"), "device")
    for key in ("screen", "frame", "arrangement"):
        need(a[key] is None or set(a[key]) == {"id", "name", "p", "svg"}, "%s object" % key)
    for key in ("screen", "frame", "arrangement"):
        need(a[key] is None or isinstance(a[key].get("svg"), str), "%s svg" % key)
    need(set(a["marks"]) <= MARK_KEYS and all({"v", "of", "word", "label"} <= set(m) for m in a["marks"].values()), "marks")
    need({"broken", "partly", "kept", "not_visible"} <= set(a["tally"]), "tally keys")
    need(sum(a["tally"].values()) == len(a["verdicts"]), "tally does not add up to the verdicts")

    ids = [f["id"] for f in a["frames"]]
    need(len(set(ids)) == len(ids), "frame ids repeat")
    imp_ids = {i["id"] for i in a["improvements"]}
    need(len(imp_ids) == len(a["improvements"]), "improvement ids repeat")
    for f in a["frames"]:
        need({"id", "kind", "name", "level", "box", "p", "found", "layout", "layout_name", "set", "parent", "atoms", "improvements", "svg"} <= set(f), "frame keys %s" % f["id"])
        need(is_box(f["box"]) and 0 <= f["p"] <= 1, "frame box or p %s" % f["id"])
        need(f["level"] in ("atom", "molecule", "organism", "template", "page"), "frame level %s" % f["level"])
        need(f["parent"] is None or f["parent"] in ids, "frame parent %s" % f["id"])
        need(all(i in imp_ids for i in f["improvements"]), "frame points to an unknown improvement")
        for atom in f["atoms"]:
            need({"kind", "text", "box", "p"} <= set(atom) and is_box(atom["box"]), "atom of frame %s" % f["id"])
    for i in a["improvements"]:
        for text in fact_problems(i):
            need(False, text)
        need({"id", "rank", "level", "title", "seen", "change", "gain", "points", "rules", "where", "frames", "from", "p"} <= set(i), "improvement keys")
        need(i["level"] in ("first", "then", "detail") and i["from"] in ("measured", "judged", "written"), "improvement level or from")
        need(i["title"].strip() and i["change"].strip() and i["gain"].strip() and i["seen"].strip(), "improvement %s has an empty text" % i["id"])
        need(len(i["rules"]) >= 1 and all(r in a["verdicts"] for r in i["rules"]), "improvement %s names no known rule" % i["id"])
        need(all(is_box(b) for b in i["where"]) and i["where"], "improvement %s has no place" % i["id"])
        need(all(f in ids for f in i["frames"]), "improvement %s names an unknown frame" % i["id"])
        for rule_id in i["rules"]:
            need(a["verdicts"][rule_id]["v"] in ("broken", "partly"), "improvement %s names the rule %s that is not broken" % (i["id"], rule_id))
    seen_rules = [r for i in a["improvements"] for r in i["rules"]]
    for i in a["improvements"]:                          # the new shape of a change
        need({"name", "now", "do", "done", "why", "rule", "also", "ask", "figure", "at"} <= set(i), "change %s lacks a field" % i["id"])
        need(i["rule"]["id"] == i["rules"][0] and i["also"] == i["rules"][1:], "rule and also of change %s" % i["id"])
        need(i["title"] == i["name"] and i["seen"] == i["now"], "title and seen of change %s" % i["id"])
        need("…" not in (i["title"] + i["seen"] + i["change"]), "change %s is cut with an ellipsis" % i["id"])
    if a["score"] is not None:
        # the points of the sure changes, of the possible changes, and of the rules that cost the score and have no change at all: 100 - score
        from engine import data, score as scoring
        weights = {r: v["weight"] for r, v in data.rules().items()}
        view = {r: {"v": v["v"], "p": v["p"]} for r, v in a["verdicts"].items()}
        named = {r for i in a["improvements"] + a.get("possible", []) for r in i["rules"]}
        total = sum(i["points"] for i in a["improvements"] + a.get("possible", [])) \
            + scoring.points(view, weights, [r for r in view if r not in named])
        need(abs(a["score"] + total - 100) <= 1.0, "score %s + points %.1f is not 100" % (a["score"], total))
    need([i["rank"] for i in a["improvements"]] == list(range(1, len(a["improvements"]) + 1)), "ranks are not 1..n in order")
    for rule_id, v in a["verdicts"].items():
        need(rule_id in data.rules() and v["v"] in VERDICTS and 0 <= v["p"] <= 1, "verdict %s" % rule_id)
        if v["v"] in ("broken", "partly"):      # exhaustive, one direction
            need(v["improvement"] in imp_ids and rule_id in next(i for i in a["improvements"] if i["id"] == v["improvement"])["rules"],
                 "the rule %s is %s and has no improvement" % (rule_id, v["v"]))
    kept = [v for v in a["verdicts"].values() if v["v"] == "kept"]
    need(all(v["seen"].strip() and isinstance(v["where"], list) for v in kept), "a kept verdict has no seen")
    real = [v for v in kept if not v["seen"].startswith("Nothing on this screen")]
    need(len(real) >= 10 or len(kept) < 10, "only %d strengths in words" % len(real))
    need(3 <= len(a["good"]) <= 5 or len(kept) < 10, "good has %d strengths" % len(a["good"]))
    named = {r for i in a["improvements"] for r in i["rules"]}   # the other direction
    need(all(a["verdicts"][r]["v"] in ("broken", "partly") for r in named), "an improvement names a rule that is fine")
    need(all(is_box(b) for g in a["good"] for b in g["where"]) and all(g["rules"] for g in a["good"]), "good points")
    return out
