#!/bin/sh
# Test of the ops add-file and add-rule of tools/edit_rule.py, on a throwaway copy of the lean folder.
#   sh tools/test_add_ops.sh [work-folder]        (default work folder: a new temporary folder)
# The copy is made fresh in <work>/lean; the real folder is never written. The builds run under the memory guard.
# The .lake build folder of the copy is deleted at the end unless KEEP_LAKE=1.
set -u
SRC=$(cd "$(dirname "$0")/.." && pwd)
WORK=${1:-$(mktemp -d)}
GUARD=${GUARD:-}
COPY=$WORK/lean
fails=0
ok()   { echo "PASS: $1"; }
bad()  { echo "FAIL: $1"; fails=$((fails + 1)); }

rm -rf "$COPY" && mkdir -p "$WORK" && cp -R "$SRC" "$COPY" || { echo "FAIL: cannot copy"; exit 1; }
cd "$COPY" || exit 1

# ---------- the edits files
python3 -I - "$WORK" <<'PY'
import json, sys
w = sys.argv[1]
good_rule = lambda i, after, f, extra='': {"op": "add-rule", "file": f, "after": after, "id": i, "title": "A test rule " + i, "origin": "test-add-ops",
  "sections": [
    {"kind": "rule", "head": "Use {{val typoTypefaces 0 | ⟨0⟩–⟨1⟩}} typefaces, as {{ref TYPE-1}} says." + extra},
    {"kind": "grounding", "head": "Derived.", "lines": ["A bullet of grounding.", {"line": "plain", "text": "A plain line."}]},
    {"kind": "test", "head": "({{num marker | 1}}) Count the faces, a {{num example | 14px}} body."},
    {"kind": "wrong", "head": "Five faces."}, {"kind": "right", "head": "Two faces."},
    {"kind": "score", "lines": [[0, "0 — ✗:", "five faces"], [5, "5 — THRESHOLD:", "two faces"], [10, "10 — ✓", "two faces, with roles"]]},
    {"kind": "weight", "head": "med (2)."}]}
good = [
  {"op": "add-file", "file": "AddOpsTest", "md": "add-ops-test.md", "title": "Add Ops Test", "pillars": "1, 4", "origin": "test-add-ops"},
  good_rule("TYPE-9", "TYPE-8", "TypographySystems"),
  good_rule("ZTEST-1", None, "AddOpsTest"),
  {"op": "add-section", "rule": "CRAFT-11", "after": "test", "kind": "other", "label": "Style settings.", "head": "Open only when the record picks it.", "lines": [["plain", "A plain line of settings."], ["bullet", "A bullet, see {{ref TYPE-1}}."]], "origin": "test-add-ops"},
  {"op": "add-section", "rule": "TYPE-9", "after": "weight", "kind": "other", "label": "Last section.", "head": "", "lines": [["bullet", "Written after the last section."]], "origin": "test-add-ops"},
  {"op": "add-section", "rule": "ZTEST-1", "after": "rule", "kind": "other", "label": "Right after the rule.", "head": " Head only.", "origin": "test-add-ops"},
]
json.dump(good, open(w + "/good.json", "w"), ensure_ascii=False, indent=1)
base = good_rule("TYPE-9", "TYPE-8", "TypographySystems")
def mod(f):
    r = json.loads(json.dumps(base)); f(r); return r
def drop(kind):
    return lambda r: r.update(sections=[s for s in r["sections"] if s["kind"] != kind])
def sethead(kind, h):
    def f(r):
        for s in r["sections"]:
            if s["kind"] == kind: s["head"] = h
    return f
cases = [  # (name, op, text the refusal must hold)
  ("duplicate id", mod(lambda r: r.update(id="TYPE-8")), "exists already"),
  ("unknown after", mod(lambda r: r.update(after="TYPE-77")), "is no rule of"),
  ("after in another file", mod(lambda r: r.update(after="COLOR-1")), "is no rule of"),
  ("no after", mod(lambda r: r.update(after=None)), "\"after\" is needed"),
  ("kind outside KINDS", mod(lambda r: r["sections"].append({"kind": "banana", "head": "x"})), "is not one of"),
  ("loose digit in a rule head", mod(sethead("rule", "Use 14 typefaces.")), "loose number"),
  ("loose digit in a test", mod(sethead("test", "Count 3 faces.")), "loose number"),
  ("mark that does not close", mod(sethead("rule", "See {{ref TYPE-1.")), "does not close"),
  ("reference to a missing rule", mod(sethead("rule", "See {{ref NOPE-1}}.")), "does not exist"),
  ("missing grounding", mod(drop("grounding")), "exactly once"),
  ("missing weight", mod(drop("weight")), "exactly once"),
  ("score without 5", mod(lambda r: [s.update(lines=[[0, "0 — ✗:", "a"], [10, "10 — ✓", "b"]]) for s in r["sections"] if s["kind"] == "score"]), "rise from 0 to 10 and hold 5"),
  ("bad id shape", mod(lambda r: r.update(id="type9")), "WORD-NUMBER"),
  ("no origin", mod(lambda r: r.pop("origin")), "no origin"),
  ("section of an unknown rule", {"op": "add-section", "rule": "NOPE-1", "after": "test", "kind": "other", "label": "L.", "head": "x", "origin": "o"}, "does not exist"),
  ("section after an unknown kind", {"op": "add-section", "rule": "CRAFT-11", "after": "banana", "kind": "other", "label": "L.", "head": "x", "origin": "o"}, "is not a section kind"),
  ("section after a kind the rule lacks", {"op": "add-section", "rule": "TYPE-1", "after": "other", "kind": "other", "label": "L.", "head": "x", "origin": "o"}, "holds no section of kind other"),
  ("section of a kind outside KINDS", {"op": "add-section", "rule": "CRAFT-11", "after": "test", "kind": "banana", "label": "L.", "head": "x", "origin": "o"}, "is not one of"),
  ("section of a kind that must stand once", {"op": "add-section", "rule": "CRAFT-11", "after": "test", "kind": "weight", "head": "x", "origin": "o"}, "once is allowed"),
  ("second section of kind test", {"op": "add-section", "rule": "CRAFT-11", "after": "test", "kind": "test", "head": "x", "origin": "o"}, "once is allowed"),
  ("other section without a label", {"op": "add-section", "rule": "CRAFT-11", "after": "test", "kind": "other", "head": "x", "origin": "o"}, "needs a \"label\""),
  ("empty section", {"op": "add-section", "rule": "CRAFT-11", "after": "test", "kind": "other", "label": "L.", "head": "", "origin": "o"}, "neither"),
  ("add-file that exists", {"op": "add-file", "file": "TypographySystems", "md": "x.md", "title": "T", "pillars": "1", "origin": "o"}, "exists already"),
  ("add-file md name in use", {"op": "add-file", "file": "Fresh", "md": "typography-systems.md", "title": "T", "pillars": "1", "origin": "o"}, "is used by"),
  ("add-file without title", {"op": "add-file", "file": "Fresh", "md": "fresh.md", "pillars": "1", "origin": "o"}, "needs \"title\""),
]
json.dump([(n, t) for n, _, t in cases], open(w + "/cases.json", "w"), ensure_ascii=False)
for i, (n, op, t) in enumerate(cases): json.dump([op], open("%s/case%02d.json" % (w, i), "w"), ensure_ascii=False)
PY

# ---------- 1. malformed ops are refused, with a clear message, and nothing is written
before=$(find DesignRules -type f -exec cksum {} + | sort | cksum)
i=0
python3 -I -c "import json,sys; [print(n + '|' + t) for n, t in json.load(open(sys.argv[1]))]" "$WORK/cases.json" > "$WORK/cases.txt"
while IFS='|' read -r name want; do
  f=$(printf '%s/case%02d.json' "$WORK" $i); i=$((i + 1))
  out=$(python3 -I tools/edit_rule.py apply "$f" 2>&1); rc=$?
  echo "--- refused? $name: exit $rc"; echo "$out"
  if [ $rc -ne 0 ] && echo "$out" | grep -q "FAULT" && echo "$out" | grep -qF "$want"; then ok "refused: $name"; else bad "not refused as expected: $name (wanted: $want)"; fi
done < "$WORK/cases.txt"
after=$(find DesignRules -type f -exec cksum {} + | sort | cksum)
[ "$before" = "$after" ] && ok "refused ops wrote nothing" || bad "a refused op changed a file"

# ---------- 2. the good ops: check, then apply
python3 -I tools/edit_rule.py apply "$WORK/good.json" --check; rc=$?
[ $rc -eq 0 ] && ok "--check accepts add-file + 2 add-rule" || bad "--check refused the good ops (exit $rc)"
[ "$(find DesignRules -type f -exec cksum {} + | sort | cksum)" = "$before" ] && ok "--check wrote nothing" || bad "--check changed a file"
python3 -I tools/edit_rule.py apply "$WORK/good.json" > "$WORK/apply.out" 2>&1; rc=$?
cat "$WORK/apply.out"
[ $rc -eq 0 ] && ok "apply of add-file + 2 add-rule" || bad "apply failed (exit $rc)"
[ -f DesignRules/Lib/AddOpsTest.lean ] && ok "new file written" || bad "no AddOpsTest.lean"
grep -q "^import DesignRules.Lib.AddOpsTest" DesignRules/All.lean && grep -q "Lib.AddOpsTest.doc" DesignRules/All.lean && ok "new file imported and listed" || bad "All.lean does not list the new file"
grep -q -E "[| ]TYPE_9( |$)" DesignRules/Ids.lean && grep -q -E "[| ]ZTEST_1( |$)" DesignRules/Ids.lean && ok "ids in the constructor list" || bad "constructors missing"
grep -q '| .TYPE_9 => "TYPE-9"' DesignRules/Ids.lean && grep -q '| .ZTEST_1 => "ZTEST-1"' DesignRules/Ids.lean && ok "id strings in Ids.lean" || bad "id strings missing"
# a second apply of the same file is refused (the ids exist now)
python3 -I tools/edit_rule.py apply "$WORK/good.json" --check > "$WORK/again.out" 2>&1 && bad "apply twice was accepted" || ok "the same ops a second time are refused"
# the edit tool still reads the new rules
python3 -I tools/edit_rule.py show ZTEST-1 rule.head > "$WORK/show.out" 2>&1 && ok "show reads the new rule of the new file" || bad "show cannot read ZTEST-1"
cat "$WORK/show.out"

# ---------- 3. build: first as the tool left it (Checks.lean holds the old counts), then with the counts the tool printed
guard() { if [ -n "$GUARD" ]; then python3 -I "$GUARD" run 6000 900 -- sh -c "cd $COPY && $1"; else sh -c "cd $COPY && $1"; fi; }
guard "lake build > build1.out 2>&1"; rc1=$?
tail -5 build1.out
if [ $rc1 -ne 0 ] && grep -q "rule_count\|reference_count" build1.out; then ok "build 1 stops at the counts of Checks.lean, as the NOTE says (exit $rc1)"; else echo "INFO: build 1 exit $rc1 (expected a stop at the counts of Checks.lean)"; fi
n=$(sed -n 's/.*rule_count = \([0-9]*\) and reference_count = \([0-9]*\).*/\1/p' "$WORK/apply.out")
m=$(sed -n 's/.*rule_count = \([0-9]*\) and reference_count = \([0-9]*\).*/\2/p' "$WORK/apply.out")
echo "counts from the tool: rule_count $n reference_count $m"
python3 -I - "$WORK/apply.out" <<'PY'
import re, sys
t = open(sys.argv[1], encoding='utf-8').read()
names = re.search(r'unknown_label must list them, in file order\): (.*)', t).group(1).split(', ')
order = re.findall(r'\.([A-Z0-9_]+)', open('DesignRules/Ids.lean', encoding='utf-8').read().split('def RuleId.all')[1])
names.sort(key=order.index)
c = open('DesignRules/Checks.lean', encoding='utf-8').read()
c = re.sub(r'(theorem unknown_label : ids \(allRules.filter \(·.has .other\)\) = )\[[^\]]*\]', lambda m: m.group(1) + '[' + ', '.join('.' + n for n in names) + ']', c)
open('DesignRules/Checks.lean', 'w', encoding='utf-8').write(c); print('unknown_label list:', names)
PY
sed -i.bak -e "s/allRules.length = [0-9]*/allRules.length = $n/" -e "s/foldl (· + ·) 0) = [0-9]*/foldl (· + ·) 0) = $m/" DesignRules/Checks.lean
guard "lake build > build2.out 2>&1"; rc2=$?
tail -3 build2.out
[ $rc2 -eq 0 ] && ok "lake build passes with the counts the tool printed" || bad "lake build failed (exit $rc2)"

# ---------- 4. the generator writes the new rules into their markdown files
guard "lake env lean --run Main.lean generated > gen.out 2>&1"; rc3=$?
cat gen.out
[ $rc3 -eq 0 ] && ok "generator exit 0" || bad "generator exit $rc3"
grep -q "^### TYPE-9 — A test rule TYPE-9" generated/typography-systems.md && ok "TYPE-9 is in typography-systems.md after TYPE-8" || bad "TYPE-9 missing in typography-systems.md"
[ "$(grep -n '^### TYPE-8' generated/typography-systems.md | cut -d: -f1)" -lt "$(grep -n '^### TYPE-9' generated/typography-systems.md | cut -d: -f1)" ] && ok "TYPE-9 stands after TYPE-8" || bad "order of TYPE-8, TYPE-9"
grep -q "^### ZTEST-1 — A test rule ZTEST-1" generated/add-ops-test.md && ok "ZTEST-1 is in the new file add-ops-test.md" || bad "ZTEST-1 missing in add-ops-test.md"
grep -q "^Use 1–2 typefaces, as TYPE-1 says\|Use 1–2 typefaces, as TYPE-1 says" generated/add-ops-test.md && ok "the value citation and the reference are rendered" || bad "citation not rendered"
grep -q '^\*\*Style settings.\*\* Open only when the record picks it.$' generated/craft-and-aesthetics.md 2>/dev/null || true
f=$(grep -l '^### CRAFT-11 ' generated/*.md); echo "CRAFT-11 in $f"
sed -n "$(grep -n '^### CRAFT-11 ' "$f" | cut -d: -f1),+12p" "$f" | cut -c1-90
awk '/^### CRAFT-11 /{on=1} on&&/^\*\*Objective test/{t=NR} on&&/^\*\*Style settings\.\*\*/{s=NR; print "test line " t ", style line " s} on&&/^\*\*✗ WRONG/{exit}' "$f" > "$WORK/order.out"; cat "$WORK/order.out"
grep -q "style line" "$WORK/order.out" && ok "the new section of CRAFT-11 is printed with its label after the test" || bad "Style settings not printed after the test"
grep -q '^- A bullet, see TYPE-1\.$' "$f" && grep -q '^A plain line of settings\.$' "$f" && ok "its plain and bullet lines are printed" || bad "lines of the new section missing"
grep -q '^\*\*Last section\.\*\*$' generated/typography-systems.md && grep -q '^\*\*Right after the rule\.\*\* Head only\.$' generated/add-ops-test.md && ok "sections after the last section and after the first one are printed" || bad "other new sections missing"
head -4 generated/add-ops-test.md
sed -n "$(grep -n '^### TYPE-9' generated/typography-systems.md | cut -d: -f1),+14p" generated/typography-systems.md

# ---------- done
[ "${KEEP_LAKE:-0}" = 1 ] || rm -rf "$COPY/.lake"
echo "free disk (GB): $(df -g "$WORK" | awk 'NR==2 {print $4}')"
if [ $fails -eq 0 ]; then echo "RESULT: all tests passed"; exit 0; else echo "RESULT: $fails test(s) failed"; exit 1; fi
