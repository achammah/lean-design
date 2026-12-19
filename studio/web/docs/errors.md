# Errors

Every error is JSON with one key, `error`. The value is one plain sentence that says what to do.

```json
{"error": "This file is not a picture the studio can read. Send a PNG, JPEG or WebP screenshot."}
```

In a live stream, a failure ends the stream with `{"error": "...", "status": 502}` instead of `done`.

## Statuses

| Status | Meaning | What to do |
|---|---|---|
| 400 | The input is wrong: a bad picture, a bad line, a bad field | Read the sentence and change the input |
| 401 | The studio needs its token | Send `Authorization: Bearer <token>` or sign in |
| 402 | A reading needs a Gemini key and there is none | Save your key or send `X-Gemini-Key`. See [Your Gemini key](#/docs/key) |
| 403 | Refused: a foreign `Origin` or `Host`, a `path` in token mode, a change to `lean` | Call from your own program, or use another input |
| 404 | There is no such assessment, rule, system or type | List them and use an id that exists |
| 409 | The thing exists already | Pick another name or change the existing one |
| 413 | The upload is larger than 25 MB | Save the picture smaller |
| 422 | The request is not valid JSON of the expected shape | Check the field the sentence names |
| 502 | The engine failed during a reading | Try again. If it repeats, read `GET /api/health` |
| 503 | Lean is not installed, so a rule cannot be proved | Install Lean, or only read rules |

## A bad picture

```bash
curl -s http://127.0.0.1:8620/api/assess --data-binary "this is not a picture"
```

```json answer
{"error": "This file is not a picture the studio can read. Send a PNG, JPEG or WebP screenshot."}
```

## Nothing sent

```bash
curl -s http://127.0.0.1:8620/api/assess -H "Content-Type: application/json" -d '{}'
```

```json answer
{"error": "Send a picture: the file itself, image_base64, a path (local mode), or assessment_id of an earlier reading."}
```

## Not found

```bash
curl -s http://127.0.0.1:8620/api/assessments/nope
```

```json answer
{"error": "There is no assessment 'nope'. List them with list_assessments."}
```

## A foreign page

```bash
curl -s -H "Origin: https://evil.example" http://127.0.0.1:8620/api/health
```

```json answer
{"error": "A page from another site may not call the studio. This call was refused."}
```

## Already there

```bash
curl -s http://127.0.0.1:8620/api/systems -H "Content-Type: application/json" -d '{"name": "Acme UI"}'
```

```json answer
{"error": "A system called 'acme-ui' exists already."}
```

## In MCP

A tool that fails answers with `isError` set and the same sentence as text. Some tools, such as `draw_layout` and `list_types`, answer `{"error": "..."}` as their result instead, so the agent can read the sentence and try again.

```mcp
draw_layout
{"line": "((("}
```

```json answer
{"error": "The line is not an arrangement. Use letters and brackets, for example r(icon, c(title!, body), button)."}
```

## Keys and secrets

No error holds a key or a token. If a model service rejects its key, the sentence says the reading failed, never the key.
