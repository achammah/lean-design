<p align="center"><img src="assets/banner-2.gif" alt="Lean Design: one screen drawn, checked against the rules, fixed and passed, then back to the draft." width="100%"></p>

<p align="center">
<a href="#install">Install</a> ·
<a href="#how-it-works">How it works</a> ·
<a href="#whats-inside">What's inside</a> ·
<a href="#the-proof">The proof</a>
</p>

**Lean Design gives your Claude agent taste it can check.** Before it draws a screen, it reads the rules that fit that screen. Before it shows you the page, it walks each rule's test and fixes what fails.

- **296 rules in 29 subjects:** colour, type, spacing, hierarchy, tables, forms, motion, empty states and more.
- **Every rule is testable:** each one has an objective test and a threshold, never a vague "make it clean".
- **Proven consistent:** the rules are written in Lean 4, and the build proves that no two rules contradict.

## Install

```bash
git clone https://github.com/achammah/lean-design
bash lean-design/install.sh --project
```

This copies the skill and its rules into `.claude/skills/lean-design/` of the current folder. Use `--home` to install it for every project, in `~/.claude/skills/lean-design/`. The script refuses to overwrite an earlier install without `--force`.

Then ask your agent for any screen. The skill starts on its own.

## How it works

1. **Read.** The agent picks the rule files that fit the screen: a pricing page reads hierarchy, colour and copy; a data screen reads tables and money.
2. **Draw.** It designs the page.
3. **Check.** It walks each rule's test on the page and fixes what fails.
4. **Report.** It writes `<page>.rules.md`, one line per rule: met, fixed, not on this screen, or your own word.

Your word always wins over a rule.

## What's inside

| Folder | What it holds |
|---|---|
| `rules/` | The 32 rule files, generated from the Lean source, and `machine-made-marks.md`, the 35 marks of a default look |
| `skill/lean-design/` | The Claude Code skill |
| `lean/` | The Lean 4 source and its proofs |
| `app/` | A local app to browse the rules, with one animation per rule |
| `hooks/` | An optional hook: it reminds the agent to run the check after it writes a screen file |
| `tools/measure/` | The measuring check: opens a page in a headless browser and measures spacing, type, contrast, edges, tap targets and emoji; `hooks/check-measures.py` blocks a page whose measures fail |
| `assets/banner/` | The banner animation: `motion.html?play` plays it live; `make-gif.mjs` renders it to `assets/banner-2.gif` |

To browse the rules, serve the app folder and open it: `cd app && python3 -m http.server 8000`, then http://localhost:8000.

## The proof

`cd lean && lake build` checks the whole library. It proves three things, and only these: no two rules give opposite answers for the same case, every threshold has a type and a unit, and every reference points to a real rule. It does not prove that a page following the rules is beautiful. Your eye still judges that.

## Contributing

To report a fault in a rule, propose a new rule or send a change, read `CONTRIBUTING.md`.

## Credits

The rules draw on published design books. They are cited by page and never quoted.

## Licences

Code: MIT, see `LICENSE`. Rule texts in `rules/`: CC BY 4.0, see `LICENSE-RULES`.
