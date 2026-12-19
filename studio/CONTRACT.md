# The contract between the pieces

```
studio/
  engine/    package `engine`
  rulesvc/   package `rulesvc`
  server/    FastAPI app `server.app:app`: /api, /mcp, and web/ as static files
  web/       index.html, app.js, style.css (no build step, no framework)
  data/      written at run time, never in git: assessments/<id>/, systems/<slug>.json, rules-drafts/
  models/    never in git: frames.onnx + frames.json ({"imgsz":1024,"names":{"0":"side-nav",...}})
```
Python 3.12. Every box is `[x0,y0,x1,y1]` as shares of the picture (0 to 1, 4 decimals). Every path comes from `STUDIO_HOME` (default: the studio folder), never from /Users. Keys come from the environment first (`GEMINI_API_KEY`), then from `gemini.key` in `~/.lean-design` (the folder `LEAN_KEYS_DIR` names, when set); a key is never printed, logged or returned.

## engine
`engine.assess(image: PIL.Image, emit=lambda event: None, *, system: str = "lean", writer: str | None = None) -> dict` returns one Assessment. `emit` is called at once for each thing found, with the events the present `read2.read` sends (`size, edges, words, layout, part, name, atoms, rules, finding`) so the screen can show the reading live.
`engine.frames(image, emit) -> [{"kind","box","p"}]` the YOLO finder alone. `engine.draw(line: str, width=320) -> str` the SVG of one arrangement line. `engine.read_layout(image, level) -> {"line","kind","name","p"}` proposes the line of a new type from a picture.

Assessment:
```
{ "id": "1217-115501-a3f9", "at": "2026-12-17 11:55", "size": [2000,1230], "seconds": 9.8, "cost": 0.035, "system": "lean",
  "models": {"frames": "yolo26m", "names": "gemini-decision-2", "writer": null},
  "screen": {"id":"p-records","name":"Work list of records","p":0.56}, "frame": {...}, "arrangement": {...}, "device": "desktop",
  "score": 71,                                  # 0 to 100: share of the weight of the rules that apply and are kept; formula in engine/score.py and in its docstring
  "marks": {"bar":{"v":2.4,"of":3,"word":"close","label":"Against the best of its category"}, "clear":{...}, "order":{...}, "calm":{...}, "craft":{...}},
  "tally": {"broken":23,"partly":9,"kept":121,"not_visible":104},
  "frames": [{"id":0,"kind":"top-bar","name":"Top bar","level":"organism","box":[...],"p":0.93,"found":0.88,"layout":"top-bar--logo-left-tabs-avatar-right","layout_name":"Logo at the left, tabs, avatar at the right","set":null,"parent":null,"atoms":[{"kind":"tab","text":"Invoices","box":[...],"p":0.96}],"improvements":[3,7]}],
  "improvements": [{"id":3,"rank":1,"level":"first|then|detail","title":"Five cards have the same name","seen":"...","change":"...","gain":"...","rules":["COMP-2"],"where":[[...]],"frames":[4,5],"from":"measured|judged|written","p":0.91}],
  "good": [{"title":"...","seen":"...","rules":["..."],"where":[[...]]}],
  "verdicts": {"COMP-2":{"v":"broken|partly|kept|not_visible|unsure","p":0.93,"seen":"...","where":[[...]],"improvement":3}} }
```
EXHAUSTIVE is a hard rule: every verdict `broken` or `partly` names an improvement, and every improvement names at least one rule. A test asserts both directions.

## rulesvc (the Lean source is the only truth)
`list_rules() -> [RuleCard]`, `get_rule(id) -> Rule`, `subjects()`.
`check(draft: dict, emit) -> Proof` writes the draft into a COPY of lean/, runs the proof build there, and reports each step as it happens: `{"step":"write|numbers|references|contradictions|build","state":"run|pass|fail","text":"...","with":["NAV-12"]}`. Nothing in the real source changes.
`save(draft, emit) -> {"saved":bool,"proof":Proof,"rule":Rule}` runs the same check, and only on a pass writes the real Lean source, regenerates rules/*.md and app/data, and commits nothing.
Draft: `{"id":"SPACE-3"|null,"subject":"spacing-systems","title","rule","test","wrong","right","weight":1|2|3,"values":[{"id","op":"≥|≤|=|range","n":[..],"unit"}],"refs":["COLOR-3"]}`; `id: null` adds a rule and takes the next free id of the subject.
Proof: `{"ok":bool,"seconds":float,"steps":[...],"conflicts":[{"rule":"SPACE-3","with":"SPACE-6","why":"24 px and 32 px for the same gap in the same case"}],"log":"last 40 lines"}`.
Every read works with no Lean installed (it reads the generated data); only check and save need `lake`.

## server
| Route | Does |
|---|---|
| `POST /api/assess` | a picture as multipart `file`, raw body, or JSON `{"image_base64"}` or `{"path"}` (path: local mode only). `?stream=1` answers NDJSON events, last line `{"done": Assessment}` |
| `GET /api/assessments` · `GET /api/assessments/{id}` · `GET /api/assessments/{id}/picture.jpg` · `/small.jpg` · `DELETE` | the history, newest first |
| `GET /api/rules` · `GET /api/rules/{id}` · `POST /api/rules/check` (NDJSON) · `POST /api/rules` · `PUT /api/rules/{id}` (NDJSON, last line the result) | the rules, through the proof |
| `GET /api/systems` · `POST /api/systems` · `GET /api/systems/{s}/types?level=` · `POST/PUT/DELETE /api/systems/{s}/types[/{id}]` | atomic systems: `lean` is the built-in one, read-only; a person's system extends it or stands alone |
| `POST /api/layout/draw` `{"line"}` → `{"svg"}` or `{"error"}` · `POST /api/layout/read` (a picture) | the drawing of a line, and a line from a picture |
| `GET /api/health` · `GET /api/settings` · `PUT /api/settings` | versions, which models answer, if Lean is installed |
| `/mcp` (streamable HTTP) and `python -m server.mcp` (stdio) | tools `assess_screen`, `get_assessment`, `list_assessments`, `list_rules`, `get_rule`, `check_rule`, `save_rule`, `list_types`, `draw_layout`, `add_type` |

Type: `{"id":"record-row","system":"acme","level":"atom|molecule|organism|template|page","name":"Record row","kind":"list-item","line":"r(icon, c(title!, body), spacer, button)","note":"...","picture":null,"extends":"list-item"}`. A type of the chosen system joins the naming question of the next assessment.
With `LEAN_TOKEN` set, every /api and /mcp call needs `Authorization: Bearer <token>`; without it the server binds 127.0.0.1 only and refuses a foreign Origin or Host.

## Additions for the screens
1. Each improvement carries `"points"`: what the score gains when this alone is fixed (float, 1 decimal). The formula is linear and every broken or partly kept rule belongs to exactly ONE improvement, so `score + sum(points) = 100` (within 0.5). Improvements are ranked by level, then by points. A test asserts the sum.
2. `GET /api/systems/{s}/types` answers each type with `"svg"` (the drawing of its line) and `"count"` (how many real screens hold it, 0 for a person's own type). The list may be long (1,786 for `lean`): `?level=&q=&offset=&limit=` and `{"total":n,"types":[...]}`; levels with their counts at `GET /api/systems/{s}`.
3. The server mounts the rule animations: `/scenes/<group>.js|css` from `app/scenes/` of the repo (Docker: copied into the image). Nothing is copied into web/.
4. `POST /api/assessments/{id}/ignore {"improvement":3,"on":true}` sets a remark aside: it stays in the result with `"ignored": true`, its points go back to the score, and MCP says so too.
5. An assessment may name the one it follows: `?after=<id>` on assess; the result then carries `"after": {"id","score"}` so the screen and the agent see the move.
6. Each frame, and `screen`, `frame` and `arrangement`, carry `"svg"` (the drawing of their layout, "" when none) and `frames[].level` is one of the five atomic levels, so the screens need no second call.
7. `GET /scenes/index.json` answers the list of group names in app/scenes (`["accessibility", ...]`); the screens load `/scenes/<name>.js` and `.css` from it.
8. With `LEAN_TOKEN` set, `POST /api/session {"token"}` sets an HttpOnly, SameSite=Strict cookie that counts as the Bearer header (pictures in the page cannot send a header). A wrong token answers 401. `GET /api/health` stays open and says `"locked": true`.
9. `GET /api/log?after=<n>` answers the last 50 calls of agents and programs: `{"n","at","who":"mcp|api","call":"assess_screen","what":"1217-...","ms"}`; calls from the screens themselves are not in it. No key, no picture and no text of a picture is in the log.
10. A rule card (`list_rules`) also carries `rule` (the first two sentences of the rule at most), `limit` (its THRESHOLD, as rules/DIGEST.md prints it) and `refs`; the deep dive shows the limit of every rule that a screen breaks. The plain sentence of a rule is the `sentence` of its scene in app/scenes; the screens read it there.
11. Every verdict `kept` carries `seen` (one sentence on what keeps it, on THIS screen) and its `where` when it has a place, because the strengths stand beside the changes. Fewer than 10 strengths on a full screen is a fault.

## Additions: own key, examples on each rule, a rule checked while it is written

### A. Each person's own Gemini key
- Order for one call: header `X-Gemini-Key`, then the key this person saved, then `GEMINI_API_KEY`, then the key file. `engine.paths.gemini_key()` reads a context variable `engine.paths.PERSON_KEY` first; the server sets it for the one call and carries it into the thread of the reading.
- `GET /api/key` -> `{"own":bool,"studio":bool,"since":"2026-12-17"|null}`. `PUT /api/key {"key"}` tries the key with the smallest decision request, saves it only when the model answers, else 400 with a plain sentence. `DELETE /api/key` removes it. No answer, log, error text or file name ever holds a key or a part of it.
- Kept in `data/keys/`, folder 0700, file 0600. No token (own machine): one file. With `LEAN_TOKEN`: one file for each browser, named by the SHA-256 of a random cookie `lean_person` (HttpOnly, SameSite=Strict, Secure over https); the cookie value is never written down. A program or an agent on a shared server sends the header; MCP reads the same header.
- With neither key, a reading answers 402 `{"error":"...","need":"key"}` before any work, so the screen can ask for it.

### B. Real examples of each rule (new package `examples/`)
- `data/examples/` (never in git): `index.json`, `pic/<id>.jpg` (at most 1400 px wide), `read/<id>.json` (the Assessment with every raw answer, so that a new cut-off needs no new reading).
- `GET /api/rules/{id}/examples?v=kept|broken&limit=&offset=` -> `{"kept":n,"broken":n,"items":[{"id","v","p","pic":"/api/examples/<id>.jpg","size":[w,h],"product","maker","source":"<name of the library or store the picture came from>","page":"https://...","device","where":[[box]],"names":["table-1"],"seen":"the measured fact, at most 120 characters"}]}`, surest first, at most two of one product in the first twelve. `GET /api/rules` gets `"examples":{"kept":n,"broken":n}` on each card. An empty index answers zeros.
- MCP tool `rule_examples(id, v, limit)` with the same items.

### C. A rule checked while it is written, with its consequences
- `POST /api/rules/draft {"drafts":[Draft, ...]}` (the first one is the rule being written; only its `rule` sentence is needed) streams NDJSON, each line as soon as it is known:
  1. `{"limits":[{"id","op","n","unit","quantity","scope","at":[from,to]}]}`: the limits read from the sentence by code ("at least 16 px apart").
  2. `{"measures":[{"limit":"id","quantity":"adjacentTargetGap","name":"gap between two targets","p":0.93}]}`: which known quantity each limit measures, answered by the decision model from the list of `rulesvc.quantities()`. Without this, a limit under a fresh name never meets the rule it clashes with.
  3. `{"near":[{"id":"SPACE-6","title","how":"against|same|touches","p":0.9}]}`: every other rule asked in ONE request: does it ask the opposite, does it say the same, must it change with this one.
  4. `{"lean":{"ok":bool,"clashes":[{"rule","with","mine":{limit},"theirs":{limit},"why","ways":[{"key":"theirs|mine|case","label","drafts":[Draft,...]}]}]}}`: proved in Lean on the limits alone. `ways` are ready change sets: change the other rule, change this one, or keep both for different cases (scope).
  5. `{"done":{"seconds":s}}`. Target: line 1 in 0.3 s, all of it in 4 s at the median.
- `POST /api/rules/check`, `POST /api/rules` and `PUT /api/rules/{id}` also take `{"drafts":[...]}`: one copy, one proof, all written or none. A single draft works as before. The result names every rule written.
- What Lean proved and what the model thinks are never mixed: `lean` is proof, `near` is a hint with its `p`.
- A saved rule is judged in the next reading: a rule without an entry in `engine/rules/` is asked from its own words (`rule` as the question, `right` as yes, `wrong` as no).

### D. The first page (a moving wall of assessed designs)
- `GET /api/examples/walk` -> `{"items":[{"id","pic","size":[w,h],"product","maker","source","page","screen","score","boxes":[{"name","box"}],"changes":[{"title","rule","points","where":[[box]]}],"good":[{"title","where":[[box]]}]}]}` from `data/examples/walk.json`, the text and the score made new from the raw answers, at most 6 changes and 3 strengths each, surest first. No library: `{"items":[]}`.
- `GET /api/examples/<id>` -> the whole Assessment of one library screen, so that the page can open it like an own one (`#/x/<id>`, read only: no delete, no "set aside").

### E. Groups and their kinds of items
A **group** is a part that holds repeated items: feed, conversation, table, list, tabs, menu, card grid, set of figures. Its items fall into **kinds**: in a conversation a message of the person, a message of the agent, a tool line, a notice; in a table the header line, a usual line, a selected line, a line in error.
- Geometry (`engine/rows.py`): `groups(parts, lines, icons, picture) -> [{"id","box","items":[item ids in order],"axis":"down|across|grid","pitch":px,"columns":[[x0,x1],...]|null,"kinds":[{"id","items":[...],"example":id,"differs":"has a fill | two lines | starts with an icon | own ground | ..."}]}]`. Kinds come from the build of an item (its pieces, their places, colours, fill, height class), never from its words. The example of a kind is its most typical whole item, near the top, not cut by an edge.
- Names (the decision model): the type of each group from the atlas list, and the name of each kind from a short list that fits the group type ("Message of the person", "Message of the agent", "Tool line", "Notice"; "Header", "Line", "Selected line", "Line with a problem"), each with its p.
- Verdicts: a rule speaks about a group, a kind, or a single part, and `about` says which. A group rule (distance between items, one look for one kind, order, count, header, what stands out) is asked once on the whole group. A kind rule (what one line holds, its sizes, its contrast) is asked once on the example of each kind, with a large cut-out. The result counts for all items of that kind, and says how many.
- Assessment: `"groups":[{"id","frame","type","name","box","count","kinds":[{"id","name","p","count","example":{"box"},"items":[[box],...],"differs"}]}]`; an improvement gets `"group"`, `"kind"` and `"count"` ("in 11 messages of the agent"), and its `where` starts with the example.
- Screen: the group gets one outline with its type and count; inside it one strong box for each kind, on its example, with its name and "×11"; the other items stay as faint outlines.

### F. A rule with exact parts, and a proof that every case is covered
One form for a new rule and for a changed one. The sentence fills it, the person corrects it, Lean proves it.
- **Form** `{"about":[element ids],"measure":quantity id,"op","n","unit","cases":{"device":[...],"input":[...],"state":[...],"screen":[...]},"limits":[{"op","n","unit","cases":{...}}],"right":{"text","n"},"wrong":{"text","n"}}`. Every list is finite and typed in Lean: elements (the atlas kinds and atoms), devices (phone, tablet, desktop), input (touch, mouse, keyboard), states (rest, hover, pressed, focus, disabled, selected, loading, error), screens (app screen, web page). `GET /api/rules/parts` gives all of them with plain names, and each measure with a plain sentence of what it is and how the tool measures it ("Space between two buttons, edge to edge, in px").
- **Proved by Lean**, each one a line the screen shows with its tick: (1) the parts fit (this measure exists for these elements, the unit is its unit); (2) **every case has exactly one limit**: for all elements x devices x inputs x states x screens that the rule claims, no case is left out and none has two (`decide` over the finite types); the answer lists the gaps and the double cases by name; (3) no case meets another rule's limit on the same measure that cannot hold together; (4) the right example keeps the limit and the wrong one breaks it, on their figures; (5) the rule can be checked on a picture, or not: which measuring function or question does it.
- **Rest of the library**: `coverage(measure) -> [{"case","rule"|null}]`: which rule speaks for each case of a measure today, so that a person sees what their rule adds and what nobody covers.
- A rule with no figure ("The main action is the only filled button") uses the measure "holds or not" for its elements: the same cases, the same proof of coverage, the examples judged by the decision model.
- `rulesvc.form(sentence|rule id) -> Form` (code reads the limit, the decision model picks elements, measure and cases from the finite lists), `rulesvc.prove(forms, emit)` streams the five lines in at most 5 s, and save writes the form into the Lean source beside the sentence. Scope `any` of today's values becomes "all cases" of its family.
- No code name reaches the screen: every id comes with its plain name.
