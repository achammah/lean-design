# Contributing

Issues and pull requests that improve the rules are welcome. This page covers four things: report a fault in a rule, propose a new rule, run the checks, and the licence of your contribution.

## Report a fault in a rule

Open an issue with the "Fault in a rule" form. Give:

- the rule id (for example `SPACE-1`) and the file in `rules/` that holds it;
- what the rule says, quoted or in short;
- what is wrong: the test gives the wrong answer on a page, two rules disagree, a threshold is off, a source is cited wrongly, or the wording is unclear;
- a page or a short snippet that shows it, if you have one.

## Propose a new rule

Open an issue with the "New rule" form first, so the idea is discussed before you write it. A rule needs:

- a rule sentence that a reader can follow without the rest of the library;
- an objective test with a number or a clear yes or no, never "make it clean";
- a wrong example and a right example;
- a source cited by book and page, never quoted at length (no run of 9 words or more from a book);
- a score ladder from 0 to 10 with a threshold at 5.

## Change a rule

The files in `rules/` are written by the Lean source in `lean/`. Do not edit `rules/*.md` by hand: the next build overwrites your edit. Change the source:

1. Find the rule in `lean/DesignRules/Lib/`. The helper `python3 -I tools/edit_rule.py show <RULE-ID>` prints each sentence of a rule with its address.
2. Write your change as an edit file and apply it with `python3 -I tools/edit_rule.py apply <edits.json>`. Add `--check` to see the result without writing. The header of `lean/tools/edit_rule.py` lists every operation (`replace`, `append`, `add-line`, `value`, `set-value`, `add-file`, `add-rule`, `add-section`). Every edit names where it comes from in `origin`.
3. Run the checks below, then regenerate the rule files.

Every number in a rule sentence is a named value with a unit, so a loose digit in a sentence is refused. Run the tool from the `lean/` folder.

## Run the checks before a pull request

Run these from the repository root.

| Check | Command | Needs | Result on a clean checkout |
|---|---|---|---|
| Proofs: no two rules contradict, every number is typed, every reference is real | `cd lean && lake build` | Lean toolchain named in `lean/lean-toolchain`, installed with `elan` | `Build completed successfully (41 jobs).` |
| No long quotes | `cd lean && python3 -I tools/check_quotes.py` | python3 | `RESULT: PASS, 0 quoted runs over 8 words` |
| Regenerate the rule files | `cd lean && lake env lean --run Main.lean ../rules` | Lean toolchain | `31 rule files written from the source, 271 rules, 271 rules with every number typed, 0 loose numbers` |
| Install script | `bash tests/install_test.sh` | bash | see below |
| Page measurer and hook | `bash tools/measure/test.sh` | node, python3, `playwright-core` with WebKit | see below |

After the regeneration, `git status` shows the rule files that your change touched and no others. `rules/DIGEST.md` and `rules/machine-made-marks.md` are kept by hand and are not generated.

Two checks do not pass on every machine, so compare with a clean checkout before you blame your change:

- `bash tests/install_test.sh` stops with `FAIL: source has 33 rule files, expected 29` on a clean checkout. The count inside the test is out of date. A change of yours is fine if it ends with the same line.
- `bash tools/measure/test.sh` needs the npm package `playwright-core` and its WebKit browser. Without them it prints `measure: cannot load playwright-core (set LEAN_PLAYWRIGHT)` and ends with `== 3 passed, 21 failed`. Install the package in your own environment to run it. Only a change to `tools/measure/` or `hooks/` needs it.

## Open the pull request

- One rule, or one fix, per pull request.
- Say which rule ids change and paste the last line of each check you ran.
- Fill in the pull request template.

## Licence of your contribution

By opening a pull request you agree that your contribution is licensed as the file it changes:

- Code (everything outside `rules/`): the MIT License, see `LICENSE`.
- Rule texts in `rules/`: the Creative Commons Attribution 4.0 International License (CC BY 4.0), see `LICENSE-RULES`.

Do not send text or code that you have no right to license this way. The rules cite books by page and do not reproduce them.
