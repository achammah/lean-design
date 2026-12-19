# Send a screen

`POST /api/assess` reads one picture and answers one assessment. A reading takes 10 to 40 seconds with the real engine. Use the [live events](#/docs/stream) to watch it, and read [How a screen is judged](#/docs/judged) for what happens inside.

A reading needs a Gemini key: yours, or the studio's. Without one the answer is 402. See [Your Gemini key](#/docs/key).

## Four ways to send the picture

Send exactly one of them. Sending two is refused.

| Way | How |
|---|---|
| A file | Multipart form, field `file` |
| The bytes | The raw body, with a picture content type |
| Base64 | JSON `{"image_base64": "..."}`, plain or as a `data:` URL |
| A path | JSON `{"path": "/full/path/screen.png"}`, only on your own machine without a token |

A fifth way reads an old picture again: JSON `{"assessment_id": "..."}`.

## A file

```bash
curl -s -F file=@screen.png http://127.0.0.1:8620/api/assess
```

```json answer
{"id": "1217-135046-da39", "score": 65.9, "device": "desktop", "size": [1200, 800], "screen": {"id": "p-records", "name": "Work list of records", "...": "..."}, "...": "..."}
```

## The raw bytes

```bash
curl -s --data-binary @screen.png http://127.0.0.1:8620/api/assess
```

```json answer
{"score": 65.9, "system": "lean", "...": "..."}
```

## Base64

```bash
B64=$(base64 < screen.png | tr -d '\n')
curl -s http://127.0.0.1:8620/api/assess -H "Content-Type: application/json" -d "{\"image_base64\": \"$B64\"}"
```

```json answer
{"score": 65.9, "...": "..."}
```

## A path

The path must name a picture file: png, jpg, webp, gif, bmp or tiff. Any other file is refused.

```bash
curl -s http://127.0.0.1:8620/api/assess -H "Content-Type: application/json" -d '{"path": "/path/to/screen.png"}'
```

```json answer
{"score": 65.9, "...": "..."}
```

## Read an old picture again

The studio keeps every picture it assessed. This reads one again with the current rules and models. It makes a new assessment with a new id.

```bash
curl -s http://127.0.0.1:8620/api/assess -H "Content-Type: application/json" -d '{"assessment_id": "<id>"}'
```

```json answer
{"score": 65.9, "...": "..."}
```

## Query parameters

| Parameter | Meaning |
|---|---|
| `stream=1` | Answer as live events, one JSON object per line |
| `after=<id>` | The id of the assessment this one follows. See [Follow](#/docs/follow) |
| `system=<slug>` | The atomic system whose types name the parts. Default `lean` |
| `writer=<model>` | The model that writes the improvements. Default from the settings |
| `page_width=<px>` | The width of the page in CSS pixels when the picture was taken, 100 to 20000. Also accepted as a JSON field |

## The width of the page

Say how wide the page was when you took the screenshot, if you know it. The result records it as `page_width`, and an engine that can use it receives it.

```bash
curl -s -F file=@screen.png "http://127.0.0.1:8620/api/assess?page_width=1440"
```

```json answer
{"page_width": 1440, "score": 65.9, "...": "..."}
```

## What happens to the picture

- A picture wider than 2000 pixels is made 2000 wide. The studio also keeps a 720 pixel copy for lists.
- A transparent picture is put on white.
- A file that is not a picture, an empty file and a picture of more than 100 million pixels are refused with a plain sentence.

See [Limits](#/docs/limits) and [Errors](#/docs/errors).
