#!/usr/bin/env python3
"""Write lean/proof-receipt.json after a good proof build. Run it on a machine that has Lean:

    python3 studio/scripts/proof_receipt.py            # builds with `lake build` in lean/, then writes the receipt
    python3 studio/scripts/proof_receipt.py --timeout 900

The hosted copy has no Lean. It shows "proved by Lean on <day>" only when the receipt is there, its count is the count of the rules listed,
and the hash of the Lean sources on disk (server/attest.py sources_hash) is the hash in the receipt. Change a rule file and the words go until
this script runs again. The file holds: rules (the count of `theorem rule_count`), lean (version), day, sha256 and sources (what is hashed, relative to lean/)."""
from __future__ import annotations

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(STUDIO))
from server import attest  # noqa: E402  (the hash is defined once, in attest.py)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lean", default=str(STUDIO.parent / "lean"))
    ap.add_argument("--timeout", type=int, default=900, help="seconds for the build (default 15 minutes)")
    ap.add_argument("--no-build", action="store_true", help="test only: write the receipt without building")
    a = ap.parse_args()
    lean = Path(a.lean)
    if not a.no_build:
        try:
            r = subprocess.run(["lake", "build"], cwd=lean, capture_output=True, text=True, timeout=a.timeout)
        except FileNotFoundError:
            print("lake is not installed: no receipt written.")
            return 2
        except subprocess.TimeoutExpired:
            print(f"The build took more than {a.timeout} seconds: stopped, no receipt written.")
            return 3
        print((r.stdout + r.stderr)[-1500:])
        if r.returncode:
            print(f"lake build failed (exit {r.returncode}): no receipt written.")
            return 1
    m = re.search(r"theorem rule_count : allRules\.length = (\d+)", (lean / "DesignRules" / "Checks.lean").read_text())
    v = re.search(r"v?(\d+\.\d+\.\d+)", (lean / "lean-toolchain").read_text())
    if not m or not v:
        print("No rule_count theorem or no Lean version found: no receipt written.")
        return 4
    receipt = {"rules": int(m.group(1)), "lean": v.group(1), "day": datetime.date.today().isoformat(), "sha256": attest.sources_hash(lean), "sources": list(attest.SOURCES)}
    (lean / attest.RECEIPT).write_text(json.dumps(receipt, indent=1) + "\n")
    print("receipt:", json.dumps(receipt))
    return 0


if __name__ == "__main__":
    sys.exit(main())
