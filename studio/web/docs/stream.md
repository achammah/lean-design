# Live events

With `?stream=1`, the studio answers while it reads. Each line is one JSON object. This is NDJSON, and the last line is the assessment.

```bash
curl -sN -F file=@screen.png "http://127.0.0.1:8620/api/assess?stream=1"
```

Every line has one key, and the key says what the line is. Here is one real line of each kind, cut short.

```ndjson answer
{"start": true}
{"stage": "frames"}
{"size": [1200, 800]}
{"edges": []}
{"words": [{"text": "Delvaux Transport & Logistique BVBA", "box": [0.0805, 0.0301, 0.2655, 0.0455]}, "..."]}
{"layout": {"id": "a-one", "name": "One column", "p": 0.275, "svg": "..."}}
{"part": {"id": 0, "kind": "top-bar", "name": "Top bar", "level": "organism", "box": [0.0, 0.0, 1.0, 0.074], "p": 0.8, "...": "..."}}
{"stage": "names"}
{"name": {"id": "p-records", "name": "Work list of records", "p": 0.558, "svg": ""}}
{"atoms": {"id": 0, "list": [{"kind": "select", "text": "Delvaux Transport & Logistique BVBA", "box": [0.0805, 0.0301, 0.2655, 0.0455], "p": 0.93}, "..."]}}
{"stage": "rules"}
{"rules": 123}
{"judged": {"rule": "AFFORD-1", "v": "kept", "where": [[0.301, 0.022, 0.497, 0.062]]}}
{"strength": {"title": "...", "seen": "...", "rules": ["HIER-1"], "where": [[0.13, 0.2325, 0.2215, 0.2634]]}}
{"stage": "improvements"}
{"finding": {"id": 1, "rank": 1, "level": "first", "title": "Top summary numbers use three different text sizes", "points": 3.0, "...": "..."}}
{"done": {"id": "...", "score": 65.9, "demo": true, "...": "..."}}
```

## What each line means

| Key | Meaning |
|---|---|
| `queued` | The studio reads two pictures at once. Yours waits. The value is your place in the line |
| `start` | Your reading has begun |
| `stage` | The engine moves to a new stage. The value names it |
| `size` | The width and height of the picture in pixels |
| `edges`, `words` | What the engine found with plain code: edges and the words with their boxes |
| `layout` | The arrangement of the whole screen |
| `part` | One frame found. A box is `[x0, y0, x1, y1]` as shares of the picture, from 0 to 1 |
| `name` | The name of the screen |
| `atoms` | The parts found inside one frame. `id` is the frame number |
| `rules` | How many rules apply to this screen |
| `judged` | One rule judged: `broken`, `partly`, `kept` or `unsure`, and where |
| `strength` | One thing the screen does well |
| `finding` | One improvement, complete |
| `done` | The whole assessment. It is always the last line of a good reading |
| `error` | The reading failed. It replaces `done` and holds a plain sentence |

The names of the stages come from the engine. The demo engine reports `frames`, `names`, `rules` and `improvements`.

A line that waits looks like this.

```json
{"queued": 1}
```

## Read the stream in Python

```python
import json
import httpx

with httpx.stream("POST", "http://127.0.0.1:8620/api/assess", params={"stream": 1}, files={"file": open("screen.png", "rb")}, timeout=None) as r:
    for line in r.iter_lines():
        event = json.loads(line)
        if "part" in event:
            print("frame", event["part"]["name"])
        elif "done" in event:
            print("score", event["done"]["score"])
        elif "error" in event:
            raise RuntimeError(event["error"])
```

## If the reader leaves

The reading goes on. The assessment is stored, so you find it in `GET /api/assessments`.

## The demo engine

When `LEAN_FAKE_DELAY` is set, the demo engine spreads its events over that many seconds. This lets you build a screen against a stream that takes time.
