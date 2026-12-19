# Check a rule while you write it

`POST /api/rules/draft` reads a rule sentence as you type it. It shows the limits in the sentence and the rules close to it. It proves the limits in Lean. The answer arrives line by line, so a screen can fill in as each line is known.

## Ask

Send `{"drafts": [...]}`. The first draft is the rule being written. Only its `rule` sentence is needed.

```bash
curl -s http://127.0.0.1:8620/api/rules/draft -H "Content-Type: application/json" -d '{"drafts": [{"rule": "Two touch targets are at least 16 px apart."}]}'
```

The demo service sends the five lines with empty lists. The real service fills them.

```ndjson answer
{"limits": []}
{"measures": []}
{"near": []}
{"lean": {"ok": true, "clashes": []}}
{"done": {"seconds": 0.0}}
```

## The five lines

| Line | Meaning |
|---|---|
| `limits` | The limits that code read from the sentence. Each has `id`, `op`, `n`, `unit`, `quantity`, `scope` and `at`, the place in the sentence |
| `measures` | The known quantity that each limit measures, and how sure the model is |
| `near` | The other rules that say the opposite, say the same or must change with this one. Each has `how` (`against`, `same` or `touches`) and `p` |
| `lean` | The proof, from the limits alone. `ok`, and the `clashes` with their `ways` out |
| `done` | The end, with the seconds it took |

The two kinds of line differ. `lean` is proof. `near` is a hint from the model, and `p` says how sure it is. The studio never mixes them.

## A clash and its ways out

A clash names the two rules and the two limits. Each way is a ready set of drafts you can send back.

| `key` | Meaning |
|---|---|
| `theirs` | Change the other rule |
| `mine` | Change this rule |
| `case` | Keep both, and give each its own case with a scope |

## Stop asking when the page moves on

A page that sends a new draft for each keystroke can leave the older request. When the request closes, the work for it stops at its next line. Only the newest request finishes.

## Several drafts in one check

`POST /api/rules/check`, `POST /api/rules` and `PUT /api/rules/<id>` take the same `{"drafts": [...]}`. All drafts are written in one copy, with one proof. All are written or none. The answer names every rule written.

```bash
curl -s http://127.0.0.1:8620/api/rules/check -H "Content-Type: application/json" -d '{"drafts": [{"id": null, "subject": "spacing-systems", "title": "Gaps in a list", "rule": "A list keeps a gap of {gapMin} between rows.", "test": "Measure the gap.", "wrong": "Rows touch.", "right": "Rows have air.", "weight": 2, "values": [{"id": "gapMin", "op": "≥", "n": [8], "unit": "px", "quantity": "gap", "scope": "any"}], "refs": []}]}'
```

```ndjson answer
{"step": "write", "state": "run", "...": "..."}
{"done": {"ok": true, "demo": true, "...": "..."}}
```

With a list on `POST /api/rules`, the first draft is a new rule. With a list on `PUT /api/rules/<id>`, the first draft changes that rule. The other drafts keep the ids you gave them.

## A saved rule is judged

The next reading judges a saved rule. A rule with no entry of its own is asked from its own words. The sentence of the rule is the question. `right` is the yes, and `wrong` is the no.

Next: [Check and save a rule](#/docs/prove).
