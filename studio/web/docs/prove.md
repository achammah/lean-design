# Check and save a rule

A rule is saved only when the Lean proof passes on it. The proof checks that the draft is well formed, that its links exist and that no two numbers contradict. Nothing in the real source changes until a save passes.

## The draft

```json
{"id": null, "subject": "spacing-systems", "title": "Gaps in a list", "rule": "A list keeps a gap of {gapMin} between rows.",
 "test": "Measure the gap between two rows.", "wrong": "Rows touch.", "right": "Rows have air.", "weight": 2,
 "values": [{"id": "gapMin", "op": "≥", "n": [8], "unit": "px", "quantity": "gap", "scope": "any"}], "refs": []}
```

| Field | Meaning |
|---|---|
| `id` | `null` adds a rule and takes the next free id of the subject. An id edits that rule |
| `subject` | The rule file, for example `spacing-systems` |
| `title`, `rule`, `test`, `wrong`, `right` | The words of the rule |
| `weight` | 1, 2 or 3 |
| `values` | Every number of the rule, named, with a sign, the figures and a unit. Write `{gapMin}` where the number stands |
| `refs` | Ids of other rules this one links to |

A number is never plain digits in the words. A plain digit, or a number without a unit, fails the check.

## Check a draft

`POST /api/rules/check` runs the proof in a copy and saves nothing. It answers live events, one JSON object per line.

```bash
curl -s http://127.0.0.1:8620/api/rules/check -H "Content-Type: application/json" -d '{"id": null, "subject": "spacing-systems", "title": "Gaps in a list", "rule": "A list keeps a gap of {gapMin} between rows.", "test": "Measure the gap between two rows.", "wrong": "Rows touch.", "right": "Rows have air.", "weight": 2, "values": [{"id": "gapMin", "op": "≥", "n": [8], "unit": "px", "quantity": "gap", "scope": "any"}], "refs": []}'
```

```ndjson answer
{"step": "write", "state": "run", "text": "(demo) write", "with": []}
{"step": "write", "state": "pass", "text": "(demo) write skipped: the Lean proof is not available", "with": []}
{"step": "build", "state": "pass", "text": "(demo) build skipped: the Lean proof is not available", "with": []}
{"done": {"ok": true, "demo": true, "seconds": 0.0, "steps": ["..."], "conflicts": [], "log": "demo: no Lean proof was run"}}
```

The demo rules service skips the proof and says so in `text`. The real service writes the real step text.

## The five steps

| Step | What it checks |
|---|---|
| `write` | The draft can be written as source |
| `numbers` | Every number is a named value with a unit, and the rules compile |
| `references` | Every link points to a rule that exists |
| `contradictions` | No two numbers on the same thing disagree |
| `build` | The whole Lean proof passes |

A step shows `run`, then `pass` or `fail`. A failed step stops the check. The last line is `{"done": Proof}` with `ok`, `seconds`, `steps`, `conflicts` and `log`, the last 40 lines of Lean text.

## A contradiction

Two numbers contradict when they measure the same thing in an overlapping scope and say different things. The proof names the pair. This is the real shape from the Lean service.

```json
{"ok": false, "conflicts": [{"rule": "NAV-14", "with": "LAY-15", "why": "This says at most 1 columns; LAY-15 says at least 2 columns. Both set the tablet columns on any screen, so both cannot hold."}]}
```

Change one of the two numbers, or give one of them another `quantity` if they measure different things. Then check again.

## Save a rule

`POST /api/rules` adds a rule. `PUT /api/rules/<id>` changes one. Both run the same check, and write the Lean source only when it passes. The last line is the result.

```bash
curl -s -X PUT http://127.0.0.1:8620/api/rules/COPY-4 -H "Content-Type: application/json" -d '{"title": "Tone is a system axis; clarity beats cleverness"}'
```

```ndjson answer
{"done": {"saved": false, "demo": true, "proof": {"ok": true, "...": "..."}, "reason": "demo: the rules service is not installed, nothing was written", "...": "..."}}
```

With the real service, a pass answers `"saved": true`. Saving regenerates the rule files and leaves the commit to you.

## Time and Lean

The `build` step runs the whole Lean proof and takes minutes. The steps before it take seconds. Only one save runs at a time. Without Lean installed, check and save answer 503 with a plain sentence; reading rules still works.

## Over MCP

`check_rule` and `save_rule` take the draft as their argument. `save_rule` changes the rule base that every later assessment uses, so check first.

```mcp
check_rule
{"draft": {"id": null, "subject": "spacing-systems", "title": "Gaps in a list", "rule": "A list keeps a gap of {gapMin} between rows.", "test": "Measure the gap between two rows.", "wrong": "Rows touch.", "right": "Rows have air.", "weight": 2, "values": [{"id": "gapMin", "op": "≥", "n": [8], "unit": "px", "quantity": "gap", "scope": "any"}], "refs": []}}
```

```json answer
{"result": {"ok": true, "demo": true, "...": "..."}, "steps": ["..."]}
```
