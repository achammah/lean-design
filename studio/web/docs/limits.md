# Limits

## Pictures

| Limit | Value |
|---|---|
| Size of an upload | 25 MB |
| Pixels | 100 million. A picture with more is refused as a bomb |
| Stored width | 2000 pixels. A wider picture is made smaller |
| List copy | 720 pixels wide, for the history |
| Smallest picture | 16 by 16 pixels |
| Formats | PNG, JPEG, WebP, GIF, BMP, TIFF |

A body larger than about 33 MB is refused with 413 before the studio reads it.

## Time

A reading with the real engine takes 10 to 40 seconds. Seven real readings took 12.6 to 38.6. It finds the frames on your machine, then asks a model to name them and to judge the rules. A stream shows progress while it runs.

The demo engine answers at once, unless `LEAN_FAKE_DELAY` spreads it over some seconds.

## How many at once

The studio reads two pictures at the same time. A third waits in line. With `?stream=1` it first sends `{"queued": 1}`, and the number is its place. A waiting call that you cancel leaves the line.

## Cost

The real engine calls the decision model for each reading. The field `cost` of an assessment is the dollars it spent. Seven real readings on record cost from 0.0138 to 0.0595 dollars and took from 12.6 to 38.6 seconds. Your cost depends on the picture.

One request holds at most 1,000 questions and 262,144 tokens. See [How a screen is judged](#/docs/judged).

Frame finding runs on your machine and costs nothing. Reading a stored assessment costs nothing. Reading a picture again with `assessment_id` costs a new reading.

## Lists

| Route | Limit |
|---|---|
| `GET /api/assessments` | `limit` 1 to 1000, default 100, and `offset` |
| `GET /api/systems/<slug>/types` | `limit` up to 2000, and `offset`, `level`, `q` |
| `GET /api/log` | The last 50 calls since `after`. Memory keeps 500 |
| MCP `list_assessments` | `limit` 1 to 200 |
| MCP `list_types` | `limit` 1 to 200, default 40 |

## Layout lines

A line is at most 2000 characters. A drawing width is 80 to 1600 pixels.

## Names

A system slug and a type id are 1 to 40 small letters, digits and dashes. A system name is 1 to 80 characters.

## Rules

One proof runs at a time. A draft that reaches the `build` step takes minutes.

## Next

Errors that come from a limit are listed in [Errors](#/docs/errors).
