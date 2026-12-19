# The fix loop

An agent draws or changes a screen. The studio tells it what holds the screen back. The agent fixes it and asks again. This page shows the loop and the prompt that starts it.

## The loop

1. Render the screen and take a screenshot.
2. Call `assess_screen` with the picture. Keep the `id` of the result.
3. Read `improvements`. Work through `first`, then `then`, then `detail`.
4. Change the code for the top improvements. Skip any the person set aside.
5. Render again and call `assess_screen` with the new picture and `after` set to the last `id`.
6. Compare `score`. Stop when it stops rising, or when no `first` or `then` improvement is left.

Never say a screen is fixed without the second `assess_screen`. The score is the proof.

## What the server tells the agent

Every MCP client receives these lines when it connects. You do not need to paste them.

```text instructions
Lean Design Studio judges a screenshot of a screen against the Lean design rules.
1. Call assess_screen with the screenshot (image_base64, or path when the studio runs on your machine). You get a score 0-100, every frame found, and a complete ranked list of improvements.
2. Each improvement says what is seen, the one change to make, the rules it serves, and where (boxes as shares 0-1 of the picture).
3. Fix the improvements in order: "first", then "then", then "detail". One change at a time is fine; do not skip the first ones.
4. Render the screen again, call assess_screen with the new screenshot, and compare the score and the tally with the last call.
5. Stop when the score stops rising or the "first" and "then" improvements are gone. Never say it is fixed without a second assess_screen.
6. To read a rule in full use get_rule; to teach the studio a new layout use draw_layout then add_type.
```

## A prompt to paste

Give this to Claude Code or Cursor after you connect the studio.

```text
Use the lean-design MCP tools to improve the screen in this project.
1. Start the app and take a screenshot of the screen I name.
2. Call assess_screen with the screenshot. Tell me the score.
3. Fix the "first" improvements in the code. Change only what each improvement says.
4. Take a new screenshot. Call assess_screen again with after set to the id of the last result.
5. Repeat until no "first" or "then" improvement is left, or the score stops rising after two rounds.
6. Report the score at the start and at the end, and list what you changed.
Do not work on an improvement marked ignored.
```

## The same loop in Python

This program uses the HTTP API. The functions `screenshot` and `apply_change` are yours: one takes the picture, the other edits the code.

```python
import httpx

STUDIO = "http://127.0.0.1:8620"

def assess(png_bytes, after=None):
    params = {"after": after} if after else {}
    r = httpx.post(f"{STUDIO}/api/assess", params=params, content=png_bytes, timeout=120)
    r.raise_for_status()
    return r.json()

last = assess(screenshot())
for _ in range(5):
    todo = [i for i in last["improvements"] if i["level"] != "detail" and not i.get("ignored")]
    if not todo:
        break
    for improvement in todo[:3]:
        apply_change(improvement["change"], improvement["where"])
    new = assess(screenshot(), after=last["id"])
    print(last["score"], "->", new["score"])
    if new["score"] <= last["score"]:
        break
    last = new
```

## Read a rule while you work

An improvement may name a rule you do not know. Read it with `GET /api/rules/<id>` or the tool `get_rule`. You get its test, a wrong example and a right example. See [Read the rules](#/docs/rules).

## Next

- All inputs of the tool: [MCP tools](#/docs/mcp).
- The arguments of the call: [Send a screen](#/docs/assess).
