# Rules service: read, edit and add a rule, with the Lean proof as the gate

Package `rulesvc` (in `studio/rulesvc`). The Lean source in `lean/` is the only truth. A rule is saved only when the whole Lean proof passes on it.

## Reading (no Lean needed)
- `list_rules()` returns one card per rule: `id, title, subject, subject_name, weight (1 to 3), sentence, wrong, right, test, has_animation`.
- `get_rule(id)` returns the card, the whole text (`rule, grounding, test, wrong, right, crop, score, full`) and `source`: the sentences of the rule with their marks, as the Lean file holds them. A draft that edits a sentence starts from `source`.
- `subjects()` returns the rule files as subjects: `id` (the file name without `.md`), `name`, `count`.
- `quantities()` returns the things a number can measure. Two numbers on the same thing are compared.

All reads come from `rules/*.md` and `app/scenes`. The repository is `$RULESVC_REPO`, or the folder above `studio/`.

## The draft
```
{"id": "NAV-14" | null, "subject": "navigation-and-orientation", "title": "...", "rule": "...", "test": "...", "wrong": "...", "right": "...",
 "weight": 1|2|3, "refs": ["NAV-1"], "author": "name",
 "values": [{"id": "footGapMin", "op": "≥|≤|=|range", "n": [24], "unit": "px", "quantity": "<an existing quantity or a new name>", "scope": "any|appScreen|page|phone"}]}
```
- `id` set: an edit. A field the draft leaves out, or returns unchanged, is kept. So are the grounding, the crop, the score ladder and the weight.
- `id` null: a new rule. It takes the next free id of the subject (the last prefix of that file), a grounding line that names its author and the date, a score ladder made from its test (0: the wrong example applies; 5, the pass line: the test holds; 10: the right example is met), and the weight asked.
- A number is never plain words. Define it in `values` (a name, a sign, the figures, a unit) and write `{footGapMin}` where it stands in a sentence. The sentence then shows "at least 24 px". Plain digits in a rule, a test or a ladder fail at step `numbers`. A number with no unit fails there too.
- A link to another rule is `{{ref NAV-1}}` in the words, or an id in `refs`. An id that does not exist fails at step `references`.
- Two numbers contradict when they have the same `quantity`, their scopes overlap and they say different things. Pick the quantity from `quantities()`; a new name makes a new thing that nothing else measures.

## Checking and saving
`check(draft, emit)` copies `lean/` with its build (a clone, no disk), writes the draft there as Lean source, and reports each step through `emit` and in `Proof.steps`:

| step | what it checks |
|---|---|
| `write` | the draft can be written as source (the rule exists, a new rule has its fields) |
| `numbers` | every number is a named value with a unit; no digit in plain words; the rules compile; the generator accepts them |
| `references` | every link points to a rule that exists |
| `contradictions` | no two numbers on the same thing disagree. The pairs come from the definitions of `lean/DesignRules/Checks.lean` (`overlap`, `clash`, `conflicts`), copied word for word and run on all values; the proof's own theorem `value_conflicts` then states the list |
| `build` | the whole Lean proof (`lake build`) passes, and the rule files can be written |

A step stops the check at the first failure. A contradiction names the pair in `Proof.conflicts`: `{"rule": "NAV-14", "with": "LAY-15", "why": "This says at most 1 columns; LAY-15 says at least 2 columns. Both set the tablet columns on any screen, so both cannot hold."}`. The raw Lean text is only in `Proof.log` (the last 40 lines). `Proof.seconds` is the time of the check.

The copy is deleted at the end. Nothing in the real source changes.

`save(draft, emit)` does the same check under a lock file (one writer at a time; a second save waits). Only on a pass it writes the changed Lean files, regenerates `rules/*.md`, `rules/DIGEST.md`, `app/data/rules.js` and `app/data/rules-new.js`, and leaves the commit to the person. It returns `{"saved", "proof", "rule", "files"}`. A failed check, or a failed write (the files are put back), leaves `git status` as it was. After a save, the real `lean/.lake/build` is replaced by the build that just passed, so the next check starts warm.

## Several drafts at once
`check` and `save` take a draft, a list of drafts, or `{"drafts": [...]}`. All drafts are written into one copy and proved once: all are written or none. Two new rules of one subject take two ids in a row. `Proof.rules` and `save()["rules"]` name every rule written. A value that the library already holds and the draft did not change is not judged again; a count may have an empty unit (`"count": true`). A draft value that names an existing value id with other figures changes that value (the way to change the number of the other rule). Changing the figure of one limit alone is refused when another rule says another figure for the same thing: the change set must carry every rule that says it (that is what the `theirs` way of `draft()` offers).

## A rule checked while it is written: `draft(drafts, emit, cancelled)`
Five lines, each sent through `emit` as soon as it is known (contract part C):
1. `limits`: read by code from `drafts[0]["rule"]`: at least, at most, exactly, between, under, over, no more than, "N px or more"; units px, %, s, ms, words, rows, times, to 1. Two limits in one sentence give two. Each has `at` (the span of its words). Whole numbers only: a fraction of seconds becomes ms.
2. `measures`: which known quantity each limit measures.
3. `near`: the other rules, as a hint with `p`: `against` (asks the opposite), `same`, `touches`. `against` and `same` need 0.4; `touches` needs 0.7; at most 8 are sent, `against` and `same` first.
   Lines 2 and 3 are ONE text-only request to the decision model (the engine's own client, `engine/vision.py`): one choice question for each limit (up to 70 candidate quantities and "none") and three yes/no questions for each other rule.
4. `lean`: proof, not a hint. The proof's word for a clash (`Checks.lean` `clash`): the same quantity, scopes that overlap, not linked by `refines`, a different `forms` or `rel`, both norms (or both sets). Two limits that can hold at once ("under 6 words" and "1 to 6 words") are still a clash for the proof: `draft()` sends them in `compatible`, not in `clashes`, and the full proof (`check`) keeps the proof's word, so they must be saved as a named exception. The clash check of `lean/DesignRules/Checks.lean` (its own `clash`, copied word for word) run on the limits that have a quantity, against every value of the library, with no full build, in a warm copy of the library kept between calls. `{"ok": bool|null, "clashes": [...]}`; `ok` is null when no limit could be matched to a quantity, so nothing was compared. A clash card: `{rule, with, mine, theirs (with "also": the other values of that rule it clashes with), why, ways}`. `ways` are change sets (`theirs`: change the other rule to this limit; `mine`: take their limit; `case`: this limit is a named exception of theirs). Each way is proved by the same quick check before it is offered; a way that itself clashes is not offered.
5. `still` (between `near` and `lean`): `{"p", "shows", "note"}`, from one more question of the same request: can a still picture show the rule at all? When not, `note` is "needs the running page"; the draft then carries `"seen": "running"`, the rule's grounding says so, and the engine never asks it of a picture.
6. `done`: `{"seconds"}`.

Without a key the decision request fails: `measures` and `near` come empty, `lean` says it compared nothing, and the lines still arrive.

## A rule without an entry
`engine/rules/__init__.py`: a rule of the library that has no entry in `engine/rules/` is asked from its own words: the `rule` sentence is the question, `right` the yes, `wrong` the no. The rule list of the engine is read once (`all_rules()` is cached); a running server picks a saved rule up at its next start, or after `all_rules.cache_clear()` and `engine/build_data.py`.

## Time: what the last step builds
The step `build` is `lake build` of the whole library in the copy. After a change in one rule file only that file, `All` and `Checks` build again; `Checks.lean` imports every rule, so it always builds again. The profiler on `lean/DesignRules/Checks.lean` shows:
- 13 theorems; `value_conflicts` and `every_value_cited` take 89% of the time; the other eleven take about 11% together.
- `value_conflicts` tries every pair of the 704 values in the kernel (about 248,000 pairs). It depends only on `Values.lean` and `Facts.lean`.
- `every_value_cited` asks, for each of the 704 values, if some rule cites it. It depends on the citations of all rules.
- Three ways to write the second theorem in the kernel (as it stands, with the list named, with the check in a function of the list) take the same time. The kernel does not share the list between the 704 asks.
What the service does: it builds `DesignRules.All` first (the numbers step), starts the `Checks` build at once beside the quick steps (numbers, references, contradictions), writes the rule files once, and stops the long build when a quick step fails. On a title-only change the quick steps are a small part of the time; the rest is the `Checks` build, and on a busy machine the wall time is mostly waiting for the machine (the CPU time of the whole check is about 79 s).
What stays: both theorems run again on every save. On a quiet machine the check takes about its CPU time (80 s); 60 s needs a change in `lean/DesignRules/Checks.lean`: keep `value_conflicts` in its own module that imports only `Values` and `Facts`, so that an edit of a sentence does not run it again, and prove the citations of each rule file in that file's module with an explicit list, so that `every_value_cited` only joins 31 short lists.

## Tests
`python3 -m pytest studio/tests/rulesvc -s` (Python 3.12 with pytest). They run on a copy of `lean/`, `rules/` and `app/` in a temporary git folder; the real files are never written.

## Sentences of `conditions(rid)`: what a shop owner would not understand
Classes of faults in the sentences, and the form that avoids each (checked on 60 sentences, 3 of each of the 20 rules with the most values):
1. A decimal or a ratio written as "4 × 5 × 1 :1": the figure is the value's own citation in the words ("4.5:1", "14 pt").
2. A font size read "high and wide": text sizes read "Text is under 18 px".
3. A share that is no contrast read "against its ground": the contrast form needs a ratio ("n:1"); other shares use the variable's plain name.
4. A time read "A screen on any screen takes within 80 ms": times use the plain name ("Delay between the items of a stagger: within 30 to 80 ms").
5. A distance or a size for a part that is not a target (a page slide, a chart stroke, a viewport): "Two pages stand 60 px apart" and "A chart is within 1.5 to 2 px wide" use the plain name; only buttons, controls, targets, cards, rows, icons, fields, headings, labels, links, tabs and items read as distances, and only boxes, bars, icons, cards and the like read as sizes.
6. "between 60 to 85%" reads "within 60 to 85%"; "A icon" reads "An icon".
Kept as they are: the plain-name form puts the variable name first ("Weights on one card: at most 2"), which reads well but not like a sentence; 3 of the 60 are null (a set of hue angles, an ink colour that is never used, a soft ring).

## The faster proof
`Checks.lean` is split in two. `DesignRules/ValueChecks.lean` takes `chains_end` and `value_conflicts` with the definitions they need (`overlap`, `root`, `clash`, `conflicts`, ...). It imports only `Values` and `Facts`, so a change of the words of a rule does not run it. `Checks.lean` keeps the rest, and `every_value_cited` is proved from a written-out list of the cited values (`citedList`, proved equal to `cited allRules` once by `cited_list`): the kernel does not share a closed term, so the plain statement computes `cited allRules` 704 times. The statements are those of an unsplit file; no `sorry`, no axiom beyond `propext`. The service rewrites `citedList` after every change of the rules (`refresh_cited`), and reads the clash definitions from both files. A change of words only takes about 35 s of CPU (97 s without the split). A change of one figure takes about 94 s of CPU, because `value_conflicts` runs again (97 s without the split). A 60 s target holds for words on a quiet machine, not for a figure: `value_conflicts` alone needs about 50 s of CPU.

## Sentences of `conditions()`: written for each value, residual by class
`rulesvc/sentences.py` asks a text model once for a template of each of the 704 values (`rulesvc/sentences.json`, cost about $0.17). The model sees the value's plain name, its sentence, the sign word, the figure as the words write it, the place, and the rule's own words around the figure. It writes a sentence with the blanks {sign} and {value}; the code fills them, so the model never writes a number. A template that has a colon, a bracket, fewer than four words, or a loose digit is refused and asked again. A new value without a template falls back to the pattern sentences of `conditions.py`. Rewrite one value: remove its key from `sentences.json` and run `PYTHONPATH=. python3 -m rulesvc.sentences`.
Residual over the 736 conditions of the 189 rules, by class: 1 no sentence: 0 · 2 label with a colon: 0 · 3 fault threshold written as a requirement: the model reads the rule's words and writes "It is a fault when ..." (not counted by code) · 4 "Text is ..." without a kind of text: 0 · 5 a drift read as a distance: not counted by code · 6 small: "2/3+" and "positions 3 through (n−2)" remain, because they are the figure as the words write it.
A test fails on a None sentence, a colon, "Text is" for a measure that is not text, a sentence of fewer than four words, and two sentences of one rule that differ only in the figure.

## Section F: a rule with exact parts and a proof that every case is covered (`rulesvc/cases.py`)
`parts()` gives the elements (the 71 atlas parts plus the parts of a screen that the measures name), the 598 measures (plain name, plain sentence, unit, elements, and how the tool checks it: `measured` when an engine rule has a measuring function for it, `asked` when the decision model is asked, `not on a picture` when no still picture can show it) and the four families of cases. `form(sentence | rule id)` gives a Form. `coverage(measure)` names, for each device, input and screen, the rule that speaks for it today. `prove(forms, emit)` sends five lines: `parts` (the measure exists for the parts, the unit fits), `cases` (the kernel counts: every case that the rule claims has exactly one limit, gaps and doubles named, with a fill), `clash` (the proof's own clash definition against every other rule), `examples` (the right figure keeps the limit, the wrong one breaks it: checked in code, not by the kernel), `check` (how the tool checks it). `save_forms(forms)` runs the five, then the same gate as every save (the whole Lean proof).
The case types, the product `Case` (3 devices × 3 inputs × 8 states × 2 screens = 144), the mapping of today's `Scope` to cases (`scopeHas`) and the theorems are in `rulesvc/lean/Cases.lean`; the probe runs that text in the warm copy of the library (about 2 s). As a library file it is a new file and one import (it builds, no axiom).
What is not as the contract says: a rule claims every case unless the form says `claim`; a limit that refines another one is counted with it (SPACE-6 keeps three hit-area limits as one ladder); a rule of today gets all cases for each limit, since Lean scopes only know any, phone, app screen and web page; the elements of a measure are guessed from its part word; the `examples` proof is code, not Lean.
