# Read the rules

The Lean source in the repository is the only truth for the rules. The studio reads the rules from it. Reading needs no Lean installed.

## List the rules

```bash
curl -s http://127.0.0.1:8620/api/rules
```

The answer has a short card for each rule, and the subjects the rules are grouped in.

```json answer
{"rules": [{"id": "A11Y-1", "title": "Name, role and state", "subject": "accessibility-and-semantics", "subject_name": "Accessibility and Semantics", "weight": 3,
            "say": "Every control and field shows a name that people can read.", "...": "..."}, "..."],
 "subjects": [{"id": "accessibility-and-semantics", "name": "Accessibility and Semantics", "count": 8}, "..."]}
```

A card has:

- `id`: the subject prefix and a number, for example `COPY-4`.
- `weight`: 1, 2 or 3. A heavier rule moves the score more.
- `sentence`: the rule in one sentence.
- `say`: the one plain sentence of the rule, for a person who builds screens. Show it in place of the title.
- `test`, `wrong`, `right`: how to check it and one example of each outcome.
- `has_animation`: `true` when the screens have a short animation for it.

## Read one rule in full

```bash
curl -s http://127.0.0.1:8620/api/rules/COPY-4
```

```json answer
{"id": "COPY-4", "title": "Tone is a system axis; clarity beats cleverness", "subject": "copy-and-language", "weight": 2,
 "sentence": "Copy register (formal vs casual) is a personality axis applied consistently everywhere;", "has_animation": true,
 "rule": "...", "grounding": "...", "test": "...", "wrong": "...", "right": "...", "crop": "...", "score": "...", "full": "...", "source": "..."}
```

The full answer adds the whole text:

| Field | Meaning |
|---|---|
| `rule` | The rule in full |
| `grounding` | The sources and the reason behind it |
| `test` | The objective test, step by step |
| `crop` | The reference picture it comes from |
| `score` | The ladder that turns a screen into a grade |
| `full` | All of it as one Markdown text |
| `source` | The sentences of the rule with their marks, as the Lean file holds them. A draft that edits a sentence starts from this |

A rule that does not exist gets a 404 and a sentence that names the id.

## Over MCP

The tools `list_rules` and `get_rule` do the same. `list_rules` also takes `subject` and `query` to narrow the list.

```mcp
list_rules
{"subject": "copy-and-language", "query": "tone"}
```

```json answer
{"rules": [{"id": "COPY-4", "title": "Tone is a system axis; clarity beats cleverness", "...": "..."}]}
```

## Next

To change a rule or add one, see [Check and save a rule](#/docs/prove).
