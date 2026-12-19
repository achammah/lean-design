# MCP tools

The studio serves eleven tools over streamable HTTP at `/mcp`, and over stdio with `python -m server.mcp`. To connect a client, see [Connect an agent](#/docs/connect).

Each tool answers in two forms: a short text for a client that reads text, and structured content, the full JSON. The examples below show the structured content. A tool that fails answers with `isError` and a plain sentence.

## assess_screen
Give exactly one of `image_base64`, `path` or `assessment_id`. `path` works only when the studio runs on your machine without a token.

- `image_base64`, `path` or `assessment_id`: the picture, as described above.
- `system`: the atomic system. Default `lean`.
- `with_picture`: `true` adds the picture with numbered frames as an image.
- `after`: the id of your last assessment. The result then shows the move.
- `page_width`: the page width in CSS pixels when you took the screenshot. The result records it.

The text part lists every improvement in order, then says what to do next. With `with_picture`, a second part holds the annotated picture. Its frame numbers are the `id` of `frames` in the result.
```mcp
assess_screen
{"image_base64": "<base64 of your screenshot>", "with_picture": true}
```
```json answer
{"id": "...", "score": 65.9, "demo": true, "tally": {"broken": 16, "partly": 35, "kept": 55, "not_visible": 134}, "improvements": [{"rank": 1, "level": "first", "...": "..."}, "..."], "...": "..."}
```

## get_assessment
Reads an assessment again, at no cost. Inputs: `assessment_id` and `with_picture`.
```mcp
get_assessment
{"assessment_id": "<id>"}
```
```json answer
{"score": 65.9, "...": "..."}
```

## list_assessments
Input: `limit`, 1 to 200, default 20.
```mcp
list_assessments
{"limit": 2}
```
```json answer
{"assessments": [{"score": 65.9, "screen": "Work list of records", "improvements": 40, "...": "..."}, "..."]}
```

## list_rules
Inputs: `subject` keeps one subject, `query` keeps cards that contain the text.
```mcp
list_rules
{"subject": "copy-and-language"}
```
```json answer
{"rules": [{"id": "COPY-1", "subject": "copy-and-language", "...": "..."}, "..."]}
```

## get_rule
Input: `rule_id`.
```mcp
get_rule
{"rule_id": "COPY-4"}
```
```json answer
{"id": "COPY-4", "weight": 2, "...": "..."}
```

## rule_examples
Inputs: `id`, `v` (`kept` or `broken`) and `limit`. It answers the totals and the examples. See [Examples of a rule](#/docs/examples).
```mcp
rule_examples
{"id": "COPY-4", "v": "broken", "limit": 3}
```
```json answer
{"kept": 0, "broken": 0, "items": []}
```

## check_rule
Input: `draft`, as on [Check and save a rule](#/docs/prove). The answer holds `result`, the proof, and `steps`, the events of the check.
```mcp
check_rule
{"draft": {"id": null, "subject": "spacing-systems", "title": "Gaps in a list", "rule": "A list keeps a gap of {gapMin} between rows.", "test": "Measure the gap.", "wrong": "Rows touch.", "right": "Rows have air.", "weight": 2, "values": [{"id": "gapMin", "op": "≥", "n": [8], "unit": "px", "quantity": "gap", "scope": "any"}], "refs": []}}
```
```json answer
{"result": {"ok": true, "demo": true, "...": "..."}, "steps": [{"step": "write", "state": "run", "...": "..."}, "..."]}
```

## save_rule
Input: `draft`. It changes the rules every later assessment uses. Call `check_rule` first.
```mcp
save_rule
{"draft": {"id": null, "subject": "spacing-systems", "title": "Gaps in a list", "rule": "A list keeps a gap of {gapMin} between rows.", "test": "Measure the gap.", "wrong": "Rows touch.", "right": "Rows have air.", "weight": 2, "values": [{"id": "gapMin", "op": "≥", "n": [8], "unit": "px", "quantity": "gap", "scope": "any"}], "refs": []}}
```
```json answer
{"result": {"saved": false, "demo": true, "...": "..."}, "steps": ["..."]}
```

## list_types
Inputs: `system` (default `lean`), `level`, `q`, `limit` (default 40) and `offset`. The drawings are left out to keep the answer short.
```mcp
list_types
{"system": "lean", "level": "atom", "q": "eyebrow", "limit": 1}
```
```json answer
{"total": 1, "types": [{"id": "eyebrow", "level": "atom", "name": "Eyebrow", "...": "..."}]}
```

## draw_layout
Inputs: `line` and `width`.
```mcp
draw_layout
{"line": "r(icon, c(title!, body), button)", "width": 320}
```
```json answer
{"svg": "<svg ..."}
```

## add_type
Inputs: `system`, `name`, `level`, `line`, and optionally `kind`, `note` and `extends`. The system must be your own: `lean` is read only.
```mcp
add_type
{"system": "acme-ui", "name": "Invoice card", "level": "molecule", "line": "c(r(title!, spacer, value), body)", "kind": "card"}
```
```json answer
{"id": "invoice-card", "system": "acme-ui", "level": "molecule", "name": "Invoice card", "count": 0, "...": "..."}
```
