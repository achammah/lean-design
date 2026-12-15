<p align="center"><img src="assets/logo.svg" width="96" alt="Lean Design"></p>

# Lean Design

One accent. Nothing extra.

198 design rules for screens. Your agent reads the fitting ones before it draws. It checks the page against them before you see it.

## Install

```
git clone https://github.com/achammah/lean-design
bash lean-design/install.sh --project
```

That copies the skill and its rules into `.claude/skills/lean-design/` of the current folder. Use `--home` for `~/.claude/skills/lean-design/`. It refuses to overwrite without `--force`.

## What is inside

- `rules/`: 25 rule files. Each rule has an objective test and a threshold.
- `skill/lean-design/SKILL.md`: the skill. Read the fitting files, walk each test, write `<page>.rules.md`.
- `lean/`: the Lean proofs. The 198 rules are proved consistent in Lean. The `lake build` of this folder is the proof; the claim is only what that build checks.
- `app/`: the app that browses the rules.
- `hooks/`: an optional hook. It reminds the agent to run the check after a screen file is written.

## How it works

The agent reads. It draws. It walks each rule's test on the page. It fixes what fails. It writes one line per rule: met, fixed, not on this screen, or the person's own word. The person's word wins.

## Credits

The rules draw on published design books. They are cited by page. They are not quoted.

## Licences

Code: MIT, see `LICENSE`. Rule texts under `rules/`: CC BY 4.0, see `LICENSE-RULES`. Copyright Lean Design contributors.
