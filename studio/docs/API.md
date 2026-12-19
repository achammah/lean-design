# API

## Tune

Routes under `/api/tune`, mounted as a small app by `server/taste.py`, so they are not rows of `web/docs/api.md`. A person is the one of `/api/key`: the cookie `lean_person` on a shared server (a call with no cookie gets one in the answer), `own` on a private machine. Errors are `{"error": "plain sentence"}`.

| Method | Path | Body or parameters | Answer |
|---|---|---|---|
| GET | `/api/tune/sets` | | `[{"id", "name", "count", "picks", "closed"}]`, `picks` are this person's decided picks |
| GET | `/api/tune/next` | `set` (an id or `any`) | `{"pair": [{"id", "w", "h", "pic"}, {...}], "set": {"id", "name"}, "repeat": bool}`. `pair` is `null` with a `message` when the set has no pair left. 404 for an unknown set |
| POST | `/api/tune/pick` | `{"a", "b", "winner" or null, "ms"}` | `{"state", "reveal": {"a": score, "b": score, "tool_prefers": id or null}}`, scores under the house weights. 400 when the two designs are not of one set |
| POST | `/api/tune/undo` | | `{"state"}`; removes the last standing pick, a line is added, nothing is deleted |
| GET | `/api/tune/state` | | `{"picks", "counted", "skips", "start": 30, "settled": 200, "agreement": {"mine", "house", "n"}, "self": {"repeats", "same"}, "moved": [{"rule", "name", "say", "kind", "mine", "house", "default"}], "example": {"id", "house", "mine", "pic", "set", "w", "h"} or null, "use": bool, "fit": {"status", "text"}, "usable", "why", "house": {"picks", "agreement": {"mine", "prior", "n"}, "usable"}, "fitted_on", "screens": [{"id", "name", "pic", "score_tool", "score_mine"}]}`; `default` is the rule's default weight (0 for a strength) |
| GET | `/api/tune/weights` | | `[{"rule", "name", "say", "kind", "default", "house", "mine"}]`: each default rule once as a fault, plus a strength row where a gain exists; `mine` is null before a usable fit; largest move first (mine against house, else house against default) |
| PUT | `/api/tune/use` | `{"on": bool}` | `{"state", "use"}` |
| GET | `/api/tune/ranking` | `set` | `{"designs": [{"id", "rating", "games", "wins"}], "steady": number or null}` |
| GET | `/api/tune/tunings` | | `[{"id", "at", "picks", "usable", "agreement": {"mine", "prior", "n"} or null, "name"}]`: the current tuning first (`id` "current", `at` null), then every one set aside, newest first (`id` is its time stamp, `at` the date it was set aside) |
| POST | `/api/tune/tunings/{id}/use` | | `{"state", "kept_as"}`; the current picks, weights and use switch are set aside under a new time stamp as reset does, then the chosen tuning becomes the current one. 404 for an unknown id, 400 for "current" |
| PUT | `/api/tune/tunings/{id}` | `{"name": "..."}` | the tuning's list item; a name has at most 40 characters (400 above); an empty name clears it |
| POST | `/api/tune/reset` | | `{"state", "kept_as"}`; the picks file becomes `picks-<time>.jsonl`, the weights and the use switch are kept under a time stamp too |
| GET | `/api/tune/pic/{id}` | | the picture, JPEG |

How it works:
- Tunings: a reset and a `use` both set the current picks, weights, use switch and name aside under one time stamp (`picks-<id>.jsonl`, `weights-<id>.json`, `use-<id>.json`, `tuning-<id>.json`). Nothing is deleted or overwritten; two calls in one second get two ids (`-2`). A person sees and uses only their own. A fit that ends after the picks were set aside writes nothing.
- A refit that is not usable never replaces a usable set: the stored usable weights stay applied and `use` stays as the person left it. `fitted_on` is the counted picks of the set in use (null when none is usable); `why` is the newest fit's reason only when no usable set exists. `say` is the rule's plain sentence (null when it has none). `screens` are the person's 3 newest readings with the tool's score and the score under their usable weights (`score_mine` null when not usable), whatever the switch says.
- `counted` is the number of picks the fit counts: decided, standing, both designs with a reading. The start at 30 is judged on it, the fit runs at the pick that makes it 30 and after every tenth counted pick, and `usable` and `why` stay null while it is under 30. `example` is a design of the pool: `pic` is its picture path, `set` the name of its set, `w` and `h` its size.
- A reading always carries `score_tool` (the tool's own stored score) and `score_by`: `mine` when the person's usable weights gave `score`, else `tool`.
- A fitted profile is applied only when the fit says `usable: true`. The state carries `usable` (true, false, or null before any fit) and `why`; an unusable profile leaves every score as stored, `use` stays false and `PUT /api/tune/use` with `on: true` answers 409 with the reason. The same holds for the house weights.
- A set can be closed (`"closed": true` on its object in `pool.json`; the seed command keeps it). Its designs, readings and house picks stay and count for the fits, but `next` never serves a pair from it (also not under `any`; asked by id it answers `pair: null` with a message), and `sets` lists it last with `"closed": true`.
- A pair holds two designs of one set. From the 20th pair on, every fifth pair is a pair this person decided at least 20 pairs before, sides swapped (`repeat: true`). Of the other pairs every second is any design of the set not yet met, the others the nearest in Elo rating. The same picks give the same pair.
- Elo starts at 1500, step 32, replayed in file order. `steady` is the mean Spearman agreement of the orders of two random halves of the picks, `null` under 40 picks.
- From 30 decided picks the weights are fitted after every tenth pick, in the background (`engine/taste.py`). A failed fit keeps the last weights and is logged. `fit.status` is `waiting`, `running`, `ready`, `failed` or `not_available` (text `fit not available yet`).
- `use` is on by itself once weights exist; `PUT /api/tune/use` turns it off and on.
- `GET /api/assessments/{id}` and `GET /api/assessments` gain `score_house` (the stored score, or the score under the house weights when `house/weights.json` exists). When this person uses their weights, `score` is the score under them and `score_mine` is true (the one reading only); nothing is called again and the stored reading is not changed.
- Data: `data/tune/` (never in git). Load it with `python -m server.taste_seed <pool.json> <pics dir> <readings table> [<picks.jsonl>]`.

## Stream event: a call waits on Gemini

When one try of a call to Gemini has waited longer than 15 s (`vision.WAIT_NOTICE`), the stream of a running reading emits one event for that try:

```json
{"gemini_wait": {"step": "names", "seconds": 15.0, "try": 1}}
```

- `step` is the step that made the call: `names`, `twins`, `media`, `decide`, `write`, or the engine module that asked (`atoms`, `screen`, `layout`, `judge`, ...).
- `seconds` is how long that try had waited when the event went out (about 15); `try` is its number (1 to 3).
- A try that answers in time emits nothing; a call with a retry can emit one event for each slow try. The event only says that the reading waits; the reading goes on, and the result is unchanged.
- The result's `timings` gain `gemini`: `{step: {"calls", "retries", "timeouts", "slowest"}}`; `slowest` is the seconds of the slowest call of the step, with its pauses between tries. Every try is also a line of `data/gemini-tries.log` (`time step try N status seconds`; status is the HTTP code, `time-out` or the error class; never the key).
