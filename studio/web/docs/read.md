# Read a line from a picture

Instead of writing a line, give the studio a picture of one part. It proposes the line, a kind and a name. You check them, then add the type.

```bash
curl -s -F file=@screen.png "http://127.0.0.1:8620/api/layout/read?level=organism"
```

```json answer
{"line": "r(icon, c(title!, body), button)", "kind": "list-item", "name": "Row with icon, two lines and a button", "p": 0.5}
```

| Field | Meaning |
|---|---|
| `line` | The proposed layout line |
| `kind` | The kind of part |
| `name` | A name for the type |
| `p` | How sure the studio is, from 0 to 1 |

## The level

`level` is `atom`, `molecule`, `organism`, `template` or `page`. The default is `organism`. It tells the studio how big the part in the picture is. An unknown level gets 400.

## The picture

Crop the picture to the one part. A whole screen gives a line for the whole screen, which is rarely what you want. The same size and format limits apply as for [Send a screen](#/docs/assess).

You can send the picture as a file, as raw bytes or as JSON with `image_base64`.

## Then add it

1. Draw the line to see that it matches the part: [The layout line](#/docs/line).
2. Fix the line by hand if a piece is wrong.
3. Add the type to your system: [Types](#/docs/types).

The demo engine always answers the same line. The real engine reads the picture.
