# Server details

The contract is `studio/CONTRACT.md` (section "server"). This file lists what the contract leaves open.

## Real or demo
`server/ports.py` imports `engine` and `rulesvc` lazily. If one is missing, or lacks the functions the contract names, `server/fake.py` answers with a fixture of the exact shape. Every demo assessment carries `"demo": true`; `/api/health` gives `engine` and `rules` as `real` or `demo` with the reason. `LEAN_ENGINE=fake` and `LEAN_RULES=fake` force the demo (the tests do).

Built-in `lean` types: the atoms from `app/data/atlas.js`, the four upper levels from `engine.types()` (svg and count included). Made once at start-up and kept, so `/types` answers in about 0.1 s after that (the first call after a cold start takes about 5 s). The whole library is 1,870 types: 84 atoms, 651 molecules, 807 organisms, 159 templates, 169 pages.

## Stream events
`POST /api/assess?stream=1`, `POST /api/rules/check`, `POST /api/rules`, `PUT /api/rules/{id}` answer NDJSON, one JSON object per line, flushed as it happens.
- assess: each line is one JSON object with ONE key, no `"event"` key. The server sends `{"queued": place}` while it waits (2 readings at once) and `{"start": true}`; then the engine's own events, in the shapes the screens read: `{"size":[w,h]}`, `{"edges":[..]}`, `{"words":[..]}`, `{"layout":{..}}`, `{"part":{..}}`, `{"name":{..}}`, `{"atoms":{"id","list"}}`, `{"rules":n}`, `{"finding":{..}}` (the demo engine sends exactly these); last line `{"done": Assessment}`.
- rules: the steps `{"step","state","text","with"}` the rules service emits, last line `{"done": Proof or result}`.
- A failure ends the stream with `{"error": "plain sentence", "status": n}` instead of `done`.
The job continues if the reader leaves; the assessment is stored.

## Pictures in
Multipart field `file`, a raw body, or JSON `{"image_base64"}` / `{"path"}` / `{"assessment_id"}`. At most 25 MB; more than 100 megapixels is refused; kept at most 2000 px wide (`picture.jpg`), plus `small.jpg` at 720 px. `path` works only without `LEAN_TOKEN` and only for picture files. `/api/assessments/{id}/annotated.jpg` is the picture with numbered frames.

## Errors
Always `{"error": "one plain sentence"}` with a fitting status: 400 bad input, 401 token, 403 refused origin/host/path, 404, 409 exists, 413 too large, 502 the engine failed, 503 Lean missing.

## Security
- No `LEAN_TOKEN`: `Host` must be `127.0.0.1`, `localhost` or `[::1]` (plus `LEAN_ALLOWED_HOSTS`); an `Origin` must equal the `Host`. `python -m server` binds `127.0.0.1`.
- `LEAN_TOKEN`: Bearer on `/api` and `/mcp`, compared in constant time; binds `0.0.0.0`. No CORS headers are sent.
- Every error text and every log record passes `server/secrets.py`, which removes the known keys and key-shaped strings.

## Settings
`GET/PUT /api/settings`: `names_model` (default `gemini-decision-2`), `writer` (a model name or null), `system` (default `lean`). Keys are refused here; they come from the environment.

## Environment
`STUDIO_HOME`, `PORT` (default 8620), `PORT_STRICT=1` (do not look for a free port), `HOST`, `LEAN_TOKEN`, `LEAN_ALLOWED_HOSTS`, `GEMINI_API_KEY`, `LOG_LEVEL`.

## Types, scenes, ignore, sessions, log, Docker
- Types: `GET /api/systems/{s}/types?level=&q=&offset=&limit=` answers `{"total","types"}`; each type has `svg` and `count`. `GET /api/systems/{s}` gives the levels with counts. The built-in `lean` types come from `engine.library()` if the engine has it, else (the demo engine) all of `app/data/atlas.js` (`server/atlas.py`: atoms, comps, vars, tpl). A person's own type is drawn when read and has `count` 0; `svg` and `count` are never stored.
- `/scenes/<group>.js|css` is `app/scenes/` (found as `$LEAN_APP_DIR`, else `app/` above `studio/`); `/scenes/index.json` lists the groups. The mount of `web/` stays last.
- `POST /api/assessments/{id}/ignore {"improvement","on"}`: marks it `ignored`, keeps `score_base`, and `score = score_base + points of the ignored ones`. The MCP text names the ignored ones and tells the agent to leave them.
- `?after=<id>` on assess (and `after` on `assess_screen`) adds `"after": {"id","score"}`; an unknown id is a 404.
- `POST /api/session {"token"}` sets cookie `lean_session` (HttpOnly, SameSite=Strict, Secure on https) holding a keyed hash, not the token. A call that changes things and carries a foreign Origin is refused even with the cookie. `DELETE` ends it. `/api/health` has `locked`.
- `GET /api/log?after=n` answers `{"n": latest, "calls": [{n, at, who: "mcp"|"api", call, what, ms}]}`, the last 50. A call with a `Sec-Fetch-Site` header (a browser, so the screens) is not logged. Memory only, 500 rows, no pictures, no text, no keys.
- Docker: the build context is the repository root (`docker build -f studio/Dockerfile .`).

## The documentation (web/docs)
- `web/docs/index.json` lists the groups and pages; each page is `web/docs/<id>.md`. `/llms.txt` indexes them and `/docs/<id>.md` serves one as plain text.
- `tests/server/test_docs.py` runs every `bash` and `mcp` block of every page against a live demo server (and `bash token` blocks against a server with a token), checks that each `json answer` and `ndjson answer` block is a part of the real answer (`"..."` stands for what was left out), and fails when a route or a tool has no row, no curl or no call. It also checks page style: 130 lines, 25 words per sentence, no long dashes, a language on every code block.
- The demo engine also sends `{"stage"}`, `{"judged"}` and `{"strength"}` events. `LEAN_FAKE_DELAY` is the number of seconds the whole reading is spread over.
- `GET /api/layout/draw.svg?line=&width=` answers the drawing as an image, for pages.
- With no `rulesvc` real check, the demo rules service still reads the real rules when the package imports; only check and save are demo.

## Own key, examples, live check
- Key: `server/keys.py` (files, cookie `lean_person`), `server/keycheck.py` (one `noul` decision request), `server/ctx.py` (a `ThreadPoolExecutor` runs each job in the context of its caller, so the key follows a reading into every pool; installed once when `server.app` loads). The middleware sets `engine.paths.PERSON_KEY` for `/api/assess` and `/api/layout/read`; an MCP tool reads the headers of its own request. `LEAN_ENGINE=fake` accepts a key of the right shape without a call (`LEAN_KEYCHECK=model` turns the call back on, as the tests do with a stub).
- Examples: `/api/rules/{id}/examples`, `/api/examples/{id}.jpg` (only ids of `data/examples/index.json`, which may be a list of ids, a list of objects with `id`, or `{"items": [...]}`), `examples` on each rule card, MCP `rule_examples`. The package `examples` is imported lazily; without it the answers are zeros.
- Draft: `POST /api/rules/draft` runs `rulesvc.draft(drafts, emit)` (the demo one when the real package has none) in a thread. When the reader leaves, the next `emit` raises `Cancelled` (a `BaseException`) and the work stops; a `draft` that takes a `cancel` argument gets a `threading.Event` too. `{"drafts": [...]}` is passed to `check` and `save` as the body; for `POST /api/rules` the first draft gets `id: null`, for `PUT /api/rules/{id}` the id of the route.
