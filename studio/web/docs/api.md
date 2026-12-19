# HTTP API
Every route answers JSON unless the table says otherwise. Errors are `{"error": "..."}`: see [Errors](#/docs/errors). With a token, every `/api` call needs the header: see [Access](#/docs/access).
| Method | Path | Parameters | Answer and example |
|---|---|---|---|
| POST | `/api/assess` | a picture, `stream`, `after`, `system`, `writer`, `page_width` | an assessment, or live events. [Send a screen](#/docs/assess) |
| POST | `/api/assess/site` | `address`, `stream` | an assessment of the whole page of a public site, or live events. [Score a site](#/docs/site) |
| GET | `/api/assessments` | `limit`, `offset` | `{"assessments": [...]}`, newest first. [Quickstart](#/docs/quickstart) |
| GET | `/api/assessments/{aid}` | | one assessment. [The result](#/docs/result) |
| GET | `/api/assessments/{aid}/attest` | | what stands behind the score: the counts of the rules judged, the rule set with its Lean proof, the engine and the taste. [The result](#/docs/result) |
| GET | `/api/assessments/{aid}/picture.jpg` | | the stored picture, JPEG, at most 2000 wide |
| GET | `/api/assessments/{aid}/small.jpg` | | the 720 pixel copy, JPEG |
| GET | `/api/assessments/{aid}/annotated.jpg` | | the picture with each frame boxed and numbered, JPEG |
| DELETE | `/api/assessments/{aid}` | | `{"deleted": id}` |
| POST | `/api/assessments/{aid}/ignore` | `improvement`, `on` | the assessment. [Follow](#/docs/follow) |
| GET | `/api/assessments/{aid}/corrections` |  | the corrections of the calling person on this reading, with the tool's score, the person's score and `tuned`, the rules they tune. [Correct](#/docs/correct) |
| POST | `/api/assessments/{aid}/corrections/faults` | `boxes`, `words`, `rules` | the new fault with its price in points. [Correct](#/docs/correct) |
| DELETE | `/api/assessments/{aid}/corrections/faults/{fid}` |  | `{"removed": id, ...}`. [Correct](#/docs/correct) |
| PUT | `/api/assessments/{aid}/corrections/verdicts/{change}` | `verdict` | the change and its verdict. `null` clears it. [Correct](#/docs/correct) |
| PUT | `/api/assessments/{aid}/corrections/score` | `score`, `why` | `{"typed", "why"}`: a score from 0 to 100 or `null`, and words up to 1,000 characters. [Correct](#/docs/correct) |
| GET | `/api/feedback` | | `{"feedback": [...]}`, one line for each reading and person who corrected something, for the review of the engine. [Correct](#/docs/correct) |
| POST | `/api/assessments/{aid}/corrections/propose` | `boxes`, `words` | `{"rules": [{"id", "why"}], "note"?}`: up to 5 rules the model proposes for a fault, each with a sentence. [Correct](#/docs/correct) |
| POST | `/api/assessments/{aid}/corrections/price` | `rules` | the points each rule of a fault would cost at its weight. [Correct](#/docs/correct) |
| GET | `/api/rules` | | `{"rules", "subjects"}`. [Read the rules](#/docs/rules) |
| GET | `/api/rules/variables` | | `{"variables": [...]}`, every figure a rule can name, for typing a rule |
| GET | `/api/rules/{rid}` | | one rule in full |
| GET | `/api/rules/{rid}/examples` | `v`, `limit`, `offset` | `{"kept", "broken", "items"}`. [Examples](#/docs/examples) |
| GET | `/api/rules/{rid}/examples/whatif` | `value`, `n`, `limit` | what the library shows if one figure of the rule changes to `n`. [Examples](#/docs/examples) |
| GET | `/api/examples/{eid}.jpg` | | the picture of an example the index holds. The browser may keep it for a day |
| GET | `/api/examples/walk` | | `{"items": [...]}`, the library screens of the first page |
| GET | `/api/examples/{eid}` | | the whole assessment of one library screen, read only |
| POST | `/api/rules/draft` | `drafts` | live lines. [Live check](#/docs/live-check) |
| POST | `/api/rules/check` | a draft | live events, last line `done`. [Check and save](#/docs/prove) |
| POST | `/api/rules` | a draft | live events. Adds a rule if the proof passes |
| PUT | `/api/rules/{rid}` | a draft | live events. Changes a rule if the proof passes |
| DELETE | `/api/rules/{rid}` | | signed in only: removes your copy of the rule ("Use the studio's rule"); `{"deleted": id}` |
| GET | `/api/layouts/{tid}/screens` | `limit`, `offset` | the library screens that use a layout type |
| GET | `/api/layouts/pictures/{pid}.jpg` | | a library picture of a layout screen. The browser may keep it for a day |
| GET | `/api/systems` | | `{"systems": [...]}`. [Systems](#/docs/systems) |
| POST | `/api/systems` | `name`, `slug`, `extends` | the new system |
| GET | `/api/systems/{slug}` | | the system with its levels and counts |
| GET | `/api/systems/{slug}/types` | `level`, `q`, `offset`, `limit` | `{"total", "types"}`. [Types](#/docs/types) |
| POST | `/api/systems/{slug}/types` | a type | the new type |
| PUT | `/api/systems/{slug}/types/{tid}` | fields to change | the type |
| DELETE | `/api/systems/{slug}/types/{tid}` | | `{"deleted": id}` |
| POST | `/api/layout/draw` | `line`, `width` | `{"svg"}` or `{"error"}`. [The layout line](#/docs/line) |
| GET | `/api/layout/draw.svg` | `line`, `width` | the drawing as `image/svg+xml` |
| POST | `/api/layout/read` | a picture, `level` | `{"line", "kind", "name", "p"}`. [Read a line](#/docs/read) |
| GET | `/api/key` | | `{"own", "studio", "since"}`. [Your key](#/docs/key) |
| PUT | `/api/key` | `key` | the same, after the model accepts the key |
| DELETE | `/api/key` | | the same, with no own key |
| GET | `/api/account` | | `{"account"}`: `id`, `email`, `name`, or null. [Accounts](#/docs/account) |
| POST | `/api/account/sign-up` | `name`, `email`, `password` | `{"account"}` and the cookie `studio_account` |
| POST | `/api/account/sign-in` | `email`, `password` | `{"account"}` and the cookie `studio_account` |
| POST | `/api/account/sign-out` | | `{"account": null}` and the cookie is removed |
| GET | `/api/teams` |  | `{"teams", "active", "lost"}`: your teams with role and members. [Teams](#/docs/teams) |
| POST | `/api/teams` | `name` | `{"team"}`, you are its owner |
| GET | `/api/teams/{tid}` |  | name, members and, for the owner, the open invites |
| POST | `/api/teams/{tid}/invites` |  | `{"link", "ends"}`, owner only |
| DELETE | `/api/teams/{tid}/invites/{token}` |  | `{"deleted": true}`, owner only |
| POST | `/api/teams/join` | `token` | `{"team"}`, you are a member |
| DELETE | `/api/teams/{tid}/members/{user_id}` |  | `{"deleted"}`: the owner removes a member, a member leaves |
| DELETE | `/api/teams/{tid}` |  | `{"deleted"}`, owner only |
| PUT | `/api/teams/active` | `id` or null | `{"active"}` and the cookie `studio_team` |
| POST | `/api/account/tokens` | `name` | `{"token", "id", "name", "day"}`, the token shown once. [Connect](#/docs/connect) |
| GET | `/api/account/tokens` | | `{"tokens": [{"id", "name", "day", "last"}], "help"}`, never the token |
| DELETE | `/api/account/tokens/{tid}` | | `{"removed": id}` |
| GET | `/api/credits` | | `{"balance", "payments", "events", "packs"}`, signed in only. [Credits](#/docs/credits) |
| POST | `/api/credits/checkout` | `pack` | `{"url"}`, the Stripe page to pay on |
| POST | `/api/credits/confirm` | `session` | the same as GET, after the paid session is checked |
| GET | `/api/health` | | versions and what is off. Open, even with a token |
| GET | `/api/settings` | | `names_model`, `writer`, `system` |
| PUT | `/api/settings` | the same fields | the settings |
| POST | `/api/session` | `token` | `{"ok", "locked"}` and a cookie |
| GET | `/api/session` | | `{"ok", "locked"}` when you are in |
| DELETE | `/api/session` | | `{"ok": true}` and the cookie is removed |
| GET | `/api/log` | `after` | `{"n", "calls"}`, the last 50 calls of programs |
| GET | `/scenes/index.json` | | the names of the rule animations |
| GET | `/llms.txt` | | an index of these pages, as text |
| GET | `/docs/{pid}.md` | | one page, as plain text |
The routes `/mcp`, `/api/docs` and `/api/openapi.json` are described in [MCP tools](#/docs/mcp). The second is a generated reference for every route; the third is its source.
## Score a site
Send the address of a public site; the studio takes the picture of its whole page and reads it. An address that is no public web address answers one plain sentence and starts no reading. [Score a site](#/docs/site)
```bash
curl -s http://127.0.0.1:8620/api/assess/site -H 'Content-Type: application/json' -d '{"address": "http://localhost:8620"}'
```

```json answer
{"error": "This is not a public web address."}
```

## Pictures and other calls
```bash
curl -s http://127.0.0.1:8620/api/assess -F file=@screen.png
curl -s -o picture.jpg -w "%{http_code} %{content_type}\n" http://127.0.0.1:8620/api/assessments/<id>/picture.jpg
curl -s -o small.jpg -w "%{http_code} %{content_type}\n" http://127.0.0.1:8620/api/assessments/<id>/small.jpg
curl -s -o annotated.jpg -w "%{http_code} %{content_type}\n" http://127.0.0.1:8620/api/assessments/<id>/annotated.jpg
curl -s http://127.0.0.1:8620/scenes/index.json
curl -s http://127.0.0.1:8620/llms.txt
curl -s http://127.0.0.1:8620/docs/start.md
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8620/api/rules/variables
curl -s -o /dev/null -w "%{http_code}\n" -X DELETE http://127.0.0.1:8620/api/rules/A11Y-1
curl -s -o /dev/null -w "%{http_code}\n" "http://127.0.0.1:8620/api/layouts/stat/screens?limit=1"
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8620/api/layouts/pictures/none.jpg
```

## The log of calls
The log shows what agents and programs asked. A call from the screens is not in it, nor is any picture or text.
```bash
curl -s http://127.0.0.1:8620/api/log
```

```json answer
{"n": 1, "calls": [{"n": 1, "at": "2026-12-17 13:50:17", "who": "api", "call": "...", "what": "...", "ms": 12}, "..."]}
```

`who` is `api` or `mcp`. `what` is the id the call was about. Send `after=<n>` to get only newer calls.
## Add a rule
A new rule goes through the same proof as a change.
```bash
curl -s http://127.0.0.1:8620/api/rules -H "Content-Type: application/json" -d '{"subject": "spacing-systems", "title": "Gaps in a list", "rule": "A list keeps a gap of {gapMin} between rows.", "test": "Measure the gap.", "wrong": "Rows touch.", "right": "Rows have air.", "weight": 2, "values": [{"id": "gapMin", "op": "≥", "n": [8], "unit": "px", "quantity": "gap", "scope": "any"}], "refs": []}'
```

```ndjson answer
{"done": {"saved": false, "demo": true, "...": "..."}}
```

The routes of the share on X (`/api/assessments/{aid}/share`, `/s/<token>`) are on [Score a site](#/docs/site).
```bash
curl -s -X DELETE http://127.0.0.1:8620/api/assessments/<id>
```
