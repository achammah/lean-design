# Connect an agent

The studio speaks MCP, the protocol that lets an agent call tools. Two doors lead to the same eleven tools: streamable HTTP at `/mcp`, and stdio for a program the client starts itself.

## Claude Code

Start the studio, then add it. `run.sh` prints this exact line with the right port.

```sh
claude mcp add --transport http lean-design http://127.0.0.1:8620/mcp
```

A studio with a token needs the header too.

```sh
claude mcp add --transport http lean-design https://studio.example.com/mcp --header "Authorization: Bearer $LEAN_TOKEN"
```

Start a new Claude Code session. Ask it to assess a screenshot. It sees the tools `assess_screen`, `get_assessment` and nine more.

## Online, with a token of your own

An online studio closes `/mcp` to visitors. Sign in, open Connect in the top bar and press Create token.

The token starts with `ld_`, is about 220 characters long and is shown once. It survives updates of the studio. Every call that carries it acts on your account only: your readings, your key, your copies of rules and your own systems. It never changes the studio's rules.

```sh
claude mcp add --transport http lean-design https://studio.example.com/mcp --header "Authorization: Bearer ld_YOUR_TOKEN"
```

The same token works for the API. Signing out ends the sign-in a token was made in, and the token with it. Make a new one then.

```bash
curl -s http://127.0.0.1:8620/api/account/tokens
curl -s http://127.0.0.1:8620/api/account/tokens -H "Content-Type: application/json" -d '{"name": "Claude Code"}'
curl -s -X DELETE http://127.0.0.1:8620/api/account/tokens/<id>
```

```json answer
{"error": "Accounts are not set up on this studio."}
```

## Cursor

Add the studio to `~/.cursor/mcp.json`, or to `.cursor/mcp.json` in a project.

```json
{"mcpServers": {"lean-design": {"url": "http://127.0.0.1:8620/mcp"}}}
```

For a studio with a token, add the header.

```json
{"mcpServers": {"lean-design": {"url": "https://studio.example.com/mcp", "headers": {"Authorization": "Bearer YOUR_TOKEN"}}}}
```

## Any other client

Point the client at `http://127.0.0.1:8620/mcp`. This Python program uses the official `mcp` package. It lists the tools.

```python run
import asyncio
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

async def main():
    async with streamable_http_client("http://127.0.0.1:8620/mcp") as (read, write, _):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            tools = await session.list_tools()
            print(init.serverInfo.name, [t.name for t in tools.tools])

asyncio.run(main())
```

The server sends instructions to every client when it connects. They are on the page [The fix loop](#/docs/fix-loop).

## Stdio

A client that starts its own server process uses stdio. Run it from the `studio` folder.

```sh
cd studio && .venv/bin/python -m server.mcp
```

In a client configuration, give the command, the arguments and the working folder.

```json
{"mcpServers": {"lean-design": {"command": "/path/to/studio/.venv/bin/python", "args": ["-m", "server.mcp"], "cwd": "/path/to/studio"}}}
```

The stdio server runs on your machine, so it accepts `path` for a picture file. The HTTP server accepts `path` only without a token.

## Test the connection

Ask the agent to call `list_assessments`. An empty list is a good answer: the studio is there and has no history yet.

## Next

- Every tool: [MCP tools](#/docs/mcp).
- The token and the cookie: [Access](#/docs/access).
