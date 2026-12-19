# Lean Design docs

Lean Design Studio judges a screenshot of a screen against the Lean design rules. It frames every part, names the screen, gives a score from 0 to 100 and lists every change that would help.

Each change comes with its place on the screen, the rules it serves and the one thing to do. You fix the screen, send the new screenshot and watch the score move.

## Three ways in

| Way | For | Start with |
|---|---|---|
| The screens | A person who builds screens | Open the studio in the browser |
| The HTTP API | A script or a program | [Quickstart](#/docs/quickstart) |
| MCP | An agent such as Claude Code or Cursor | [Connect an agent](#/docs/connect) |

All three call the same functions on the server. A person and an agent who send the same picture get the same result.

## What you get back

- A score from 0 to 100, and five marks out of 3: bar, clear, order, calm and craft.
- Every frame found, with its name, its place and the parts inside it.
- A tally of the rules: broken, partly kept, kept and not visible.
- A ranked list of improvements. Every broken or partly kept rule belongs to one of them.

Read [The result](#/docs/result) for every field.

## What it does not do

- It does not change your code. Your agent or you make the change.
- It does not keep accounts, teams or billing.
- It does not train models.

## Where to go next

- Run it and get a first result: [Quickstart](#/docs/quickstart).
- Give an agent the studio: [Connect an agent](#/docs/connect).
- Look up a route or a tool: [HTTP API](#/docs/api) and [MCP tools](#/docs/mcp).
- Read these pages as plain text: `/llms.txt` lists them, and `/docs/<page>.md` serves each one.
