# Quickstart

You need Python 3.12 and a screenshot. The first assessment takes about two minutes from a clean checkout.

## Start the studio

```sh
cd studio
./run.sh
```

The script makes a virtual environment, installs the packages and starts on port 8620. If that port is taken, it takes the next free one and prints it.

It also prints the line that adds the studio to Claude Code. Without a Gemini key the studio still starts. Open [Access](#/docs/access) to see what is off.

## Check it is up

```bash
curl -s http://127.0.0.1:8620/api/health
```

```json answer
{"ok": true, "version": "0.1.0", "engine": "demo", "rules": "demo", "locked": false, "local_mode": true, "notes": "..."}
```

The examples in these pages run against a demo engine. The demo returns the same fixed result for every picture, so your numbers will differ. The shape of every answer is the real one.

## Assess a screenshot

Send the file as a form field named `file`.

```bash
curl -s -F file=@screen.png http://127.0.0.1:8620/api/assess
```

The answer is the whole assessment. Here is a part of it.

```json answer
{"id": "1217-135046-da39", "system": "lean", "demo": true, "size": [1200, 800], "score": 65.9,
 "tally": {"broken": 16, "partly": 35, "kept": 55, "not_visible": 134},
 "improvements": [{"id": 1, "rank": 1, "level": "first", "title": "Top summary numbers use three different text sizes", "points": 3.0, "...": "..."}, "..."]}
```

Read it from the top:

- `score` is 65.9 out of 100.
- `improvements` is the list to work through. `level` says when: `first`, then `then`, then `detail`.
- `points` is what the score gains when that one change is made.

## Look at the history

```bash
curl -s "http://127.0.0.1:8620/api/assessments?limit=1"
```

```json answer
{"assessments": [{"id": "1217-135046-da39", "score": 65.9, "screen": "Work list of records", "system": "lean", "demo": true, "improvements": 40, "...": "..."}]}
```

## Next

- Use the live stream instead of waiting: [Live events](#/docs/stream).
- Let an agent do this: [Connect an agent](#/docs/connect).
- Understand the answer: [The result](#/docs/result).
