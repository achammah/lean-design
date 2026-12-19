# Component Layout

Pillars: 1, 3.

---

### COMP-1 — Build from named parts, level by level
**Rule.** Name what you build with the five levels of atomic design: atoms, molecules, organisms, templates, pages. Each part has one name of three pieces: its level, its component, its layout. Choose the layout of each molecule and organism from the list before you draw it. "A card" is no layout; "molecule-card-image-top-tags" is one.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- The list holds 1,095 component layouts of 71 components. They come from 9,985 components written down piece by piece, on 2,344 pictures and in 44 published design systems.
- Two readers wrote down the same 40 pictures apart: they made the same choice on 349 of 379 points of the components that both named alike.
- Mechanism: a person has learned where the price of a plan or the state of an order stands. A part that keeps its usual places is read at once, and the attention goes to the content.
**Objective test.** The design file names one layout per component, and the code uses the same name in its short form (o-chart, o-chart--bars-title-top, o-chart__legend). A molecule does one job; an organism holds several jobs or a set of like things. A layout of your own is allowed where the list has none that holds the data; the file then says what each usual one fails to hold. The layout of the screen comes first (CHOICE-1).
**✗ WRONG.** A plan that says "a list, a card and a chart".
**✓ RIGHT.** A plan that says: "organism-chart-bars-figure-top; organism-list-avatar-first-two-lines-value-end".
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** the parts have no names and their pieces stand where there was room `[derived]`.
- **5 — THRESHOLD:** each component follows a named layout or says why it leaves it `[derived]`.
- **10 — ✓** two people who read the plan draw the same screen `[derived]`.
**Weight.** high (3): it decides what stands where, on every part.

### COMP-2 — One piece leads in each component
**Rule.** In each component exactly 1 piece is the strongest, and it is the one that people know for this component: the value of a stat, the title of a page header, the price of a plan, the chosen tab.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- The strongest piece, on real screens: the value in 98% of stats, the title in 95% of page headers and in 95% of first bands of sites, the price in 74% of plans.
- Mechanism: when two pieces shout, the eye reads none first. When another piece than usual shouts, the eye reads the wrong one.
**Objective test.** Blur each component. One dark place is left, and it is the piece that answers the question of the component. Labels, units, notes and dates are never it.
**✗ WRONG.** A stat whose label is as large and dark as its number.
**✓ RIGHT.** A small grey "Collected this week" over a large dark $184,620.
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** nothing leads, or a label leads `[derived]`.
- **5 — THRESHOLD:** one piece leads in every component `[derived]`.
- **10 — ✓** the leading pieces of all components together tell the story of the screen `[derived]`.
**Weight.** high (3): the first look reads only these.

### COMP-3 — The name of a block stands at its top left
**Rule.** A block that has a name carries it at its top left: a chart, a table, a list, a form, a dialog. What the name is about (a period, a place, a count) stands beside it or under it, in grey.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- Titles at the top left: 279 of 294 charts, 101 of 105 tables, 312 of 322 lists, 110 of 122 forms.
- The second line stands under the title: 101 of 111 charts, 121 of 135 page headers.
- Mechanism: the eye starts at the top left of each block, so the name is read before the content.
**Objective test.** Cover all but the top left corner of each block. The names alone tell what is on the screen. A block without a name is allowed where the block over it already names it. A centred name stands only in a dialog, an empty state or a first band of a site.
**✗ WRONG.** A chart with its title centred under the plot.
**✓ RIGHT.** "Receivables" at the top left, "Tue, Mar 11" beside it in grey.
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** names stand in different corners, or are missing `[derived]`.
- **5 — THRESHOLD:** every named block has its name at the top left `[derived]`.
- **10 — ✓** the names alone, read from the top, say what the screen is for `[derived]`.
**Weight.** med (2): it holds for every block of a work screen.

### COMP-4 — What acts on a block stands at the right end of its first line
**Rule.** The act of a block stands on the line of its title, at the right end. The main act is the last one. At most 2 acts are written out; the rest go behind one sign.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- Main button at the right end: 264 of 268 top bars, 54 of 56 page headers, 48 of 64 toolbars.
- Signs at the right end: 88 of 99 lists. Close sign at the right: 30 of 33 dialogs, 60 of 62 alerts.
- Mechanism: the line reads as a sentence, first the thing, then what can be done with it.
**Objective test.** For each block, find its act with the pointer at the right end of the first line. An act for one item stands on that item, never in the head. The rank of the buttons follows AFFORD-2.
**✗ WRONG.** "New invoice" at the left of the title, "Export" under the table.
**✓ RIGHT.** "Invoices" at the left, "Export" and the filled "New invoice" at the right of the same line.
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** acts stand under, over and beside their blocks `[derived]`.
- **5 — THRESHOLD:** the act of each block stands at the right end of its first line `[derived]`.
- **10 — ✓** the act of any block is found on the first try `[derived]`.
**Weight.** med (2): it decides where the hand goes.

### COMP-5 — A figure has its label over it and its change under or beside it
**Rule.** In a stat, the small label stands over the value. The change and what it is compared with stand right under the value or on its line, and never before it.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- On 320 stats: the label stands over the value in 73% and under it in 17%. The change stands over the value in 2%.
- Mechanism: the label asks, the value answers, the change comments. This is the order in which a person needs them.
**Objective test.** Read each stat from the top: what, how much, better or worse. All stats of one row have the same order, so that one look runs along the values. A label under the value is for a row of large figures on a site.
**✗ WRONG.** A green +12% on the first line, the number under it, the name at the foot.
**✓ RIGHT.** "Overdue", then $41,960, then "12 invoices" in red.
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** the order differs from one stat to the next `[derived]`.
- **5 — THRESHOLD:** label, value, change, in this order, on every stat `[derived]`.
- **10 — ✓** the values of the row can be read alone, along one line `[derived]`.
**Weight.** med (2): stats are on most overviews.

### COMP-6 — An item starts with its sign and ends with its answer
**Rule.** In a list, each item starts at the left with the sign that people recognise it by, then its name with at most one line under it, and ends at the right with the one fact that they look for.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- At the left: the avatar on 55 of 63 items, the image on 40 of 56. At the right: the arrow on 29 of 32.
- 81% of list items have one or two lines of words.
- Mechanism: two edges are read down: the left one to find the item, the right one to compare.
**Objective test.** Put a ruler down the left edge, then down the right edge: each gives one kind of thing. An item has at most 2 lines of words; a third line means that the item is a card. A sign that is the same on every item goes.
**✗ WRONG.** The same folder sign on forty lines, and the amount in the middle of the text.
**✓ RIGHT.** A face, a name with "Invoice 2041" under it, and the amount at the right edge.
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** the fact that is looked for stands at another place on each item `[derived]`.
- **5 — THRESHOLD:** one kind of thing at each edge `[derived]`.
- **10 — ✓** a person finds an item by the left edge and judges it by the right edge, with no reading between `[derived]`.
**Weight.** high (3): lists are the body of most work screens.

### COMP-7 — A table has its names first and its heads always
**Rule.** The first column holds the name of the record. Before it stands only a box to choose the line, or a sign. Each column has a head. Facts follow in the order in which people ask for them, and the acts of a line stand at its right end.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- 85% of tables have column heads. The box to choose stands at the left on 46 of 46 tables.
- The name stands in the left third on 167 of 219 tables.
- Mechanism: a fact without its name at the left must be traced back along the line.
**Objective test.** Cover all columns but the first: each line still says which record it is. Heads stay in view while the table scrolls. Numbers stand at the right edge of their column (TABLE-5). A table without heads is a list, and follows the rule for items.
**✗ WRONG.** A first column of codes, with the customer in the fourth column.
**✓ RIGHT.** A box, the customer with a face, the invoice, the amount, the due date, the state.
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** the lines cannot be told apart by their first column `[derived]`.
- **5 — THRESHOLD:** names first, a head on each column, acts at the right end `[derived]`.
- **10 — ✓** the order of the columns is the order of the questions that people ask `[derived]`.
**Weight.** high (3): a table with the wrong first column is searched, not read.

### COMP-8 — A chart says what it shows before it shows it
**Rule.** Over the plot stand, from the left, its title or its figure, and at the right the choice of the period. Axis words stand at the left and at the foot. Colours are explained on top of the plot or at the marks themselves.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- On 485 charts, a title or the figure stands over the plot in 74%. With a legend, it stands on top or under the plot more often than at the side (22% against 3% of all charts).
- 75% of charts have no legend at all.
- Mechanism: a plot without a title is a puzzle. The eye needs the question before the shape.
**Objective test.** Cover the plot: the words over it still say what is measured, for what and for when. The main number, where there is one, is printed over the plot or at its point (DATA-4). A legend with one entry goes.
**✗ WRONG.** A plot with a title in a tooltip and a box of colours at its right.
**✓ RIGHT.** "Collected this week" and $184,620 over the bars, three colour points beside it, week, month and quarter at the right.
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** the plot comes first and its meaning is searched `[derived]`.
- **5 — THRESHOLD:** the title or the figure stands on top, and the choice at the right `[derived]`.
- **10 — ✓** the answer is known before the plot is read, and the plot proves it `[derived]`.
**Weight.** med (2): for every chart of an app.

### COMP-9 — A side menu goes from the product to the person
**Rule.** From the top: the product or the workspace, then search, then the places, then at the foot the settings and the person. Each place has its sign at the left, its word, and a count at the right only where something waits.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- On 476 side menus: the logo at the top left on 241 of 253, the person at the foot on 81 of 133.
- 79% carry a sign and a word on each line; 18% are signs only.
- Mechanism: the corners hold what is used rarely, the middle holds what is used all day.
**Objective test.** More than seven places are split into two or three groups with a small name or a free space between them (NAV-1). A count stands on at most three places. On a phone the menu becomes a bar at the foot (CHOICE-1).
**✗ WRONG.** The person at the top, the logo at the foot, and a grey zero on every line.
**✓ RIGHT.** The workspace on top, seven places, "Queues" as a group name, the person at the foot.
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** the order follows the order in which the pages were built `[derived]`.
- **5 — THRESHOLD:** product, places, person, in this order `[derived]`.
- **10 — ✓** each place is found by its position after two days `[derived]`.
**Weight.** med (2): it is on every screen of the app.

### COMP-10 — An alert reads from its sign to its act
**Rule.** An alert has its sign at the left, its words in the middle, and its act or its close sign at the right. With two lines, the first says what happened, the second what to do.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- The sign stands at the left on 98 of 111 alerts, the close sign at the right on 60 of 62.
- 56% of alerts have one line of words.
- Mechanism: the sign gives the kind, the words the fact, the right end the way out.
**Objective test.** Read it in one breath. An alert with an act never has a close sign as its only other way out when the problem stays. Its words follow ERR-2.
**✗ WRONG.** A red box with a title, four lines of text and the button in a second row.
**✓ RIGHT.** A sign, "12 reminders did not leave", and "Send again" at the right.
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** the act is missing or under the text `[derived]`.
- **5 — THRESHOLD:** sign, words, act, on one line `[derived]`.
- **10 — ✓** the act solves the problem from the alert itself `[derived]`.
**Weight.** low (1): small, and read under stress.

### COMP-11 — An empty place says what will stand there and gives one act
**Rule.** An empty state is, from the top: a sign or a drawing, a short title, one line of text, one act.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- On 63 empty states: a sign or a drawing on top on 71%, a line of text under the title on 92%, at most two buttons on all.
- Mechanism: a person who sees nothing asks: is it broken, or is it my turn?
**Objective test.** The title names the thing that is missing, the text says when it appears, and the act makes the first one. It stands where the first item will stand (EMPTY-1).
**✗ WRONG.** A large drawing and "Nothing here yet".
**✓ RIGHT.** A small sign, "No visits planned", "Visits of this week appear here", and "Plan a visit".
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** a blank area, or a joke `[derived]`.
- **5 — THRESHOLD:** sign, title, one line, one act `[derived]`.
- **10 — ✓** the act leads to the first item in one step `[derived]`.
**Weight.** low (1): seen once by each person, on the first day.

### COMP-12 — A plan shows its name, its price, its act and what it holds
**Rule.** A plan is, from the top: the name, the price with its unit, the act, and the list of what it holds with a sign before each line. All plans of a page have these parts at the same heights.
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- On 68 plans: the name at the top left on 50 of 52, the price in the top third on 52 of 66. 87% have a sign before each thing they hold.
- The button stands over the list on 35% and under it on 54%.
- Mechanism: plans are compared along lines. A part at another height breaks the line.
**Objective test.** Draw a line through the prices, one through the buttons and one through the first lines of the lists: all three are straight. The button goes over the list when the lists differ in length. One plan at most is marked.
**✗ WRONG.** Three plans with the button at three heights.
**✓ RIGHT.** Name, $24 per month, "Start", then six lines with a tick.
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** the parts stand in another order on each plan `[derived]`.
- **5 — THRESHOLD:** the same parts at the same heights on all plans `[derived]`.
- **10 — ✓** the difference between two plans is read along one line `[derived]`.
**Weight.** low (1): for pages that sell.

### COMP-13 — The first band of a site: title, one text, at most two acts
**Rule.** From the top: the title, one text of a few lines, then the acts, the main one first. A small line over the title stands only when it tells a fact (HIER-12).
**Grounding.** Counted on real screens and published components `[derived]`; no book states it as a floor:
- On 450 first bands: two buttons on 33%, one on 26%, three or more on 0%.
- The main button stands in the lower third on 226 of 249.
- Mechanism: what it is, why it matters to me, what I do now.
**Objective test.** The title alone says what the thing is. The text adds one reason. The second act is a quieter one for people who are not ready. The picture stands beside, under or behind the words, never between the title and the acts.
**✗ WRONG.** A title, a picture, three lines, four buttons and a row of logos in one window.
**✓ RIGHT.** A title of eight words, two lines of text, "Start" and "See it work".
**Crop.** none (a count over components, kept with the list of component layouts).
**Score — grounded ladder (0→10).**
- **0 — ✗:** the act is out of view, or there are four `[derived]`.
- **5 — THRESHOLD:** title, text, at most two acts, all in the first window `[derived]`.
- **10 — ✓** a stranger says after five seconds what it is and what to press `[derived]`.
**Weight.** med (2): it is the page most people see.
