# Design rules and their Lean proofs

This folder holds the design rule library as a Lean 4 project. The rule files in `../rules/` are
written from it, so the proofs and the text cannot drift apart.

## What the proofs check

- No two rules contradict each other: the numbers that rules state about the same thing are
  compared in `DesignRules/Checks.lean` (`value_conflicts`), and the build fails when a conflict
  appears that `DesignRules/Facts.lean` does not list.
- Every number is typed: each number in a rule sentence, test or score ladder is a named value with
  a unit and a scope, and `Main.lean` refuses to write the rule files while a finished rule still
  holds a number as loose words.
- Every link points to a real rule: a reference from one rule to another is a rule identifier, so a
  link to a rule that does not exist does not compile.

Sources are cited by book and page. The rule text never reproduces a book sentence of nine words
or more; `python3 -I tools/check_quotes.py` scans `../rules/*.md` and every `.lean` file and
prints `RESULT: PASS, 0 quoted runs over 8 words` when that holds.

## Build

```
lake build
```

Needs the Lean toolchain named in `lean-toolchain` (install it with `elan`).

## Regenerate the rule files

```
lake env lean --run Main.lean ../rules
```

This writes the 31 rule files into `../rules/` (270 rules, 0 loose numbers).

## Layout

- `DesignRules/Lib/*.lean`: one file per rule file, holding the rules.
- `DesignRules/Values.lean`, `Facts.lean`, `Ids.lean`, `Basic.lean`: values, facts, identifiers and the rule types.
- `DesignRules/Checks.lean`: the theorems.
- `DesignRules/Origins.lean`: where each later change comes from.
- `tools/check_quotes.py`: the quote scan above.
- `tools/public_citations.py`: the one-time script that turned book quotes into citations.
