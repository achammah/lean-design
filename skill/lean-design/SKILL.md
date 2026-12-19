---
name: lean-design
description: Use when designing or building any UI screen, page, app view or component (HTML, CSS, React, Vue, Svelte, mockups, dashboards, forms, tables). Aims each screen at level 3 (one idea carries the whole screen), frames the job and the window first, studies references by mechanism, writes a five-line idea, draws in code, then walks the levels from 0 upward before the person sees the page.
---

# Lean Design

The rules sit in the `rules/` folder beside this file. They hold in any style: bold, quiet, dark or playful.
A rule sets a floor: clear, readable, consistent. A rule never sets the idea. A page that only passes the rules is level 0.
Quality comes from three things together: references read for why they work, one written idea, and a judge that has not seen your reasoning.

## 0. The aim: level 3, reached level by level

| Level | The screen | How you know |
|---|---|---|
| 0 | is clear, true and usable | a person who knows nothing about it says in five seconds what it is, what is wrong and what to press (the cold read of step 8); the measuring check and the frame check pass; every rule is at its THRESHOLD |
| 1 | has an identity | the look is written down; a screenshot without the logo is still recognisable; no mark is a placeholder |
| 2 | explains itself: each element earns its place | each element answers the four questions of step 2 on the screen itself; each visual shows a comparison that leads to a decision |
| 3 | is an answer invented for this problem | its layout comes from how this problem works, and breaks with another product's data; it shows something true that the usual screen for this job leaves out; a person shows it to a colleague |

The levels are cumulative. A screen with a fault at a lower level is at that lower level, whatever its ideas.
Level 0 is the floor, never the goal. A white page of grey text over a table or a grid of cards is level 0, however tidy. So is a tinted page with the same structure.

What lifts a screen to level 3, in any style:
- **A known thing, made better for this problem.** The person recognises it at once, then finds that it does something no other does. Invention sits on top of clarity and never replaces it.
- **A layout made for this problem.** It follows the axis the problem lives on: time, place, a flow, a relation, an argument, a body, a budget. The swap test, for a page that sells or explains: put another product's data in it. If it still works, it is a template, and the screen is level 2 at most. A daily work tool keeps the form its users know; there the invention is in what the form does and in its finish.
- **Data the usual screen leaves out.** The fact that changes the decision, derived, compared or connected, shown where the person decides.
- **The picture reasons.** The answer is seen in the geometry (a distance, an overlap, a hole, a slope) before a word is read.
- **The act is in the picture.** The person acts at the place the decision concerns, not in a panel beside it.
- **Finish.** Figures set with care, real names and real data, motion that explains a state and stops for people who ask for less motion.

Devices, never requirements: one unit mark for all data, a large figure over its chart, an open decision card, one bold surface, parts that light each other. Each of them solved an earlier screen. Take one only when this problem calls for it. A screen that uses most of them repeats an earlier screen in another skin.

Write everything of steps 1 to 5 into one file beside the page, `<page>.design.md`.

## 1. Frame, before anything

1. **The job.** The one decision or action a person comes to this screen for, in one sentence.
2. **The kind of screen.** An overview, a work list, a record, a form, or a reading page. An overview fits one window: lists show what fits and link to the rest. A reading page may scroll.
3. **The window.** The sizes the person uses. Ask for them, or read them from a screenshot the person sent. Read their zoom there too: the width of a known element on the picture against its width in the page. Every check and every capture runs at that window and that zoom. With no answer, use 1280 x 720, 1440 x 900 and 1920 x 1080.
4. **The data.** Real names and real values, with their true spread. A flat series stays flat: never bend data to suit a drawing.

## 2. The problem, before any element

No element is named in this step: a list of elements already decides the layout.

1. **What the person does in their head today.** Write how they answer the question now, step by step, with the things they compare, remember and fear.
2. **Ten facts that could change the decision.** Include the derived ones (a rest between two shifts, a demand against a supply, the effect of a choice on the next one). Mark the facts that the usual screen for this job does not show. At least one of them enters the design.
3. **The axis of the problem.** What everything here happens along. Name two other axes that would also work.
4. **What must stay.** The thing the person opens this screen to see (the week and its people, the list of rules, the report) is on the screen, large, in a form they already know. An invention that hides it is below level 0.
5. **What the best products do.** Open full screens of at least three of the best products for this exact job. Write what each does well and the one thing all of them fail at. The invention goes there.
6. **The conventions.** One table: each thing that at least three of those products do the same way, and where you saw it. A tool that people use every day keeps all of them. A page that sells or explains may break one, and you write which and why.

## 2b. Content, once the concept of step 4 is chosen

One line per element of the screen:

| Element | What it is | What it is for (the decision it serves) | What it tells (the takeaway) | How to act | Shape of the information |
|---|---|---|---|---|---|

- Write each cell in the words of the person who uses the screen. A word of the trade is replaced by its consequence ("on hold" becomes "delivery stopped until they pay").
- The shape is one of: a whole and its parts, a series over time, a ranking, a list to work through, a history per item, a deadline with stages, a state, a single fact.
- For each figure, name the comparison that leads to a decision. When one number says it, show the number and draw nothing.
- An element with an empty cell is cut or completed now.

## 3. Study the references

A reference is a screen made by someone else that you learn from. There are five kinds, and each is found and read its own way. The best products of the exact job come first. One or two far-field pictures may feed a detail; they never set the form of the screen.

| Kind | What it is for | How to find it | Never take |
|---|---|---|---|
| The bar | it defines "stunning" for this work | ask the person for screens they find stunning, before any drawing; then award sets | its content, its colours |
| The page | structure, reading order, the journey | full screens of the best real products, for the same KIND of screen | its features |
| The component | a mechanism for one element | search by the SHAPE of the information of step 2, in any field | the drawing alone |
| The far field | a way of showing and acting that this category never used | fields that live on the same axis: a music editor, a train graph, a flight strip, a score, a loom, a tide table | its subject |
| The language | how one material spans a product | products where every screen looks made of the same thing | their material as it is |

Collect at least 12 pictures across the five kinds. OPEN every picture and look at it. A name or a link is not a picture.

**Read the 4 strongest pictures, and every picture you take something from, with eight questions:**
1. The job: who uses it, to do what.
2. The first two seconds: what the eye meets first, second, third.
3. The structure: the regions, their share of the screen, what stays fixed, how much is empty.
4. Each way of drawing: which quantity or state, which mark, which label, which action.
5. Why it works, in one sentence that names no colour and no brand.
6. What it needs: the shape of the data, the count of items, the space.
7. What is absent: borders, keys, colours, icons, words.
8. The details, measured: the big figure against the body text, the weights, the count of colours and the job of each, the size and gap of the marks.

One short line is enough for the other pictures.

**Read what is absent first.** Count on each bar picture, and on your own screen: the texts, the painted boxes, the colour families, and the largest text against the usual one (`tools/measure/clutter.mjs` counts them on a page). Your screen never holds more than the best screen the person graded.

**Read across the set.** What recurs in every bar picture is a quality to reach. What differs between them is a style choice, and yours is free.

**What may be taken:**
- the look (their colours, their shapes): never;
- the way of drawing: only when your data meets what it needs (question 6);
- why it works (question 5): this is the main taking;
- the principle behind several pictures: it shapes your visual language.

## 4. The concept

**Write five concepts, each on another principle of organisation** (another axis, another unit, another place for the act). For each, five lines:
1. **The axis** the page is built on.
2. **What it shows** that the usual screen leaves out.
3. **The picture that reasons:** what the eye understands with the words hidden.
4. **The act,** and where in the picture it happens.
5. **The marks and colours,** at most 4 states.

**Strike** every concept that fails one of these:
- the swap test of step 0 (never for a daily work tool: there, strike a concept that breaks a convention of step 2);
- the skin test: `skeletons.md` lists the layout of each earlier screen (its regions, its main mark, the container of the decision, the container of the lists). A concept that shares two of the four with one of them is a skin;
- the cold read: the picture needs a sentence that explains how to read it. A chart that a person must learn is struck, however clever;
- the thing of step 2, point 4, is missing or small.

**Draw the best three in grey code** at the real window size, with real data, in their own files. No colour, no finish: the regions, the marks, the act. Look at them side by side and choose one. Write why, and what you take from the other two.

After the screen is done, add its line to `skeletons.md`.

Then the list of takings: one line per thing taken from a reference.

| Taking | From | Placed on which element | Its parts (mark, label, key, states, evidence beside it, its place) | What it needs, and the proof that our data meets it |
|---|---|---|---|---|

- No match of shape, no taking.
- Each part is carried, or its removal is written with a reason.
- The frame of a demo screenshot, its sample data and its placeholder details are never takings.
- A taking with no element is written as "not used", with its reason.

The idea draws on at least 2 sources and uses the product's own brand. A copy of one reference is not an idea.

## 4a. Name the layout, part by part

A screen takes one choice from several parts at the same time. The list is in `layouts/README.md`, with one file for each part: 488 layouts, each with its plan, the job it is good for, and what most screens of that job take.

Read `layouts/README.md` completely, then the entries you compare. Write five names into the design file before the first element, once for the phone and once for the desktop:

| Part | The question | Write |
|---|---|---|
| Frame | what stays while the content changes | one entry |
| Screen | what the person comes to do | one entry |
| Arrangement | how the blocks share the area | one or two entries |
| Views | how each set of things is drawn | one entry for each set |
| Layers | what opens on top, and from where | one entry for each |

- Start from what most screens of that job take. A property of the content is the only reason to leave it: a count, a size, a relation, an order in time. Write that property beside the choice.
- The phone is chosen again, part by part. It is never the desktop made narrow.
- A concept of step 4 changes what stands inside the form. When no entry fits, say in one sentence what stands where and which property of the content asks for it.
- "A clean dashboard with cards" names nothing. "Side menu, overview, bands from summary to detail, row of figures, one large chart, table" can be drawn and checked.

## 4b. Choose the layout of each component

The layout of the screen says which blocks it holds. A component layout says what stands where inside each block. The list is in `component-layouts/README.md`, with one file for each group: for each component its layouts, the usual place of every piece, and the choices that differ.

Read `component-layouts/README.md` completely. For each component of the screen, read its entry, compare its layouts, and write one name into the design file before the first element, for example `organism-chart-bars-figure-top`.

- The data decides first, then the layout that most take.
- A piece that leaves its usual place needs a reason that comes from the content. Write it beside the name.
- Exactly one piece leads in each component, and it is the usual one: the value of a stat, the name of an item, the title of a page header.
- Two layouts of one component on one screen need two jobs.
- "A card with the info" names nothing. `molecule-card-image-top-tags` can be drawn and checked.

**Names.** Every part has one name: level-component-variant, with the five levels of atomic design. `names.md` holds the convention, the list of atoms, molecules and organisms, and the form of the same name in code (`o-chart--bars-figure-top`, `o-chart__legend`). Use these names in the design file, in folders and in classes.

## 4c. An app is places, objects and moves

When the person asks for an app, one drawn screen is not the answer. Before drawing, list:
- **the places:** each line of the menu opens a real page, on the web and on the phone; a line that does nothing is removed;
- **the objects:** everything with a name (a person, a shift, an invoice) opens, and has a way back;
- **the work:** the list of what needs an answer, which gets shorter as the person works;
- **the moves:** each act shows its effect at once, with a way to undo it; other dates, a search, an empty state, a finished state;
- **the phone:** its own screens (a first screen, a list, a detail, a sheet that slides up, a bar at the bottom), never the web page made narrow.

Each part names the real product screen it comes from, in `takings.json`, before the first line of code. Each taking answers yes or no to its need, with the figure from your data: "needs few events of different length; we have 21 equal shifts: no". A no is struck, unless the person named that reference: then it is the bar, and you translate it to your data and write what changed.

**Parts are taken, never written by hand.** Search the component libraries first and build from ONE of them, so that sizes, spacing and states agree. Change only the brand colour and what fails contrast. Write a part yourself only when no library holds it, from the same tokens.

 No such file, no drawing. After a rejection the process starts again from step 1 and is never shortened.
Walk every place, object and move in a browser, as a person, on both sizes, before anyone sees it.

## 5. Read the rules, before the first line of the page

Read `rules/DIGEST.md` for every file of the first row, and for the file or files of each other row the screen matches. The digest holds each rule's name, its rule in short and its THRESHOLD: the floor a page must reach.
Open the full rule in its file when a threshold is unclear to you, and whenever the page fails one. If your context is compacted, the read is void: read again. Each new version of a screen is drawn after a read in the same working stretch.
**Fix every value before the first element:** one block with the text sizes (3 to 5), the weights (2), the spacing steps, the radii, one grey family and at most 2 accents, each with its one meaning. The page uses nothing else.
The full files of one app screen hold about 600,000 characters; their digest holds about 50,000.

| The screen holds | Read (in `rules/`) |
|---|---|
| every screen | `layout-choice.md`, `hierarchy-and-focal-order.md`, `color-and-shade-systems.md`, `typography-systems.md`, `spacing-systems.md`, `gestalt-grouping.md`, `layout-balance-composition.md`, `depth-shadow-light.md`, `aesthetic-usability-and-craft.md`, `accessibility-and-semantics.md`, `machine-made-marks.md` |
| a list or a table of records | `tables-and-lists.md`, `density-and-progressive-disclosure.md` |
| an answer, a value or an act that a model made | `assistant-and-generated-content.md` |
| a diagram: boxes, lines, a process | `diagrams.md` |
| figures, money, a chart or a meter | `data-and-money-legibility.md` |
| buttons, menus, row actions | `action-model-and-affordances.md` |
| a form, a setting, an edit | `forms-and-controls.md`, `errors-reversibility-undo.md` |
| a menu of screens, tabs, a path back | `navigation-and-orientation.md`, `cross-surface-consistency.md` |
| a dialog, a popover, a sheet | `dialogs-popovers-overlays.md` |
| an empty, first-run or no-result state | `empty-states-and-onboarding.md` |
| a status, a loading state, motion | `feedback-status-motion.md` |
| words a person reads: labels, messages, headings | `copy-and-language.md` |
| more than one language, or a script other than Latin | `language-and-locale.md` |
| a landing, marketing or showcase page | `showcase-pages.md` |

Write the look into `<page>.design.md`: 2 or 3 concrete words, then the value of each style setting it uses (listed in `aesthetic-usability-and-craft.md`, rule CRAFT-11, section "Style settings."). Where the person gave a brand, a look or a reference, quote their words exactly.
An effect the record does not pick stays off. A page with no record is checked against every default, and the defaults are quiet. The quiet defaults are a floor, never a look: every version has personality.

## 6. Structure first, then draw

1. **The frame of an app screen.** The app fills the window, with no frame around it. The menu stays in place, is set apart from the content, and never scrolls with it. An overview does not scroll.
2. **The layout in grey,** at each window size of step 1: the regions, their share, what the eye meets first. No card is mostly empty. Columns end on the same line.
3. **Draw in code, with the real data.** One full screen per version, at the real app size, in its own file: never several versions stacked in one document. Draw one version, unless the person asks for several; then each version has its own look AND its own idea. Never draw three layouts of one look.
4. **Everything rests, one thing opens.** The content itself is the picture: large, quiet, in one colour family. One accent has one meaning. The place that needs the person is open, with its detail and its act; the rest waits closed and opens on a press.
5. **A repair that adds an element removes another.** Count again after each repair: right repairs, added up, make a cluttered screen.
6. **Fit one taking at a time** inside the layout. When a taking fails, return to its source and read how the source met that need. An invention of yours comes last.
7. Once the person approves a structure, it is frozen. A later round changes it only on their word.

## 7. Walk the levels, from 0 upward

Stop at the first level that fails, fix, and start again from level 0.

**Level 0.**
1. Run the measuring check (`tools/measure/measure.mjs`) and the frame check (`tools/measure/frame.mjs`, with the kind of screen and the window sizes of step 1). Run the readability check (`tools/measure/readable.mjs`) on every view. Their figures are facts: a failure is a fault unless `<page>.design.json` lists that check under "exceptions" with the person's words (see `tools/measure/README.md`).
2. For every rule of every file you read, walk its Objective test. Measure, do not guess: count the text sizes, list the colours, read the spacing values. A rule below its THRESHOLD rung is a fault. A rule with nothing on this screen is not on this screen.
3. Take a screenshot at each window size, of the window only, never of the whole page. Look at each one.

**Level 1.** The look is written, and the page uses only what it picked. Every mark means something.

**Level 2.** Fill the table of step 2 again, from the screenshot alone. A cell you cannot fill from the screenshot is a fault. Count the words of each caption: one message per element.

**Level 3.** On the page itself:
- the swap test: name another product and say what breaks;
- the skin test against every line of `skeletons.md`;
- hide the words: what does the picture still say? Write it. Nothing means level 2;
- name the fact that the usual screen leaves out, and the decision it changes;
- do the act at the place it concerns, and watch the picture answer;
- a colour keeps one meaning, and the parts of a total add up to it.

Write one line per rule into `<page>.rules.md`: the rule id, then `met`, `fixed: <what changed>`, `not on this screen`, or `person's word: "<their words>"`.

## 7b. Your own critique, in rounds

Before any helper sees the screen, you judge it. Keep one file, `<page>.critique.md`, with one table per round: the fault, the place, the rule, the change.

1. Put your screen beside the best screen the person graded, at the same scale: sharp, then blurred and in grey (`tools/measure/compare.cjs`). Blurred, the first three things you see are the order of reading. Write them down.
2. Open every state at full size, one at a time: each panel, the confirm window, the empty, the filled and the finished state, each other page.
3. List every fault you see. Fix them all. Look again.
4. Stop when a round finds nothing. A screen that needed no second round was not looked at.
5. A repair can break something else: test what it touches. A test that reports nothing where something is certain has read nothing.

**No hand-over with a failing check.** A failing check is fixed, or the check itself is proven wrong and repaired. It is never reported as a detail.

## 8. The cold read, then a fresh rater

**A calibrated reader comes first.** Keep every screen the person graded, with their exact words, in one folder. A fresh helper derives the yes or no tests that separate the accepted screens from the rejected ones, runs them on the new screen at the person's window and zoom, and forecasts the person's words. Run any reading test on a rejected screen first: a test that passes it measures nothing. A model reads every word, also at a glance, so its cold read alone never proves clarity.

**The cold read comes next, and nothing is shown to the person before both pass.** Give a helper the screenshot alone: no product name, no purpose, no hint. It answers: what is this; who uses it; what is wrong right now; what would you press first; which part do you not understand. A wrong or unsure answer to one of the first four sends you back to step 4, not to a caption.


1. Give a helper that has not seen your reasoning three things only: the screenshots, the bar pictures, the pictures of your earlier screens and `rater-sheet.md`. Use its rating.
2. The rater names the weakest element. Redo that element, walk step 7 again, rate again.
3. With several versions, put every later round into the version closest to level 3. The other versions stay as they are.
4. Stop at level 3, or after 5 rounds. Report the level reached and what it still lacks.
5. With no helper, rate it yourself from the screenshot beside the bar pictures, as a strict jury of a design award would, and say that you rated it yourself.

## 9. When the person corrects the page

- Their word wins over a rule and over any reference. Write it as `person's word:` with their words quoted exactly. Never invent a quote. If you are unsure they asked for it, it is a fault: fix it.
- **A note on readability, colour or clutter is about the finish: the form stays.** Change the form only when the note is about the form.
- Each note names a class. Check every element of the screen for the same fault, and say how many places you checked.
- Never change a working element to pass a check. A check that asks for a worse design is a fault of the check: report it.

## 10. Report

1. The job, the kind of screen and the window sizes.
2. The five-line idea and the list of takings.
3. The level reached, the rater's weakest element, and what the page lacks for the next level. With several versions: the one you recommend, and why.
4. How many rules you checked: met, fixed, not on this screen, the person's word.
5. The names of the `<page>.design.md` and `<page>.rules.md` files.

If a rule file is missing, say so and name it. Do not make up its rules.
