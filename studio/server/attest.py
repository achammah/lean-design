"""GET /api/assessments/{id}/attest: what stands behind the score of one reading, in one answer.

Every figure is read from the tool's own data (the stored reading, the rules service, the Lean library, the picks of Tune).
A figure the tool does not hold is left out of the answer; nothing is made up."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from . import __version__, config, ports, service, taste

TALLY = ("kept", "broken", "partly", "unsure", "not_visible")


def _lean_dir() -> Path:
    import os
    root = os.environ.get("RULESVC_REPO") or str(config.STUDIO_DIR.parent)
    return Path(root) / "lean"


RECEIPT = "proof-receipt.json"
SOURCES = ("DesignRules/**/*.lean", "DesignRules.lean", "Main.lean", "lakefile.toml", "lake-manifest.json", "lean-toolchain")  # what `lake build` in lean/ reads, relative to lean/


def sources_hash(lean: Path) -> str:
    """SHA-256 over the Lean sources of the proof: one line per file, `<path relative to lean/>\0<sha256 of its bytes>`, sorted by path. The build folder .lake is not read."""
    files = sorted({p.relative_to(lean).as_posix(): p for pat in SOURCES for p in lean.glob(pat) if p.is_file() and ".lake" not in p.relative_to(lean).parts}.items())
    h = hashlib.sha256()
    for rel, p in files:
        h.update(rel.encode() + b"\0" + hashlib.sha256(p.read_bytes()).hexdigest().encode() + b"\n")
    return h.hexdigest()


def _receipt(lean: Path, n_rules: int) -> dict | None:
    """The receipt of a build made on a machine that has Lean: good only when its count is the listed count and the sources on disk hash to its hash."""
    try:
        r = json.loads((lean / RECEIPT).read_text())
        ok = isinstance(r, dict) and r.get("rules") == n_rules and isinstance(r.get("day"), str) and r.get("sha256") == sources_hash(lean)
    except (OSError, ValueError):
        return None
    return r if ok else None


def _proof(n_rules: int) -> dict:
    """{"proved": bool, "lean": "4.35.0" or None, "day": only for a receipt}. With Lean here, the proof counts as good when the rules service is the real one,
    the Lean library has been built, and the count in its theorem `rule_count` is the count of the rules the tool lists.
    With no Lean here, a receipt counts when its hash is the hash of the sources on disk and its count is the listed count."""
    out: dict = {"proved": False}
    lean = _lean_dir()
    try:
        tc = (lean / "lean-toolchain").read_text().strip()
        m = re.search(r"v?(\d+\.\d+\.\d+)", tc)
        if m:
            out["lean"] = m.group(1)
    except OSError:
        pass
    if not service.lean_available():
        r = _receipt(lean, n_rules)
        if r:
            out.update(proved=True, day=r["day"])
        return out
    if ports.status()["rules"] != "real" or not (lean / ".lake" / "build").is_dir():
        return out
    try:
        t = (lean / "DesignRules" / "Checks.lean").read_text()
    except OSError:
        return out
    m = re.search(r"theorem rule_count : allRules\.length = (\d+)", t)
    out["proved"] = bool(m) and int(m.group(1)) == n_rules
    return out


def _taste(pid: str | None) -> dict | None:
    """Whose taste the score follows, from how many picks, and how often it predicted picks it had not seen."""
    h = taste.house_state()
    if pid and taste.uses(pid):
        prof = taste.person_profile(pid)
        if prof is not None:
            ag = (prof.get("agreement") or {})
            out = {"whose": "yours", "picks": len(taste._decided(taste.person_picks(pid)))}
            if ag.get("mine") is not None and ag.get("n"):
                out["predicts"] = round(float(ag["mine"]), 3)
            return out
    out = {"whose": "studio", "picks": h["picks"]}
    ag = h.get("agreement") or {}
    if ag.get("mine") is not None and ag.get("n"):
        out["predicts"] = round(float(ag["mine"]), 3)
    return out


def attest(a: dict, pid: str | None) -> dict:
    tally = a.get("tally") if isinstance(a.get("tally"), dict) else {}
    checked = {k: int(tally[k]) for k in TALLY if isinstance(tally.get(k), (int, float))}
    out: dict = {"id": a.get("id")}
    if isinstance(a.get("page_cut"), str) and a["page_cut"].strip():
        out["page_cut"] = a["page_cut"].strip()  # a site page that was cut: the record's own sentence
    if checked:
        out["checked"] = {"judged": sum(v for k, v in checked.items() if k != "not_visible"), **checked}
    rules = service.rules_list()
    pr = _proof(len(rules))
    out["rule_set"] = {"count": len(rules), "proved": pr["proved"], **({"day": pr["day"]} if pr.get("day") else {}), **({"lean": pr["lean"]} if pr.get("lean") else {})}
    out["engine"] = {"version": __version__, "kind": ports.status()["engine"]}
    t = _taste(pid)
    if t:
        out["taste"] = t
    return out
