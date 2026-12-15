# Reminder hook

Optional. After the agent writes or edits a screen file (`*.html`, `*.css`, `*.tsx`, `*.jsx`, `*.vue`, `*.svelte`), the hook adds a short reminder to run the Lean Design check. It stays quiet when `<page>.rules.md` (same folder, same name, `.rules.md`) is newer than the page.

It needs `python3`. It never blocks a tool call.

## Wire it

Copy `remind-rules.py` to `.claude/hooks/` and add this to `.claude/settings.json`:

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          { "type": "command", "command": "python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/remind-rules.py\"" }
        ]
      }
    ]
  }
}
```

## Try it

```
echo '{"tool_input":{"file_path":"/tmp/x/page.html"}}' | python3 remind-rules.py
```

It prints a JSON reminder. Create `/tmp/x/page.rules.md` after the page and it prints nothing.

# Measure hook

`check-measures.py` is a second hook for `*.html` files. After a Write or Edit it runs the measurer in `../tools/measure/` (WebKit, headless) and **blocks** when a measured rule fails: off-scale spacing, emoji, a two-colour title, low contrast, small tap targets and the others listed in `tools/measure/README.md`.

It needs `python3` and `node` with `playwright-core`. It never blocks when node or the browser is missing: it prints that the page was not measured.

An exception needs the person's words. Add them to `<page>.design.json`:

```json
{ "exceptions": { "emoji": "Owner: the rocket stays, it is the launch page" } }
```

An exception without words is ignored. Wire it next to the reminder hook in `.claude/settings.json` (same `PostToolUse`, matcher `Write|Edit`, command `python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/check-measures.py"`). If you copy the script away from this repo, set `LEAN_MEASURE` to the path of `measure.mjs`, and `LEAN_PLAYWRIGHT` if `playwright-core` is not importable by name.

Try it: `echo '{"tool_input":{"file_path":"/abs/path/page.html"}}' | python3 check-measures.py`
