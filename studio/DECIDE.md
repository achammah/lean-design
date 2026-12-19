# How a screen is judged

The decision model decides everything. Code measures before it, and code puts the answer together after it.

| Step | Who | What comes out |
|---|---|---|
| 1 Boxes | YOLO, two finders joined | a box for each part |
| 2 Layout and names | Decision model | the layout of the screen, and for each box its kind and its layout. Each element gets ONE name by atomic level: `table-1.line-3.value-2` |
| 3 Calculations | code, `engine/facts/` | the tagged screen (`engine/tagged.py`) and, for each rule, its facts (`Fact`): figures, limits, places. No verdict |
| 4 Verdicts | Decision model | every rule, in one request: kept, broken or not on this picture. Then, for the broken ones, which elements break it |
| 5 Recommendation | code, `engine/consolidate.py` | one change for each cause, with its target value |

No writing model. No verdict from code.

## What the decision model gets (one request, at most 1,000 questions and 262,144 tokens)
- Pictures: the screen; the screen with the boxes and their names drawn on it; a cut-out of each part, large enough to read.
- The tagged screen as text: one line for each element with its name, kind, words, box and measures.
- For each rule one question. Its text holds the rule in plain words, the limit, and the facts measured for this rule on this screen. Numbers, dates and durations are compared in code and the result is passed in the question; the model gives one decision for each question.
- A rule with two parts that can fail apart gets two questions. Positive phrasing: "Does each amount line up on the right?"

## One file for each subject: `engine/rules/<subject>.py`
```python
from ..tagged import Fact, Screen
RULES = {
  "TABLE-5": {
    "seen": "still",                        # "still": one picture can show it. Else the reason in 3 to 8 words: "needs the running page"
    "about": ("table", "list"),             # kinds or levels the rule speaks about; () for the whole screen. No such element: not asked
    "ask": [{"key": "right", "q": "Do the figures of each column end on the same right edge?",
             "yes": "Every amount, count or share ends on one right edge, with the units under each other.",
             "no": "Amounts start on the left or are centred, so their digits do not stand under each other."}],
    "facts": facts_table_5,                 # a function Screen -> list[Fact], or None when nothing can be measured
    "fix": "Line the figures of {at} up on the right",      # a name of the change, at most 70 characters; {at} is the place, {want} the target, {now} the figure
    "kept": "Figures end on one right edge",                # the strength, at most 60 characters
  }, ... }
```
- `q`, `yes`, `no`: plain words for a person who builds screens, no rule id, no quote of a book, at most 220 characters each. `yes` is always the good case.
- A limit comes from `limits("TABLE-5")["valueName"]`, never typed as a number in the file: an edited rule changes the question by itself.
- Facts name elements by their own names. A function that finds nothing returns []. It never raises on an empty screen.

## Tuning, `tune/`
- `tune/pairs/`: for each rule with a scene, its wrong and its right picture with their tagged screens, from the page's own code.
- `tune/run.py`: asks the questions on every pair. Pair score of a rule: the share of its pairs where the wrong picture gets the lower "yes". Cut-off of a question: the value that splits its pairs best, kept in `engine/rules/cutoffs.json`.
- `tune/real/`: real screens with hand-checked verdicts. The pairs tune the questions; the real screens say if it works. No question is tuned on a real screen.
- The same pairs, and pages with planted faults, train our own small model after that.

## The text of a change
One failed question gives ONE change. Never a bundle of rules: two failed questions join only when they ask for the same act on the same elements (SPACE-4 and GEST-1, both the same gap), and then the change says "Also repairs" with the other rule.

Five parts, each readable alone by a person who never read the rules:

| Part | Field, on each entry of `ask` | Says | Good |
|---|---|---|---|
| Title | `name`, at most 42 characters, no slot | the act and the thing | Keep one filled button |
| Now | `now` with slots, `now0` without a measure, at most 110 | what stands on THIS screen, counted, with the offenders only | 4 buttons are filled: EXPORT, SAVE, SEND, SEND. |
| Do | `do`, one or two steps, at most 120 | a verb, the property, the value | Keep the main one filled. Draw the others as outlines. |
| Done | `done`, at most 60 | what one sees when it is right | One filled button on the screen |
| Why | `why`, at most 90 | what it costs the person who uses the screen | With four filled buttons, nobody knows which one to press first. |

And once for each rule, `say`, at most 110 characters: the rule as a plain sentence that can be kept or broken: "A screen has one filled button; the other buttons are outlines or links." Never its expert name ("Action pyramid").

Words: a shop owner says them. Not: hierarchy, affordance, emphasis, quiet, treatment, pattern, semantic, scale, grid, token, primary, secondary, surface, density, rhythm. Say: size, weight, colour, space, line, button, link, menu. Each sentence at most 16 words, present tense, no "should", no "ensure", no "consider", no double meaning. The numbers come by slots from the Lean limits, never typed.
Slots: `{n}` how many, `{at}` the offenders by name (at most 3, then "and 4 more"), `{now}` the figure now, `{want}` the target, `{main}` the one that stays, when the facts can tell it.
A name in `{at}` is the words on the element when they were read surely; else its kind and place: "the third button in the side menu". Never a number from our own naming ("the list item 1").

The test of a text: a person sees the title, Now and Do, with no picture of the rule, and can make the change. Then they can say the rule in their own words.

## A shown change is measured
A text such as "Raise the contrast of the screen to the limit ... of the fifth list item in the side navigation" (the label reads "Reports", at 2.0:1, and the text names neither) is not measured, and neither is "Merge views on this screen" with six top-bar texts marked that the rule does not speak of.
A change stands in the list of sure changes only when its text states four things, each taken from the screen or from the rule, never from a stock sentence:
1. The part by its own name: the words on it ("Reports") when they were read; else its kind and place. Never an ordinal of our own tagging ("the fifth list item"), never "the screen".
2. The value measured on that part, with its unit (2.0:1, 29 px, 3 px apart, 4 filled buttons).
3. The limit, from the rule's own variable, with its sign (at least 4.5:1). Never "the limit".
4. The act that closes the distance between 2 and 3 ("Darken Reports until it reaches 4.5:1").
The texts are the `Q` fields of each question (name, now, now0, do, done, why), for a change that comes from the model's verdict exactly as for one that comes from facts. `now0` is the text without a measure: a change that can only use `now0`, or whose `at` is empty, goes to the list `possible` and gives no points.
Each change carries `evidence`: [{"part": id, "name": words, "box", "measure": "contrast|height|width|gap|count", "value", "unit", "sign", "want"}], one entry per marked part. The page marks and lists exactly these parts and shows no other measure.
A question that has no variable to compare with (a judgement of the whole page) is never a sure change: it lives in the whole-page line of the score.

## A person can act on it
The test: a person with the picture and the four texts (title, now, do, done), and nothing else, must point at every part, say the act in one sentence, and say when it is done. A text follows these rules:
1. No hidden list ("and 8 more", "in 4 list items of the list"). The data holds EVERY offending part: `parts: [{"id","name","box"}]`, complete. The text names up to three and then gives the count in the words of the picture ("and 8 other axis numbers"), never a count of our own tagging ("list items of the list", "tables of the table"). The page lists all of them under the picture; the copy for an agent lists all of them with their boxes.
2. A target, never "grey or another colour", "the colour of your headings", "until 3 stay strong", "one job". `do` gives the value or names the state: the colour as a value, the three parts that stay strong by name, the one colour that keeps its job and what the others become. `done` is something one can see or measure on the screen.
3. A place that can be found, never "the icon in the middle", "the more in the middle", "the text block at the top". A part without words is named by the nearest part with words and its side ("the icon left of “Search”"), and its kind is a word a person uses for what is drawn there. When that fails, the change is not sure.
4. No cut sentence ("Keep colour for.", "or lighten its."). A text that is too long ends at a full sentence; it is never cut inside one.
5. The right kind and only things that are on the picture: not "EXAMPLE" called a button, a menu item called a field, "4 tables" where one stands, a stray "(_)". The names and counts in a text are checked against the parts of this screen before the text is built.
6. A part pointed at: the same text on two screens with nothing pointed at ("Use one icon family") is not given; a change that points at no part is not sure.

