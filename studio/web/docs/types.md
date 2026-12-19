# Types

A type is one kind of part, with a name, an atomic level and a layout line. The studio shows it as a drawing.

```json
{"id": "record-row", "system": "acme-ui", "level": "molecule", "name": "Record row", "kind": "list-item",
 "line": "r(icon, c(title!, body), spacer, button)", "note": "", "picture": null, "extends": null, "count": 0, "svg": "<svg ...>"}
```

| Field | Meaning |
|---|---|
| `id` | A slug made from the name. It is the file-safe identity |
| `level` | `atom`, `molecule`, `organism`, `template` or `page` |
| `name`, `kind`, `note` | The words for a person. `kind` groups types |
| `line` | The layout line. See [The layout line](#/docs/line) |
| `extends` | The type this one builds on |
| `count` | How many real screens hold it. It is 0 for your own types |
| `svg` | The drawing of the line. It is made when you read the type |

## List the types of a system

Use `limit` and `offset` to page, `level` to keep one level and `q` to search the name, kind and note. The built-in list holds about 1,900 types, so page it.

```bash
curl -s "http://127.0.0.1:8620/api/systems/lean/types?level=atom&q=eyebrow&limit=1"
```

```json answer
{"total": 1, "types": [{"id": "eyebrow", "system": "lean", "level": "atom", "name": "Eyebrow", "kind": "text", "count": 321, "readonly": true, "svg": "..."}]}
```

## Add a type

The line must draw. If it does not, the studio refuses it and says what is wrong.

```bash
curl -s http://127.0.0.1:8620/api/systems/acme-ui/types -H "Content-Type: application/json" -d '{"name": "Record row", "level": "molecule", "line": "r(icon, c(title!, body), spacer, button)", "kind": "list-item"}'
```

```json answer
{"id": "record-row", "system": "acme-ui", "level": "molecule", "name": "Record row", "kind": "list-item", "line": "r(icon, c(title!, body), spacer, button)", "count": 0, "svg": "..."}
```

A second type with the same id gets 409. You cannot add to `lean`: that gets 403.

## Change a type

Send only the fields you change.

```bash
curl -s -X PUT http://127.0.0.1:8620/api/systems/acme-ui/types/record-row -H "Content-Type: application/json" -d '{"note": "The row of a list of records"}'
```

```json answer
{"id": "record-row", "note": "The row of a list of records", "...": "..."}
```

## List your own types

A system that extends `lean` lists its own types first, then the inherited ones marked `"inherited": true`.

```bash
curl -s "http://127.0.0.1:8620/api/systems/acme-ui/types?level=molecule&limit=1"
```

```json answer
{"total": "...", "types": [{"id": "record-row", "system": "acme-ui", "note": "The row of a list of records", "...": "..."}]}
```

## Remove a type

```bash
curl -s -X DELETE http://127.0.0.1:8620/api/systems/acme-ui/types/record-row
```

```json answer
{"deleted": "record-row"}
```

## Next

- Write your own lines: [The layout line](#/docs/line).
- Let the studio propose one from a picture: [Read a line from a picture](#/docs/read).
