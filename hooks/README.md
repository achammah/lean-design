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
