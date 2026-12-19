# The layout line

A layout line is a short text that says how a part is laid out. The studio draws it and uses it to recognise the same layout on a screenshot.

## The pieces

| Piece | Meaning |
|---|---|
| `r( ... )` | A row: the pieces inside stand side by side |
| `c( ... )` | A column: the pieces inside stand one above the other |
| a name | One atom, for example `icon`, `title`, `body`, `button`, `link`, `avatar` |
| `!` after a name | The strongest piece of the line |
| `*3` after a piece | The piece repeats 3 times. A bare `*` means `*2` |
| `spacer` | Free room that pushes the groups apart |

Separate pieces with commas. Rows and columns nest as deep as the part needs. The names of the atoms are the ids of the type list: `GET /api/systems/lean/types?level=atom`.

## A row

```text
r(icon, title)
```

![A row with an icon and a title](/api/layout/draw.svg?line=r%28icon%2C%20title%29)

## A column

```text
c(title, body)
```

![A column with a title and a body](/api/layout/draw.svg?line=c%28title%2C%20body%29)

## Nesting

An icon, then two lines of words, then room, then a button. The title is the strongest piece.

```text
r(icon, c(title!, body), spacer, button)
```

![A record row](/api/layout/draw.svg?line=r%28icon%2C%20c%28title%21%2C%20body%29%2C%20spacer%2C%20button%29)

## Repeat

Three equal lines of a list.

```text
c(r(icon, title)*3)
```

![Three repeated rows](/api/layout/draw.svg?line=c%28r%28icon%2C%20title%29%2A3%29)

## Draw a line yourself

`POST /api/layout/draw` answers the drawing as SVG text. `GET /api/layout/draw.svg?line=...` answers an image you can put in a page.

```bash
curl -s http://127.0.0.1:8620/api/layout/draw -H "Content-Type: application/json" -d '{"line": "r(icon, c(title!, body), button)", "width": 320}'
```

```json answer
{"svg": "<svg ..."}
```

A line that cannot be drawn gets a plain sentence that says why.

```bash
curl -s http://127.0.0.1:8620/api/layout/draw -H "Content-Type: application/json" -d '{"line": "((("}'
```

```json answer
{"error": "The line is not an arrangement. Use letters and brackets, for example r(icon, c(title!, body), button)."}
```

The demo engine words this error itself. The real engine says which piece it could not read.

```bash
curl -s -o row.svg -w "%{http_code} %{content_type}\n" "http://127.0.0.1:8620/api/layout/draw.svg?line=r%28icon%2C%20title%29&width=240"
```

## Next

Add a type with a line: [Types](#/docs/types).
