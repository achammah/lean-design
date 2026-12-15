# Page measurer

Opens an HTML page in headless WebKit and writes measured facts, with pass or fail for each rule that a number can decide. A hook (`hooks/check-measures.py`) uses it to block a page whose measures fail.

## Run

```
node tools/measure/measure.mjs page.html [--width 1280] [--config page.design.json]
```

It writes `page.measures.json` beside the page and prints a table. Exit code: 0 all pass, 1 a check fails, 2 bad arguments, 3 browser or module missing.

Needs `playwright-core` with WebKit installed. It is imported by the name `playwright-core`; set `LEAN_PLAYWRIGHT` to a path or another module name to change that.

Without `--config` it reads `page.design.json` next to the page, if present.

## What it measures

Every visible element. Each check in `measures.json` has `id`, `what`, `values`, `pass`, `failed` (short selectors).

| id | measured | fails when |
|---|---|---|
| spacing | gaps between stacked sibling blocks, padding, top and bottom margins, flex and grid gaps | any value is not on the scale (0 is allowed) |
| type-sizes, type-weights, type-families | distinct values on text | above the limit (6, 3, 2) |
| text-colours, fill-colours | distinct colours | never (report) |
| contrast | WCAG ratio of each text against the stacked ancestor backgrounds | under 4.5 below 24px, under 3 from 24px |
| left-edges | distinct left edges of the blocks inside each stacked container | above 2 |
| line-length | longest line of a paragraph in characters | above 80 |
| tap-targets | buttons, inputs, links (not links inside running text) | under 24 by 24 |
| emoji | emoji in visible text | any |
| title-style | h1 to h3 colours and italic or upright | more than one colour, or italic mixed with upright |
| gradients, shadows, blur | count of each | only when the config sets it to `"off"` |

## Config file

```json
{
  "scale": [4, 8, 12, 16, 24, 32, 48, 64],
  "limits": { "sizes": 6, "weights": 3, "families": 2, "leftEdges": 2, "lineLength": 80,
              "tapTarget": 24, "contrastSmall": 4.5, "contrastLarge": 3, "largeTextPx": 24 },
  "effects": { "gradients": "off", "shadows": "off", "blur": "off" },
  "exceptions": { "emoji": "Owner: the rocket stays, it is the launch page" }
}
```

Every key is optional. Defaults are the values shown, except `effects` (default: report only). `exceptions` is read by the hook, not the measurer: a failing check id listed there with the person's words does not block. An empty text does not count.

## Limits

It measures facts about one page at one width. It does not judge hierarchy, wording, whether an icon means what it shows, motion, or states the page does not render (hover, error, empty). The agent still judges every rule that cannot be measured. Text on a gradient or image is skipped for contrast and counted under `skipped`. Gaps are measured only between in-flow blocks of a vertical stack; absolutely positioned elements are not.

## Test

`bash tools/measure/test.sh` runs both fixtures (`fixtures/before.html` fails spacing, emoji and title-style; `fixtures/after.html` passes) and the hook. Logs and work files are in `evidence/`.
