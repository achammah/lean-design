# Engine: a screenshot in, one Assessment out

Package `engine` (Python 3.12). Interface: `studio/CONTRACT.md`. Run one picture:

    python -m engine.cli picture.png [--out result.json] [--system slug] [--writer gemini-model-id] [--frames frames.json] [--quiet]

Install: `pip install -r studio/requirements.txt` (numpy, pillow, opencv-headless, onnxruntime, rapidocr; on a Mac also the Vision binding).
No torch, no ultralytics. Needs `studio/models/frames.onnx` + `frames.json` and a Gemini key (`GEMINI_API_KEY`, else `gemini.key` in `~/.lean-design`, or in the folder `LEAN_KEYS_DIR` names). The key is never printed, logged or returned.
`STUDIO_HOME` sets the studio folder (models/, data/systems/); default: the folder above `engine/`. No path of a person is in the code.

## Steps (`pipeline.py`)

| Step | Module | What |
|---|---|---|
| frames | `framefinder.py` | YOLO (ONNX, processor). Letterbox to `imgsz`, exact inverse, clipped. The output shape decides: `(1,N,6)` end to end is trusted; `(1,4+classes,N)` raw gets per-class suppression (overlap 0.7). The present export is the raw shape (67 x 21504), so suppression runs. Confidence 0.25 (`STUDIO_FRAME_CONF`). |
| edges, snap | `framing.py`, `pixels/seg.py` | Each frame snaps to the exact pixel edge of the best outline (IoU over 0.78). Two frames on one box count once. |
| words | `words.py` | Vision of macOS when it loads, else RapidOCR. `STUDIO_OCR=rapidocr` forces the second. |
| whole picture | `screen.py` | One call: device, kind, screen, frame, arrangement, five marks. |
| rules | `judge.py` | One call, one question for each rule. Verdict thresholds are in its docstring. |
| names | `names.py` | One call per frame, all at the same time, from the cut-out with its surroundings and a pink frame (110 right of 150 hand-named, against 104 for the bare cut-out). Answer `none` drops the frame. Types of the chosen system join the question. |
| repeats, bars, parents, levels | `framing.py` | Sets of like frames, side bars, parent = smallest frame that holds it, level from the component (atom, molecule, organism) or the system type. |
| atoms | `atoms.py` | One call per frame: the piece for each word and picture, the facets that name the layout. |
| counted faults | `pixels/findings.py`, `pixels/measures.py` | Plain code: words that repeat, sizes, gaps, contrast, counts. They name words and figures. |
| improvements | `improve.py` | See below. |
| score | `score.py` | Formula in its docstring. |
| writer | `writer.py` | Optional: a Gemini text model rewrites title, seen, change, gain in the words of the screen. Default off. |

Cost: a screen takes about 70 small calls to Decision 2 and costs about 0.02 dollars. The price is tokens times 1e-7.
Events sent to `emit`: `size, edges, words, layout, part, name, atoms, rules, finding`. `part` carries a provisional id; after naming, each `name` event carries the final id, `was` (the provisional id) and the box, and a dropped frame comes as `{"name": {"id": <provisional id>, "dropped": true}}`.

## Improvements (exhaustive) and the writing model

1. Counted faults first, each one an improvement, with the words and figures of the screen (plain code, no model).
2. Every other rule judged broken or partly: Decision 2 says which numbered frame shows it (one call). Rules of one group on one frame are one improvement. A judged rule of the group of a counted fault, in the same frame, joins that fault. Each rule is in exactly one improvement.
3. The writing model (`writer.py`; setting `writer`: null = the newest Gemini Flash-class model in the live model list of the key, for example `gemini-3.8-flash`; "none" = no writing model; or a model id) writes title (60 characters at most), seen (visible things with their texts in quotes), change, gain for every judged improvement, in one call with the picture. "none": the sentences are composed from the frame name and its words, with no rule text and no model name.
4. Missed faults: the writing model reads the whole screen again, once for each of 6 subjects (how figures, money and dates are written; names and wording; what can be pressed; emphasis; space and layout; one state with two looks), twice at two temperatures, 12 calls at the same time, at "low" thinking except the first subject ("medium"; env `STUDIO_WRITER_THINKING` sets the default). It lists faults with a rule id, a frame and the quoted words. These are claims. The writing model is not deterministic, so repeated readings of one picture find different candidates.
5. Decision 2 checks every remark the writing model made, the written texts of step 3 and the candidates of step 4, in ONE call with the question "is this remark true on the picture?" (probability of true). A remark under 0.5 is dropped: an improvement goes, its rules go to `unsure`; a candidate does not enter. A true candidate becomes verdict `broken` with p = that probability and its own improvement (several candidates of one rule are merged into one). On 16 candidates, Decision 2 gives 0.87 to 0.98 for the true remarks and 0.0 to 0.16 for the wrong ones when asked if the remark is true, and 0.05 to 0.5 for true remarks when asked for a verdict on the rule. So the check is a question of fact.
6. Rank: counted faults, then the rest, each by points. Levels: ranks 1 to 3 `first`, 4 to 8 `then`, the rest `detail`.
A counted fault also outranks the model on its own rule (`judge.apply_counted`). `tests/engine/schema.py` checks both directions, and that score + sum(points) = 100 within 0.5.

Cost per screen with the default writer: about 0.06 to 0.07 dollar (Decision 2 0.02, the 12 reading calls 0.04, texts 0.01).

## Other functions

- `engine.draw(line, width=320)`: SVG of a line (`r(icon, c(title!, body), spacer, button)`). A bare `*` means `*2`. A line of the screen grammar (`z(at[0 0 20 100](rail))`) is drawn too. Raises `ValueError` with the reason.
- `engine.read_layout(image, level)`: Decision 2 names the kind among the components of the level; the atoms of the picture are cut into rows and columns, repeats folded, one spacer at the widest gap, the largest title marked `!`. Levels template and page: the line is the frames at their places.
- `engine.systems.types(slug)`: types of `STUDIO_HOME/data/systems/<slug>.json`. A frame named as a type gets `layout` = the type id.

## Data

`engine/data/rules.json` and `atlas.json` are built from `app/data` (and from `rules/*.md` for rules that `app/data` does not have yet) by `python -m engine.build_data`. Run it after the rules change.
`engine/pixels/` and `engine/atlas/` hold plain-code modules in a dense style.

## Tests

`python -m pytest tests/engine -q` (offline: score, frame finder, judge, layout, systems, improvements).

## Result fields: points, after, svg, built-in types

- Each improvement has `points` (one decimal): the score gained when its rules are fixed. Each rule is in exactly one improvement (two counted faults on one rule are one improvement), the formula is linear, so `score + sum(points)` is 100 within 0.5. Order: counted faults, then judged ones, each by points.
- `assess(..., after={"id", "score"})` puts `"after"` in the result.
- Each frame, and `screen`, `frame`, `arrangement`, carry `svg` ("" when the layout has no drawing).
- `engine.types(level=None)` and `engine.level_counts()`: the 1786 built-in types with name, kind, level, line, svg, count (first call about 2 s, then instant). Module `builtin_types.py`.

## Live events, strengths, two finders

- Events: `stage` (words, frames, rules at the start; names, atoms when they start), `judged` for each rule as soon as it is decided (and again when the counted code, the check or the final places change it), `finding` for each counted improvement when worded (id and points null) and again for every improvement at the end with `"final": true` and its id, `strength` for each strength. The last `judged` of each rule equals its final verdict (tested).
- Strengths: the writing model words, in one call, what keeps each of the 45 heaviest kept rules on this screen (title, one sentence with quoted words, frame); Decision 2 checks them with the same "is it true" question; the counted good points of the plain code are strengths too. Each kept verdict has `seen` and `where`; a kept rule without a sentence reads "Nothing on this screen breaks “<rule title>”." `good` holds the 5 heaviest.
- Two finders: `models/frames-b.onnx` runs at the same time as `frames.onnx`; the floor is 0.10; frames of the two finders that overlap by more than 0.6 are one, the higher score wins (`framefinder.join`). A missing second file means the first one alone. `models.frames` reads "yolo26m + yolo26s". On the invoices test screen the two finders give about 43 frames before Decision 2 drops non-components (that check costs about 0.01 more).
- Cost: the subject read at medium thinking is read twice, the other 5 once (a second sample adds nothing there). 0.065 to 0.10 dollar per screen.

## The decision model decides, code measures and consolidates (studio/DECIDE.md)

Default path: `perceive.py` (boxes, names, atoms) -> `tagging.py` (tagged screen, CSS px, own names) -> `decide.py` (one request: pictures, tagged text, one question for each rule with its facts and limit; second request: which elements break each broken rule) -> `consolidate.py` (one change for each cause, target value inside all joined limits and equal to a value the screen already uses, text from the rule's `fix` and `kept`, points). No verdict from code, no writing model (`writer` is accepted and ignored; `writer.py` is an option).
- Verdict of a rule from the yes of its questions against their cut-off (`engine/rules/cutoffs.json`, 0.5 without one; without a tuned cut-off an answer within 0.2 of 0.5 is `unsure`): kept, broken, partly (some questions fail), unsure, not_visible (not on this picture, or one picture cannot show it). The verdicts carry `yes` and `cut`, the raw probabilities.
- Cause: failed facts of the same rule, or of one element with one `prop`, join; a rule is in exactly one change.
- `python -m engine.tag picture --out screen.json [--page-width 1440]` writes the tagged screen, a sidecar with the unit and how sure it is, and the picture with boxes and names.
- `limits(rule)` / `limit_info` / `limit_text` read engine/data/limits.json (built from the Lean source by build_data).
- With the rule files and no tuned cut-off the invoices screen costs $0.02 to 0.03 and gives 40 to 45 changes, most of them from untuned questions.

## One clean tree of boxes (`tree.py`)

The two finders propose; `tree.clean(found, words, width, height)` makes one tree of it: no edge through a word, parts nested or apart, one box for one content, repeated rows complete each other, every word in a part. On the 199 screens held out, against their hand-read parts (a part counts as found when a box overlaps it by half or more):

| Boxes | Parts found of 100 | Crossing pairs a screen | Boxes that cut a word, a screen | Boxes a screen |
|---|---|---|---|---|
| First finder alone | 78.4 | 5.06 | 1.43 | 26.0 |
| Both joined | 85.5 | 4.03 | 1.24 | 25.0 |
| Both joined, then the tree | 83.4 | 0.07 | 0.17 | 25.8 |

Nested parts of one kind (2.7 a screen) are settled after the names (`tree.twins`).

## Structure from the pixels (`rows.py`)

`rows.read(picture, parts, lines, width, height, cells=True)` runs after `regions.read`. Where a finder boxes the rows of a dense screen one by one (cut in two, five right ends, starting in the side menu), the structure gives the edges and the finder gives the kind:
- Rules: long horizontal rules at one steady distance (within 2 px) are the rows of a table. The rule's length is the width of every row. A row of another ground at the top is the header row, and the table starts there.
- Columns: vertical rules through the rows, and word starts that line up in 40 of 100 rows or more, cut the rows into cells. A column edge that would cut a word goes.
- Tables without rules: 3 or more lines at one steady distance that start at one x, and whose other pieces line up in a second column (by their left or right end), are the rows of a table. Lines inside a conversation entry are left out.
- Strips: short vertical rules of one height side by side cut a bar into tabs. The side of a box (a corner) is no cut.
- Status lines: a text block whose lines are each made of separate pieces gets one part for each line.
- Foot bar: the last one or two lines across more than half the width are one bar.
- Merge: a sure finder box that the structure would cross (score 0.7 or more, or a kind other than a row, bar or text, and 0.3 or more) keeps the structure out. The finder's box of the same table or bar stays, grown to hold it.
- Completeness: icons (`pixels/parse.signs`, at least 0.6 of a line high) of one size in a column or a row at a steady distance get a box each, when they lie only in a bar or a side menu. Lines and icons that no small part holds are grouped by nearness into a `text-block`, or a lone icon becomes its own part. `rows.coverage(parts, lines, icons, w, h)` gives the share that lies in a small part.

New parts use kinds from the atlas (`list-item`, `text-block`, `button-row`, `tabs`, `table`). They carry `role` (table, header, row, cell, strip, tab, line, bar, text, icon), and `by: "words"` with p 0.55, so framing keeps their edges.

On the 199 screens, with `rows.read` after the tree: parts found 83.4, tight 59.6, named 58.9, crossing pairs 0.06, boxes that cut a word 0.17. Boxes per screen: 34.1 (25.8 without it). `rows.read` takes 0.3 s per screen on average.
On the dense test screens (counted by eye):
- contacts table: 25 rows and the header, one width.
- terminal: 7 tabs, the helpers table, 4 status lines.
- console: 12 boxes at the top bar's separators.
Every line and icon lies in a part on the contacts table and the terminal; on the console, 98.5 of 100.

Groups (`rows.groups(parts, lines, icons, picture)`, CONTRACT.md E):
- The groups are tables, strips of tabs, rows of logos, blocks of status lines, conversations, and items boxed one under the other in one lane.
- Each group gets its items in order and the kinds of its items. A kind comes from how the item is built: header, own ground (finer than 8 levels), text colour (a sum of 90 levels or more), label column, a button in its right half. An icon at the start and the count of text columns only describe a kind; they split nothing.
- The example of a kind is its item nearest the top that is whole and of a typical height.
- A group whose items lie inside another group's items is no group.

Also in rows.read:
- split_entries: the dim tool line under a message gets its own part; a finder's entry is cut where its ground changes (the pink "bot" message above its act lines).
- fact_lines: a block of status lines takes in the next line that a finder boxed alone.
- feed_edges: the entries of one feed share their left and right edges, with the label column inside.
- bar_reach: a bar at the top grows over the buttons at its ends.
- item_row: 7 items or more side by side at a steady distance (logos) are one row.
- buttons: an outline, or a fill, close around one line of words is a button.
- regions.read reads labels that the word reader misses ("sys"), from their ink.

Films and photos: `rows.media(picture, lines)` and `rows.keep_outside(areas, pieces, lines)`.
- A block whose most common grey (within 1 level) holds under 40 of 100 of its pixels is continuous tone.
- A component of such blocks over 1 of 100 of the screen, with words on at most 6 of 100 of its area, is a photo. It grows over the soft gradient at its edge.
- A small gradient fill (a bar, a button) is no photo.
- On the 199 test screens (JPEG shots): 7 of 22 hand media parts and 1 of 9 heroes are found; 6 of 29 charts and 6 of 23 maps are taken for a photo. Many of the other boxes are real photos without a hand label (wallpapers, product pictures, avatars).
- rows.read adds a media part only for a film of a tenth of the screen or more that no finder boxed, and leaves the icons inside a film out. It keeps the finders' parts: dropping the wordless ones inside photos would cost 0.5 of 100 named parts.
- On the 199 screens with all of this: found 83.5, tight 59.5, named 58.9, crossing 0.08, cut 0.19.

Tiles: `rows.find_tiled(image, find_both, lines)` runs the finders on the whole picture and on 4 to 6 overlapping tiles at their own size, when the picture is longer than 1600 px or holds more than 120 lines. `STUDIO_TILES=0` turns it off.
- A tile box that touches the inner edge of its tile goes. In `tree.clean`, a tile box that cuts a word goes.
- On the 73 test screens where tiles run: parts found 86.5 against 85.3, named 62.4 against 60.8, crossing pairs 0.16 against 0.21, boxes that cut a word 0.18 both ways.
- The cost: the finders take 5.1 s per screen with tiles, 0.9 s without.

## What runs at the same time

`Assessment["timings"]` holds the seconds of each stage of a reading. The slowest single stage is request 1 (the questions on every rule, one request); request 2 (which elements break each broken rule) needs the broken rules of request 1 and runs after it.
- The pieces of the picture are read while the boxes are named.
- The outlines are computed once.
- Names and atoms ask 48 calls at once.
- 8 cut-outs go with request 1.
- Nested twins with scores 0.25 apart are settled without a call.
- The word reader runs at full size for the small text: a coarser one (z=1) reads 225 words against 245 on the console.

## The console screen
7 messages, each one box; the task list one box; the foot bar one box (the two halves that the finders give are joined, framing.join_bars); no box holds half a message. regions.read gives two entries that overlap in height; `framing.settle` ends the upper one where the lower begins.

## One change for each failed question (DECIDE.md "The text of a change")
`consolidate.build`: a failed question (yes under its cut-off) gives one change; two failed questions join only when they ask for the same act (same `prop`, same direction of the target) on the same elements, and the other rule stands in `also`; a rule with two failed questions gives two changes and shares its points. Fields: title=name, seen=now, change=do+done, why, rule {id, say}, also, ask "RULE.key", figure {now, want, unit} or null, at (offender ids). The words come from the question's `name/now/now0/do/done/why` with slots; a question without them (or whose slot has no value) gets a text built from `fix`, the fact and `kept`. A fact that names its question (`fact.ask`) belongs to it; else a rule's failed facts go to its failed questions in order. Places: only a failed question whose facts name no offender is asked (request 2, one question for each such question). Names in {at}: the words when the reader was surely right (confidence 0.8), else "the third button in the side menu" (kind, rank among its kind, holder told by place when there are several). No ellipsis anywhere. Facts with a target of 0 px, "0 of 0", or a limit that the value already meets are dropped (`decide.sensible`).
Word reader: the macOS reader runs in its accurate mode: on the console it gives 174 lines such as "#481: build still running." where the fast mode gives 245 pieces.

## Words of a change

- A sentence never names a part by a neighbour. A part is named only by its own clean words (no cut word, no open bracket, mostly letters); otherwise its name is `""`.
- `now` gives the count, the kind in plain words, the measure and the limit (`The rule asks at least 4.5:1.`), with at most 2 examples by own words after "such as".
- `do` is one act: `Darken these 12 texts, or lighten their background, until it reaches 4.5:1.` Parts that stay are named by up to 2 own words, else `the 2 parts marked as kept`.
- Data for the page: `parts[]` and `keep[]` hold `id, ids, name, kind, count, box, boxes`; `evidence[]` per part holds `kind`, the measure and `size`, `weight`, `colour`.


## The scale of the score

Live: `100 / (1 + (loss / 64.75) ** 2.32)` (`engine/calibration.json`, constants `loss_half` and `steepness`). A page with no loss scores 100. `candidates` in `engine/calibration.json` holds other scales; the score does not use them.

## The ceiling of a disqualifying fault

A verdict may carry `disqualifying: true` with a measured `figure` and its `limit` (and, for the sentence, `unit`, `measure`, `at`: the ids of the parts). When the verdict is broken or partly kept and the figure is at or over the limit, `score.ceiling` caps the score: 79 at the limit, falling by a straight line to 60 at twice the limit (constants `ceiling` in `calibration.json`); two flags give the lower ceiling. `score.exact` and `score.score` include it, `score.exact_without_ceiling` and `score.score_without_ceiling` do not. The record of a reading has `ceiling` (`{"value", "rule"}` or null) and `score_without_ceiling`; the flag fields are saved in the verdict and read again by a rebuild. `consolidate.build` lists the change first among the sure changes (`ask` `<rule>.ceiling`, title "This fault caps the score at N", a figure with its limit, one evidence row for each part of `at`; its points are the rise when the fault is fixed) and keeps the verdict broken. `score` reads the flag from a verdict; no detector of the engine sets it.

The words of that change: the title names the fault itself (the detector's `title`, else the measure with its figure), never the cap. One target is given everywhere, the figure that lifts the ceiling: under the limit, so `limit - 1` for a count (`figure.want`, the evidence, `do` and `done` all say it). `now` ends with 'While this stands, the score cannot pass N.' `why` gives the form of the cap from the calibration: 'From <limit> the score cannot pass 79. Each step above that lowers the limit, down to 60 at <twice the limit>.' The reading page shows no rule example under a ceiling change: the rule's stock example draws another case.

## Charging a fact once, and what costs nothing

- **A rule that a picture cannot judge costs nothing.** `engine/data/scope.json`, `_blind`, lists the questions that no still picture can answer: the name behind an icon button (A11Y-1.icon, AFFORD-9.icons), a field named by its placeholder (A11Y-1.label), the one move of a page (CRAFT-6.move), the use of an area (LAY-10.home), whether the first screen would fit any company (CRAFT-12.swap), the number of greys (COLOR-2.few, no measure). They are not asked; a verdict that rests on them alone is not visible and counts nothing in the score; a rule with another failed question keeps that one.
- **A broken sentence is never shown.** `consolidate.broken_text` refuses a change whose name, now, do or done holds an empty slot (a comma, colon or full stop after a space: "On : write", "reaches ."), a doubled word ("1 1 part") or figures that contradict each other ("only 21.9 times ... needs 9"). The change is dropped from both lists; a rule whose only changes are dropped is not visible and counts nothing.
- **One fact is charged once.** `consolidate.TWINS` names the pairs of questions that charge one fact under two rules (a small control: SPACE-6.size and AFFORD-6.size; a kind of control that looks like another: DEPTH-4.classes and AFFORD-3.distinct; a card in a card: GEST-5.cards and DENS-3.ink; pale text: CRAFT-11.read and COLOR-6.floor; an icon button with no word: A11Y-1.icon and AFFORD-9.icons). When both fail on the same part (the same element id, or one inside the other), the surer change stays (a sure one, else the higher question probability, else the heavier rule) and the other is dropped; a rule left with no change counts nothing.
- **Measures.** Two text sizes closer than `TOL` (1 px) are one size, not near twins (the noise of a scaled picture); a text colour darker than lightness 0.2 (a navy or charcoal ink) is never counted as an accent colour by HIER-8, whatever its saturation. Outlined white buttons, pressable controls, a brand's own colour and controls measured on their own box are handled by `placecheck.py` (next paragraph) and by "Boxes and reading" below.
- **Places of the model are checked.** `engine/placecheck.py`: a place that the model marked is kept only when the rule's own measure on the part agrees; a question whose marked parts all fail the check is withdrawn (the rule becomes `not_visible`, costs nothing, shows no change). Checks: AFFORD-10.one keeps a button only when it is filled (`actions.is_solid`: its fill is a colour or dark and differs from its ground; a white or ground-coloured button with an outline is no filled button); AFFORD-2.sign keeps a control only when it has no fill, no border and no colour of its own against ordinary text (`signs_of` is 0; a border or a link colour is a sign of pressing); COLOR-11.brand keeps the main colour only when it stands alone: fewer than 3 other parts of 2 kinds carry its hue (within 15 degrees) in their text or fill, because a colour that the screen carries through its text and marks is the product's own; HIER-8.budget keeps the texts that are emphasised (weight 600 or more, or a saturated colour that is no near-black ink; weight 500 is not bold) and only when they are more than the rule's `strongColourMost` (3). The fact "Texts in a strong colour" does not count a navy or charcoal ink (lightness under 0.2).

## Boxes and reading

`engine/atomclean.py` runs at the start of `tagging.tag`, on the pixels, and edits the atoms of the parts in place (so a rebuilt reading and a new one read alike). Thresholds, each one named in the module:
- **Two labels on one line.** A blank run between two words of a one-line text that is wider than `WORD_GAP_EM` (0.6) of the type size splits the text into two labels. A word space of ordinary type is 0.25 to 0.33 em, so a label of two words with a normal space stays one text and still fails sentence case. On a landing page, "Pricing Docs", 146 px wide at 14.1 px type, has a gap of 32 px: two labels, "Pricing" and "Docs", and the change "Set labels in sentence case" is gone.
- **Icons are no letters.** A first piece of at most `ICON_CHARS` (2) characters before such a gap, with 3 characters or more after it, is a glyph: it becomes an icon atom and its letters are dropped ("Il Reporting" is an icon and "Reporting"; "Bt Apps" an icon and "Apps").
- **One paragraph is one atom.** Lines of one kind (body, title, caption, text, heading) with left edges (or centres) within `LEFT_EDGE` (2 px), box heights within `SAME_SIZE` (15 percent) and a gap under `LINE_GAP` (0.9) of a line are one atom: the text in reading order, the box of the lines together, `ink.lines` the count; the type size is read on one line.
- **Two texts on one place** (`tagging.mark_overlaps`): when `OVERLAP_SHARE` (0.5) of the smaller box lies on the other, the weaker text (lower confidence) gets `under` = the id of the other. `colour.texts()` leaves it out, so it feeds no rule but LAY-9 (the overlap, reported once as a pair).
- **A control is measured on its own box** (`tagging.mark_hits`): a select, input, tab or button atom that is only the text of its holder (a field, a button; the holder holds no other control) gets `hit` = the holder's box; `Element.side` is the short side of `hit` or `box`, and SPACE-6 and AFFORD-6 use it.
- **COPY-4.case** keeps only a text that is in Title Case by the rule's own measure (`copy_words.title_cased`); capitals count when a word has 4 letters or more ("MRR" is an acronym).
- **CRAFT-13.set**: a disclosure arrow (an icon under `ARROW_EM` (0.6) of the text beside it, or inside a select) is no icon of a family, a label is no icon, and a family needs two icons (`placecheck.one_icon_family`). The facts of CRAFT-13 name their own question (`ground`, `emoji`, `size`).

## Crowding and screens that hold little

Constants: `engine/calibration.json`, `measured_losses`, one line each. The loss of a rule is its weight times p times cost, except for a verdict that carries a `loss` (`score.loss_of`): the figure that a measure of the screen gives.
- **Crowding** (rule DENS-3, change "The screen is crowded"): the measure is the number of texts the screen holds (the reading after the clean-up of boxes and reading: lines of a paragraph are one text, a text under another none). The loss is 0 up to `texts_calm` (87: 95 of 100 of the 441 reference readings hold that many or fewer), then a straight line to `max_loss` (18) at `texts_full` (300), flat after: no jump anywhere (`consolidate.crowding_loss`). The change names the densest parts and the count to cut to; it carries all the points of its rule (the model's own DENS-3 changes carry none). On the dense console screen: 371 texts, 17 points.
- **A layer that holds little** (rule CRAFT-7, possible change "The screen shows little to judge"): an open layer (dialog, popover, drawer) that covers `layer_share` (15 percent) of the window is the part that is judged. If it holds fewer than `texts_full` (6) texts, the loss of the screen has a floor of `floor_loss` (45) falling in a line to 0 at 6 texts: no text 72, one text 83 on the live scale, under what a full, well made screen scores (90 and up). The change carries the part of the floor that the other rules did not already lose. A screen with no open layer has no floor, so a landing page with a few large texts is not touched. What the score does with a screen that holds little: it cannot outscore a full one for that reason alone, and the sentence says so.

## Grouping

`engine/wall.py` runs in `tagging.tag` after the atoms are cleaned and before the parts are named by place (so a rebuilt reading and a new one group alike). Thresholds, each one named in the module:
- **No card round cards.** A card or panel with no atoms of its own and no border of its own, that holds at least `ALONE_MIN` (2) parts that stand alone (card, stat, chart, panel, list, table, media; each with an own fill or border), within two levels, is a section, not a card (`k` "section"). On a payment overview, a pale panel with no words round a row of two stats and a chart is a section; "Remove cards inside cards" and "Remove the extra frames" lose their false card.
- **Found or none.** The members of a set in one row (or column) must keep one pitch: a step between two neighbours over `HOLE` (1.7) times the smallest step means a member was not found. The set is then not claimed (`set` None on every member), not shown with a member missing.
- **A wall of media.** `WALL_MIN` (6) media parts or more that together cover `WALL_SHARE` (0.4) of the picture are one layout: all tiles are one set, each photo is one tile, the gallery holder is named "Wall of media". The atoms read inside a tile (letters from a photo, small marks) are dropped; a part that the frame finder itself found on a photo (a badge, a floating button) stays with its words. On a wall (`Screen.wall`) only the rules that the atlas lists for the gallery and media layouts are asked (`scope.wall_rules()`: `a wall of media has its own rules` for the others). A screen inside a screen is unchanged (`framing.mask_screens` leaves nothing inside the inner screen).
### A wall of media, read from the frames

A photo wall (a masonry of about 15 photos in 5 columns, unequal heights) would show parts inside the photos and a part for the same photo twice. `engine/wall.py` decides a wall from the finder's frames alone (no model call), in two ways: the count (`WALL_MIN` 6 media frames covering `WALL_SHARE` 0.4 of the picture) or `grid_group`: 6 or more photos of like width (`LIKE_WIDTH` 1.4) that tile a region: 2 columns or more (left edges within `COLUMN_EDGE` 0.25 of a width, so a masonry counts), a column of 2 or more, no two overlapping by more than `TILE_OVERLAP` 0.2, the region at least `REGION_SHARE` 0.08 of the picture, the photos covering `FILL_SHARE` 0.5 of it. A row of 3 pictures in an article, or a row of logos, is no wall.
- `photos()` first reads the frames as photos: a frame round two photos or more is none, a frame inside another is none, and where two finders give one photo twice the surer frame stays.
- `drop_inside()`: on a wall, every frame inside a tile (`INSIDE` 0.8 of it), every text or icon atom inside a tile (`INSIDE_ATOM` 0.6), and every media frame that lies `TWIN` 0.3 on a tile, is dropped from the parts, so it feeds no rule. A status bar or floating button that the finder found on a photo (`KEEP_ON_PHOTO`) stays with its words.
- The layout of the wall is named "Wall of media" (`WALL_NAME`) on every tile and on the gallery holder; the atlas has no such variant of its own (`gallery--images-grid`, `gallery--images-columns` are the nearest), so the name is set at tagging, where `Screen.wall` makes only the rules of the gallery and media layouts run (`scope.wall_rules()`).
- A screen with no such group reads unchanged (`tests/engine/test_wall_media.py`: M3).

Limit: a rebuilt reading keeps the places that the model gave by element name; when a part is dissolved or two labels are made, the names of its neighbours move, so a rebuilt figure can attach a saved place to another part. A new reading has no such shift (the tag comes first).

## Facts, twins and places of the model

- **A fact belongs to its own question.** `Fact.ask` names the question of the rule that a fact measures (AFFORD-10: "Solid buttons" and "Quieter buttons" are not the same claim as "Button heights"; CRAFT-13: `ground`, `emoji`, `size`). `decide.facts_by_question` and the places of `consolidate.units` leave out a fact named for a question that did not fail. "Too many quiet buttons" (`quiet`) is no proof that a button is filled.
- **A pale tint is a fill.** `placecheck.filled`: a button has a fill when tagging found one (a fill is kept only where it differs from the ground behind the box); a fill as light as white (lightness 0.97) drawn with an outline is an outline button.
- **One advice is charged once.** Two rules that give the same advice (the same title of their question) on related parts, and are not already one change by `same_act`, are twins: the change with a measure stays, the other costs nothing. `TWINS` also lists TYPE-1.twins with XCON-3.scale.
- **A remark that names no part is a question.** A doubtful change whose elements are empty stays in the list of possible changes with 0 points, and the rule costs nothing (`verdict.loss` 0.0) unless another change of the rule names a part. Charged, the 7 such changes of one payment page would cost 3.2 points.
- **Further checks on the places of the model** (`placecheck.py`): NAV-1.site is withdrawn when a text of 3 letters or more, or a logo, stands in the top-left corner (`CORNER_W` 0.25 of the width, `CORNER_H` 0.12 of the height; a name in the side menu counts); COPY-4.person leaves out hints and inputs (a prompt example speaks in the person's voice) and needs both words in what remains; GEST-4.line keeps a part only when another part's left edge lies `NEAR_MISS` 1 to 8 px from its own (closer is one edge, noise on a scaled picture); TYPE-3.ends keeps a part only when it holds a paragraph that `atomclean` joined whose last line (`Element.tail`) is one word.

## Measured rules decide, and the unmeasured candidate

- `consolidate.MEASURED_RULES` = TYPE-4, TYPE-5, COLOR-6, SPACE-6, AFFORD-6: a measured number over its rule's limit makes its question fail (p 0.7 at the limit to 1.0 at twice it). The measure never changes which of two rules that charge one fact stays: `merge_twins` ranks a question that the model judged above one that only the measure made fail (`verdict["by_measure"]`, `verdict["judged_p"]`), and `TWINS` holds COLOR-6.floor with TYPE-5.contrast. SPACE-6 and AFFORD-6 decide only on a control whose own box is known (`Element.hit`), and the figure shown is the short side of that box. A question that the measure made fail keeps only the fact that it names. TYPE-1 stays off: its figures (a count of sizes, a set of weights) have no value on a part, so the score would move with no sure change to show.
- `score.candidate_exact` / `candidate_loss` and `calibration.json` `candidates.unmeasured_free`: a remark of the model with no measured figure costs nothing; the score does not call them.


## Tall pictures (`engine/tall.py`, tests `tests/engine/test_tall.py`)

A picture is tall when, after the width limit of 2000, its height is over 1.6 times its width and over 2000 (a whole web page, a long phone capture). Only a tall picture changes path; any other picture is shrunk by its longest side to 2000.
- The tall picture keeps its width (at most 2000) and its height up to 7,200 px; taller is cut at 7,200 and `Perceived.extra["picture_cut"]` holds `{"from", "to"}` (`None` for every other picture). The record (`assemble`) does not carry it.
- The frame finder and the text reader run on slices: the full width, 1.25 times the width high, a fifth of overlap, one after the other (the text reader of macOS skips text under 0.3 percent of the picture height, so a 7,200 px page needs slices; the frame finder letterboxes to 1024). Boxes go back to page pixels. Two frames of one kind with an IoU of 0.5 or more are one frame (the whole one, not touching a cut edge, else the surer one); a frame cut by a slice edge and its other half in the next slice are joined. Two text pieces of different slices that overlap by 0.5 (or a cut line mostly inside a whole one) are one.
- Boxes stay pixels of the working picture; `to_share` turns them into fractions of the whole picture.
- The questions about the whole screen keep `QUESTION_SIDE` (1500); every cut-out is taken from the full-size picture. Unchanged: `decide.build_inputs` sends the whole picture and the named picture at full size (a tall page is a large image there).


## A part that floats with no anchor (LAY-5; `engine/rules/floating.py`, tests `tests/engine/test_floating.py`)

A box can float with no reason. LAY-5 ("Do the edges of the blocks fall on a few shared lines?") has a fourth question, `floats`, measured by `floating.measure(screen)`. A block (organism or molecule) floats when all four hold:

- (a) none of its four edges lies within `floating.TOL` of the width of the screen (0.4 percent) of the same side of another part of its parent, or of the content edge of its parent (the parent's box, and the box around its children; the screen for the top level);
- (b) its middle is not on the middle line of its parent within the same tolerance;
- (c) the clear gaps to its nearest neighbour on its two axes are not both on the screen's own spacing scale (`spacing.merged(spacing_values(s))`, the values that two or more gaps of other parts hold, within `SPACE_TOL`);
- (d) it is not a part that floats by design: kinds `floating-button`, `fab`, `toast`, `snackbar`, `tooltip`, `popover`, `badge`, `chip`, `chat-bubble`, `dialog`, a part that lies over a sibling deeper than the tolerance (a badge on a card), a part with no sibling.

The fact (`ask = "floats"`, `prop = "edge"`, `now` = the distance in px of the nearest edge, `want = (0, tolerance)`) names the nearest part in `fact.main` and the edge in `fact.edge`; `fact.near` is true up to 3 tolerances. The tolerance is a constant of the code: no typed limit of the Lean source covers it. Every LAY-5 fact names its question (`edges`, `labels`, `tiles`, `floats`), so a floating part is no evidence of "too many left edges".
- The change is "To check" while `consolidate.MEASURED_RULES` does not list LAY-5. The template cannot put the edge word or the neighbour's name in the sentence (`{main}` keeps only parts of the same kind); one change holds every floating part of the screen.
- `_lo` and `_hi` of `layout_balance.py` read a limit with one open side such as `(24.0, None)` (at least 24: `_lo` 24, `_hi` None); `_check` judges nothing on a side that the limit does not have. A limit with one open side never raises inside the facts of a layout rule.

## Place checks that also run on a rule's own facts

Tests: `tests/engine/test_audit_repairs.py`.
- **A fact that lists a hint, or the text box of a control, is no proof.** `placecheck.CHECK_MEASURED` (COPY-4.person, SPACE-6.size, AFFORD-6.size): `consolidate.units` runs the place check on these questions even when the rule's own fact named the parts, so a prompt hint is no source of "my" and a control atom (select, input, tab, button, link) whose own box is unknown (`hit` empty, `placecheck.own_box_known`) is no small control.
- **Small texts are told once.** `consolidate.TWINS` lists TYPE-5.size with TYPE-1.twins and `FIRST_STAYS` keeps the plain measured TYPE-5.size whoever judged the other.
- **A figure with its comparison beside it is not listed** (`placecheck.lacks_comparison`, DATA-3.compare, checked also when the rule's own fact named the parts): a stat whose own text holds a percent, a previous value or a target keeps no change (for example a revenue figure with "+4.2%").
- **A kind with one member cannot look unlike its kind** (`placecheck.has_peers`, GEST-2.alike and XCON-1.alike): a part that is the only one of its kind on the screen is dropped; a question left with no part is withdrawn and costs nothing. DEPTH-4.classes is left out on purpose: one button can look like another kind of control (`test_clear_texts.py`).
