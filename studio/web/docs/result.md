# The result

One assessment is one JSON object. Read it again at any time with `GET /api/assessments/<id>`.

```bash
curl -s http://127.0.0.1:8620/api/assess -F file=@screen.png
curl -s http://127.0.0.1:8620/api/assessments/<id>
```

This is the second answer, cut to its shape.

```json answer
{"id": "1217-135046-da39", "at": "2026-12-17 13:50", "size": [1200, 800], "seconds": 0.01, "cost": 0.0, "system": "lean", "demo": true,
 "models": {"frames": "demo", "names": "demo", "writer": null},
 "screen": {"id": "p-records", "name": "Work list of records", "p": 0.558, "svg": ""},
 "frame": {"id": "f-top", "name": "Top bar", "p": 0.945, "svg": "..."},
 "arrangement": {"id": "a-one", "name": "One column", "p": 0.275, "svg": "..."},
 "device": "desktop", "score": 65.9,
 "marks": {"bar": {"v": 2.4, "of": 3, "word": "close", "label": "Against the best of its category"}, "...": "..."},
 "tally": {"broken": 16, "partly": 35, "kept": 55, "not_visible": 134},
 "frames": [{"id": 0, "kind": "top-bar", "name": "Top bar", "level": "organism", "box": [0.0, 0.0, 1.0, 0.074], "p": 0.8, "found": 0.8,
             "layout": "top-bar--logo-left-tabs-avatar-right", "layout_name": "Logo at the left, tabs, avatar at the right", "set": null, "parent": null,
             "atoms": [{"kind": "select", "text": "Delvaux Transport & Logistique BVBA", "box": [0.0805, 0.0301, 0.2655, 0.0455], "p": 0.93}, "..."],
             "improvements": ["..."], "svg": "..."}, "..."],
 "improvements": [{"id": 1, "rank": 1, "level": "first", "title": "Top summary numbers use three different text sizes", "points": 3.0,
                   "rules": ["TYPE-1", "XCON-1", "DATA-8", "HIER-2"], "frames": [3, 4, 5, 6, 7], "from": "judged", "p": 0.9, "...": "..."}, "..."],
 "good": [{"title": "...", "seen": "...", "rules": ["HIER-1"], "where": [[0.13, 0.2325, 0.2215, 0.2634]]}, "..."],
 "verdicts": {"A11Y-1": {"v": "not_visible", "p": 0.0, "seen": "", "where": [], "improvement": null}, "...": "..."}}
```

The numbers come from the demo engine. A real reading gives other values and the same fields.

## Top level

| Field | Meaning |
|---|---|
| `id`, `at` | The id of the assessment and the time it was made |
| `size` | Width and height of the stored picture, at most 2000 wide |
| `seconds`, `cost` | How long the reading took, and the dollars the models cost |
| `system` | The atomic system used to name parts. Default `lean` |
| `demo` | `true` only when the demo engine made it |
| `models` | The models used: `frames`, `names` and `writer` |
| `screen`, `frame`, `arrangement` | What the whole screen was recognised as. Each has `id`, `name`, `p` (how sure, 0 to 1) and `svg`, its drawing |
| `device` | `desktop`, `tablet` or `phone` and so on |
| `score` | 0 to 100: the share of the weight of the rules that apply and are kept |
| `marks` | Five marks out of 3: `bar`, `clear`, `order`, `calm`, `craft`. Each has `v`, `of`, `word` and `label` |
| `tally` | How many rules are `broken`, `partly` kept, `kept`, `not_visible` and `unsure` |
| `after` | Present when you sent `after`: the earlier assessment, `{"id", "score"}` |
| `score_base` | Present after you set a change aside: the score before |
| `page_width` | Present when you sent it: the page width in CSS pixels |
| `timings`, `unit` | The seconds of each stage, and how many picture pixels make one CSS pixel. See [How a screen is judged](#/docs/judged) |

## A frame

| Field | Meaning |
|---|---|
| `id` | The number of the frame. The annotated picture and the improvements use it |
| `kind`, `name`, `level` | What it is, its name, and its atomic level |
| `box` | `[x0, y0, x1, y1]` as shares of the picture, with 4 decimals |
| `p`, `found` | How sure the name is, and how sure the finder was that a frame is there |
| `layout`, `layout_name`, `set`, `parent` | The layout it matches, its name, its set and the frame that holds it |
| `atoms` | The parts inside: `kind`, `text`, `box`, `p` |
| `improvements` | The ids of the improvements that touch this frame |
| `svg` | The drawing of its layout, or empty text |

## An improvement

| Field | Meaning |
|---|---|
| `id`, `rank` | Its number and its place in the list. They are equal |
| `level` | `first`, `then` or `detail`: when to do it |
| `title`, `seen`, `change`, `gain` | What the problem is, what was seen, the one change, and what the person gains |
| `name`, `now`, `do`, `done`, `why` | The same change in parts: its name, how it is now, what to do, how it looks when done, and why |
| `rule` | The rule it serves most: `id` and `say`, its plain sentence |
| `rules` | The ids of the rules it serves. There is always at least one |
| `where` | The places on the picture, as boxes |
| `frames` | The ids of the frames in those places |
| `from` | `measured`, `judged` or `written`: how it was found |
| `points` | What the score gains when this change alone is made |
| `ignored` | `true` when a person set it aside |

The score and the points add up: `score` plus the sum of all `points` is 100, within half a point.

## A verdict

`verdicts` holds one entry for every rule, by id. `v` is `broken`, `partly`, `kept`, `not_visible` or `unsure`. A `broken` or `partly` verdict always names the `improvement` that covers it.

`yes` and `cut` hold the model's answer and the cut-off for each question of the rule.

## What stands behind the score

The reading page ends its list of changes with a block "Attested". Its figures come in one answer.

```bash
curl -s http://127.0.0.1:8620/api/assessments/<id>/attest
```

`checked` repeats the `tally` of the reading and adds `judged`, the rules judged on this screen. `not_visible` is not counted in it.

`rule_set` gives the count of rules, `proved` and the Lean version. The Lean proof counts as good only when its library is built. Its own count of rules must be the count listed.

`engine` gives the version of the studio.

`taste` says whose taste the score follows, `studio` or `yours`, and from how many picks.

`predicts` is the share of unseen picks it got right.

A figure the tool does not hold is left out. A visitor of a public studio reads only their own readings.

Next: [Follow and set aside](#/docs/follow).
