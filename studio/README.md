# Lean Design Studio

You give it a screenshot. It frames every part, names the screen, scores it from 0 to 100 against the Lean design rules, and lists every change that would help, each with its place and its rule. You fix, give the new screenshot, and watch the score move. A person uses the screens; an agent (Claude Code, Cursor) uses the HTTP API or MCP. Both get the same result, because they call the same functions.

## Run it

```
./run.sh
```

It makes `.venv`, installs the packages, and starts on port 8620 (the next free port if that one is taken). It prints the address and the line that connects Claude Code:

```
claude mcp add --transport http lean-design http://127.0.0.1:8620/mcp
```

Needs Python 3.12. Without a Gemini key it still starts; `GET /api/health` says what is off. Put the key in `GEMINI_API_KEY`, or in `gemini.key` in the folder `~/.lean-design` (another folder: `LEAN_KEYS_DIR`).

## Prove it

```
cd studio && .venv/bin/python -m pytest tests/server -q
```

No outside call is made. The tests check every route and its refusals, a foreign web page, token mode, a stream that ends with `done`, a bad picture, and a real MCP client (in process, over HTTP and over stdio).

By hand, with the server running:

```
curl -s -F file=@screen.png "http://127.0.0.1:8620/api/assess?stream=1"
```

The last line is `{"done": {...}}`: the full assessment.

## Connect an agent

- Claude Code: the `claude mcp add` line above. Over a deployed server, add `--header "Authorization: Bearer $LEAN_TOKEN"`.
- Any other client with stdio: command `python -m server.mcp`, working folder `studio/`.
- Tools: `assess_screen`, `get_assessment`, `list_assessments`, `list_rules`, `get_rule`, `check_rule`, `save_rule`, `list_types`, `draw_layout`, `add_type`. `assess_screen` takes `image_base64`, or `path` (only when the studio runs on your machine), or `assessment_id` to read an old picture again. With `with_picture: true` you also get the picture with the frames boxed and numbered.
- The loop, as the server tells every agent: assess, fix the improvements in order, render again, assess again, compare the score.

## Deploy it

```
docker build -f studio/Dockerfile -t lean-design .        # from the repository root
docker run -p 127.0.0.1:8620:8620 -e LEAN_TOKEN=choose-a-long-secret -e GEMINI_API_KEY=... \
  -v lean-data:/srv/repo/studio/data -v "$PWD/studio/models:/srv/repo/studio/models" lean-design
```

- `LEAN_TOKEN` set: every `/api` and `/mcp` call needs `Authorization: Bearer <token>` (except `/api/health`, so a health check works). The page signs in once with `POST /api/session`, which sets a cookie that counts as the header. Never open the studio to a network without it.
- No token: it answers only to `localhost` and `127.0.0.1`, and refuses a page from another site (DNS rebinding included).
- The image starts with no key and no Lean. `/api/health` lists what is off. Without Lean, rules can be read, but a rule cannot be proved or saved. Without a Gemini key, the model naming and judging are off. Without `models/frames.onnx`, the frame finder is off.
- Data (`data/`) is the volume. Keys are never in an answer or a log.

## Where things are

| Path | What |
|---|---|
| `server/app.py` | the routes |
| `server/service.py` | the functions both the routes and the MCP tools call |
| `server/mcp.py` | the MCP tools and their descriptions |
| `server/ports.py` | the one place that knows if the engine and rules service are real |
| `server/fake.py` | the demo stand-in, built from a real old result; says `"demo": true` |
| `server/security.py` | token, Host, Origin, upload size |
| `server/atlas.py` | the built-in `lean` types, read from `app/data/atlas.js` |
| `server/calllog.py` | the log of agent and program calls (memory only) |
| `data/` | assessments, systems, settings (never in git) |
| `docs/SERVER.md` | the details of the interface |

## What is not built

- Accounts, teams, billing, training a model.
- One server process; the history is files on disk, not a database.
- The Docker image is not built in the tests of this repository. Treat it as untested until it is built.
