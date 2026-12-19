# How a screen is judged

The decision model decides everything. Code measures before it, and code puts the answer together after it. No writing model is used, and no verdict comes from code.

| Step | Who | What comes out |
|---|---|---|
| 1 Boxes | Two frame finders, joined | A box for each part |
| 2 Layout and names | The decision model | The layout of the screen, and for each box its kind and its layout |
| 3 Calculations | Code | The tagged screen, and for each rule its facts: figures, limits and places. No verdict |
| 4 Verdicts | The decision model | Every rule, in one request: kept, broken or not on this picture. For a broken rule, which elements break it |
| 5 Recommendation | Code | One change for each cause, with its target value |

## Names

Each element gets one name, by atomic level, for example `table-1.line-3.value-2`. The model uses these names when it says which elements break a rule.

## What the model gets

All the rules are judged in one request. A request holds at most 1,000 questions and 262,144 tokens.

- The screen, the screen with the boxes and their names drawn on it, and a cut-out of each part.
- The tagged screen as text: one line for each element, with its name, kind, words, box and measures.
- One question for each rule. It holds the rule in plain words, the limit, and the facts measured for this rule on this screen.
- A rule with two parts that can fail apart gets two questions.

Code compares the numbers, dates and durations before the model sees them. The model decides what the facts mean.

## Where you see it in the result

A verdict has the fields `yes` and `cut`. Each holds one number for each question of the rule. `yes` is the model's yes. `cut` is the cut-off of that question.

`timings` holds the seconds of each stage. `unit` says how many picture pixels make one CSS pixel.

```bash
curl -s -F file=@screen.png http://127.0.0.1:8620/api/assess
```

The demo engine fills these fields with zeros and empty objects. A real reading fills them.

```json answer
{"timings": {"layout": "...", "words": "...", "frames": "...", "names": "...", "atoms": "...", "tagging": "...", "decide": "..."},
 "unit": {"value": "...", "sure": "...", "how": "..."},
 "tally": {"broken": "...", "partly": "...", "kept": "...", "not_visible": "...", "unsure": "..."},
 "verdicts": {"A11Y-1": {"v": "...", "yes": "...", "cut": "...", "...": "..."}, "...": "..."}}
```

## A real reading

This is one reading of a real screen, made by the real engine. It took 25.4 seconds and cost 0.0287 dollars.

```json
{"size": [2000, 1276], "seconds": 25.4, "cost": 0.0287,
 "models": {"frames": "yolo26m + yolo26s", "names": "gemini-decision-2", "writer": null},
 "timings": {"layout": 1.66, "words": 2.44, "frames": 3.02, "names": 6.63, "atoms": 4.38, "tagging": 1.44, "decide": 6.65, "words_reader": "macos-vision"},
 "unit": {"value": 1.1574, "sure": 0.51, "how": "page width 1728 (score 0.90)"},
 "tally": {"broken": 30, "partly": 21, "kept": 56, "not_visible": 104, "unsure": 72}}
```

The `unit` here is the picture width, 2000, divided by the page width, 1728. A `page_width` that you send is recorded in the result. See [Send a screen](#/docs/assess).

## One verdict, as the model gave it

```json
{"A11Y-1": {"v": "broken", "p": 0.736,
            "seen": "1 of 1 fields have no label of their own (limit: each field shows a label, not the placeholder alone). Seen at “• main”.",
            "yes": {"icon": 0.108, "label": 0.264}, "cut": {"icon": 0.5, "label": 0.5}, "improvement": 15}}
```

`seen` carries the fact that code measured. `yes` and `cut` hold one entry for each question of the rule. A verdict can also be `unsure`, as in the tally above.

## How the questions are tuned

Each rule with a scene has a wrong and a right picture, made from the page's own code. The studio asks the questions on every pair. The cut-off of a question is the value that splits its pairs best.

Real screens with hand-checked verdicts then say whether it works. No question is tuned on a real screen.

## Next

- The fields of the result: [The result](#/docs/result).
- Watch the steps happen: [Live events](#/docs/stream).
- Cost and time: [Limits](#/docs/limits).
