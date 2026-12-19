# Examples of a rule

For each rule, the studio can show real screens that keep it and real screens that break it. This helps you see what the rule asks for.

## How many are there

Each card of `GET /api/rules` has an `examples` field with two counts.

```bash
curl -s http://127.0.0.1:8620/api/rules/COPY-4/examples
```

An empty index answers zeros, as here.

```json answer
{"kept": 0, "broken": 0, "items": []}
```

## Read the examples

| Parameter | Meaning |
|---|---|
| `v` | `kept` or `broken`. Leave it out for both |
| `limit` | How many, 1 to 100. Default 12 |
| `offset` | Where to start, for the next page |

```bash
curl -s "http://127.0.0.1:8620/api/rules/COPY-4/examples?v=broken&limit=3"
```

```json answer
{"kept": 0, "broken": 0, "items": []}
```

`kept` and `broken` are the totals for the rule, not the size of the page. The best examples come first, with at most two of one product among the first twelve.

## One item

```json
{"id": "ex1", "v": "broken", "p": 0.9, "pic": "/api/examples/ex1.jpg", "size": [1400, 900],
 "product": "Acme", "maker": "Acme Inc", "source": "Library", "page": "https://example.com/p",
 "device": "desktop", "where": [[0.1, 0.1, 0.4, 0.2]], "names": ["table-1"], "seen": "The gap is 4 px."}
```

| Field | Meaning |
|---|---|
| `v`, `p` | Whether it keeps or breaks the rule, and how sure the studio is |
| `pic`, `size` | The picture and its size. It is at most 1400 pixels wide |
| `product`, `maker`, `source`, `page` | Where the screen comes from, and its page |
| `device` | `desktop`, `tablet` or `phone` and so on |
| `where` | The places that matter, as boxes in shares of the picture |
| `names` | The names of the parts in those places |
| `seen` | The measured fact, in at most 120 characters |

## The pictures

`GET /api/examples/<id>.jpg` serves the picture. It serves only an id that the index holds. Any other id gets 404.

```bash
curl -s -o ex1.jpg -w "%{http_code}\n" http://127.0.0.1:8620/api/examples/ex1.jpg
```

Here the index is empty, so the answer is 404. Where the index holds `ex1`, it is 200 and the file is a JPEG.

## The first page

`GET /api/examples/walk` lists the library screens that the first page shows, each with its score, its boxes, at most 6 changes and 3 strengths. Without a library the list is empty.

```bash
curl -s http://127.0.0.1:8620/api/examples/walk
```

```json answer
{"items": []}
```

`GET /api/examples/<id>` answers the whole assessment of one library screen, so a page can open it like your own. It is read only. The answer adds `example`, `pic` and `readonly: true`. An id that is not in the library gets 404.

```bash
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8620/api/examples/x001-0259aec
```

## What if a figure changed

`GET /api/rules/<id>/examples/whatif?value=<value id>&n=<figure>` asks how many library screens keep or break the rule if one of its figures were `n`. No model is called. It lists the screens that move. A value the rule does not cite gets 404, and an `n` that is not a number gets 400.

```bash
curl -s -o /dev/null -w "%{http_code}\n" "http://127.0.0.1:8620/api/rules/SPACE-6/examples/whatif?value=spaceAdjGap&n=12"
```

The demo studio has no library, so it answers 503 here. A studio with the library answers the counts and the moved screens.

## For an agent

The tool `rule_examples` takes `id`, `v` and `limit` and answers the same object. An agent can call it when an improvement names a rule it does not understand. See [MCP tools](#/docs/mcp).

## Next

[Read the rules](#/docs/rules) and [Check a rule while you write it](#/docs/live-check).
