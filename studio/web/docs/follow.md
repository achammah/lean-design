# Follow and set aside

## See the score move

Send the new screenshot with `after` set to the id of the last assessment. The result then names it.

```bash
curl -s http://127.0.0.1:8620/api/assess -F file=@screen.png
curl -s -F file=@screen.png "http://127.0.0.1:8620/api/assess?after=<id>"
```

```json answer
{"score": 65.9, "after": {"id": "...", "score": 65.9}, "...": "..."}
```

`after.score` is the earlier score. Subtract it from `score` to see the move. An id that does not exist gets a 404.

To compare more, read the earlier assessment with `GET /api/assessments/<id>` and compare `tally` and `improvements`.

## Set a change aside

Some changes are not for you. A brand rule may force the look, for example. Set the change aside and the studio stops counting it against the screen.

```bash
curl -s -X POST http://127.0.0.1:8620/api/assessments/<id>/ignore -H "Content-Type: application/json" -d '{"improvement": 1, "on": true}'
```

```json answer
{"score": 68.9, "score_base": 65.9, "improvements": [{"id": 1, "points": 3.0, "ignored": true, "...": "..."}, "..."], "...": "..."}
```

What changes:

- The improvement stays in the result and gets `"ignored": true`.
- Its points go back to the score. Here 65.9 plus 3.0 gives 68.9.
- `score_base` keeps the score before you set anything aside.

## Take it back

Send the same call with `"on": false`.

```bash
curl -s -X POST http://127.0.0.1:8620/api/assessments/<id>/ignore -H "Content-Type: application/json" -d '{"improvement": 1, "on": false}'
```

```json answer
{"score": 65.9, "improvements": [{"id": 1, "points": 3.0, "...": "..."}, "..."], "...": "..."}
```

## What an agent sees

An agent that reads the assessment through MCP gets a note that lists the ignored remarks. It is told to leave them alone. Its next [assess_screen](#/docs/mcp) call with `after` keeps the comparison.

## Next

[The fix loop](#/docs/fix-loop) puts these calls together.
