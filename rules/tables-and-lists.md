# Tables & Lists

Pillars: 2, 3.

---

### TABLE-1 — Rows scannable, differentiated, never horizontally scrolled
**Rule.** Long text-only lists need per-row visual differentiators (icons/thumbnails/previews); a text list must never require horizontal scrolling to read an item (spreadsheet-class tables with frozen headers are the sanctioned exception). A truncated value always has a way to its full value `[derived]`: wrap first; else an expand, a detail link, or a tooltip that also opens on focus and on tap, never on hover alone. Each kind of field has one overflow mode, and a row folds its decorations before it truncates what matters; a list that can pass about 50 to 1000 rows renders only what is visible or pages it `[derived]`.
**Grounding.**
- About Face, p.602 — icons in listviews are what make rows differentiable at scanning speed.
- About Face design principle, p.603
- About Face on horizontal scroll, p.606 — the first letters are exactly what scanning keys on, so scrolling destroys legibility and continuity; scroll text horizontally only in large tables such as spreadsheets, with locked headers for context (p.606)
- Mechanism: users scan lists by shape and leading characters, not by reading; a differentiator per row and intact item-starts are what keep the scan possible.
**Objective test.** (a) Any list of ≥10 similar text items: ≥1 visual differentiator (icon, thumbnail, color chip, avatar) per row; on an app screen a chip in colour on every row follows COLOR-3: colour marks the exception `[derived]`; a pure-text list with zero differentiators fails; on a narrow screen the differentiator may fold away as (b) says, its fact kept in a muted second line. (b) Any text list/column that is not a spreadsheet-class table with frozen row/column headers: reading a single item's full text must never require horizontal scroll — wrap, or truncate with ellipsis + a route to the full value that works without a pointer (an expand, a detail link, or a tooltip that also opens on focus and on tap), instead; any h-scroll to read = fail; a full value reachable by hover alone = flag `[derived]`. Overflow modes `[derived]`: names and titles wrap (two lines are fine); secondary text truncates at its end; file names, emails and paths truncate in the middle; numbers, amounts and dates never truncate. Put a 60-character unbroken name and email in each row at 400px: the text column shrinks, and the avatar, icon, badge and row actions never do. An empty optional field leaves no orphan separator, label or blank line, and a figure with no data keeps its dash (DATA-8). When text wraps, the avatar aligns to its first line. A box of fixed height that scrolls shows a scrollbar, or an edge fade where the system scrollbar hides itself at rest; the page never hides the scrollbar (FORM-9). On a narrow screen the row drops avatars, icon squares and chips first and moves their facts into a muted second line. (c) `[derived]` The rows of one table are separated by ONE means: space or a hairline; a wide table may take stripes instead, and then it has no row lines. (d) `[derived]` Row height: 48px in the standard band and 40px in the dense band, with a cell padding of 12px by 16px; lower only in a tool that states the dense band (SPACE-1), and never under the target floor of SPACE-6 where the row is clicked: 32px with a pointer, 44px wherever touch is possible. (e) `[derived]` Long lists: load 1000 rows, and the page holds about 100 row nodes or fewer, or the list pages; a ranked list past 10 rows ends with "Show more". (f) `[derived]` A list of people or companies, a summary card included, names each one in text and says why it is listed (what is owed, what is late, what changed). An initials disc stands only beside its name: discs of initials in place of names = fail. (c) Names `[derived]`: in a set of ≥3 like items (rows, cards, blocks of a schedule), each name stands on at most 1 item; two items that would carry the same name show what differs in the name itself, never only in a smaller line under it. Measured on 29 graded screens: the check flags 6 of 7 rejected screens and 0 of 22 accepted ones.
**✗ WRONG.** A file manager shows 200 files as bare filename text in one narrow column — no type icons, long names cut off behind a horizontal scrollbar, so identifying a file means scrolling every row. An amount cut to "€12,4…" while an avatar keeps its 40px; all 5,000 rows in the page, and the scroll stutters. A card titled Late payers that shows four tinted discs of initials and nothing else.
**✓ RIGHT.** Each row carries a small file-type icon before the name; the name column wraps, or truncates in the middle so the extension stays, with the full name on hover, focus and tap — every row identifiable without a single horizontal scroll. The avatar drops at 375px while the amount stays whole; a virtual list, and a ranking that shows 10 rows and "Show more". The card lists each payer by name with the amount and the days late.
**Crop.** AF-16.
**Score (0–10).**
> - **0** — a qualifying list (≥10 similar text items) is pure undifferentiated text AND requires horizontal scroll to read a single item fully *(source: About Face #27 "0"; p.606 first-letters-hidden mechanism)*.
> - **2** — either the missing-differentiator problem or the horizontal-scroll problem is present, not both *(About Face #27 "3")*.
> - **4** — differentiators exist per row, no h-scroll needed, but differentiators are generic/identical on every row (decoration, not information) *(About Face p.603 "distinguish... with graphic icons," partially met)*.
> - **5 — THRESHOLD:** a visual differentiator (icon/thumbnail/avatar/chip) exists per row on every qualifying list, AND no text-list item requires horizontal scroll to read fully (spreadsheet-class frozen-header tables exempt), AND in every set of ≥3 like items each name stands on at most 1 item `[derived]` *(About Face #27 "5-6"; p.602, p.606)*.
> - **6** — + overflow values are recoverable in place (wrap, or ellipsis with the full value on hover, focus and tap; never by hover alone) rather than hard-clipped *(About Face p.606 mechanism, [derived] extension)*.; each field keeps its own overflow mode, and numbers, amounts and dates are never cut *([derived])*
> - **8** — + differentiators convey real per-row information (file-type-specific icons, status-specific marks), not generic bullets *(About Face #27 "7-8")*.; a list that can grow long is virtual or paged *([derived])*
> - **10** — full craft: informative differentiator per row + wrap, or ellipsis with a route to the full value, on every column + zero horizontal scroll anywhere *(About Face #27 "9-10")*.
> Score = highest rung whose condition + all below hold. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** med (2) — About Face: med.

### TABLE-2 — Default order tells the story (or hides it)
**Rule.** Choose the default sort for meaning (severity/magnitude/recency); offer resort for the data's other stories.
**Grounding.**
- Designing Interfaces, the alphabetical failure: sorted alphabetically, the Texas cancer-mortality data prompts no interesting questions (p.441).
- The numeric fix, pp.441–442.
- Mechanism, p.442 — order is a legibility decision, and a bad default actively buries the finding.
- Full system treatment → DATA-5.
**Objective test.** For any table/chart of ≥10 rows presenting a quantitative metric: (a) a sort control exists for at least the numeric column of primary interest — its absence = fail; (b) the default order is meaningful (severity/magnitude/recency); an arbitrary default (alphabetical/insertion order where a meaningful order exists) = fail.
**✗ WRONG.** A findings table lists issues in insertion order while a severity column sits unsortable — the one critical finding lands at row 14, indistinguishable in position from trivia.
**✓ RIGHT.** Default severity-descending, the outlier at row 1; one click on any column header re-sorts to expose the data's other stories.
**Crop.** DI-04.
**Score (0–10).**
> - **0** — a ≥10-row quantitative table has a fixed, non-meaningful default order (alphabetical/insertion) AND no sort control at all *(source: Designing Interfaces #15 "0"; p.441 alphabetical-failure example)*.
> - **2** — a sort control exists but only for a non-primary column, or only via a hidden/overflow menu *(Designing Interfaces #15 "3")*.
> - **4** — a sort control exists on the primary numeric column but the default order is still arbitrary and buries the outlier *(Designing Interfaces p.441-442, partial)*.
> - **5 — THRESHOLD:** a sort control exists for at least the numeric column of primary interest *(Designing Interfaces #15 "5-6")*.
> - **6** — + the default order is meaningful (severity/magnitude/recency-keyed), even if the outlier isn't yet in the top rows *(Designing Interfaces p.442 "sorting... reveal unexpected relationships")*.
> - **7** — + the currently sorted column is visibly indicated (arrow/highlight), direction not yet shown *([derived] — feedback extension of the book's sort mechanism)*.
> - **8** — multiple columns are user-sortable with clear visual feedback on both sorted column AND direction *(Designing Interfaces #15 "7-8")*.
> - **9** — + the default order's most consequential row sits in the top 3, matching the Galveston-outlier standard *(Designing Interfaces p.441-442 Fig. 9-8 example)*.
> - **10** — sorting surfaces genuine outliers/relationships immediately and multiple sort dimensions are combinable *(Designing Interfaces #15 "9-10")*.
> Score = highest rung whose condition + all below hold.
**Weight.** med (2) — Designing Interfaces: med (high for exploratory data tables, low for short fixed-order lists).

### TABLE-3 — Position effects: start and end are prime slots
**Rule.** First and last items get disproportionate recall and pick-rate; critical actions/rows never sit buried mid-sequence without compensating distinctiveness.
**Grounding.**
- Universal Principles, p.220
- The measured real-world stake, p.221 — tied explicitly to the 2000 Florida "butterfly ballot": position alone moves choices, before any content is read.
- Compensation mechanism: a mid-list item can only carry importance via isolation-effect distinctiveness — "If everything is highlighted, then nothing is highlighted." (p.254)
**Objective test.** For any list/menu/form of ≥7 items: identify the single most consequential item (default choice, primary CTA, critical/destructive action); it sits at position 1 or the last position, not positions 3 through (n−2). If it must be mid-list, verify a distinct visual treatment (color block, weight, separation) carries it — mid-list AND styled like siblings = fail.
**✗ WRONG.** A 12-item settings menu buries "Permanently delete all data" at position 7, visually identical in weight to the 11 routine options around it.
**✓ RIGHT.** The destructive option moves to the end of the list (recency-favored, matching the danger-convention slot) — or stays mid-list only inside a visually distinct danger-red block.
**Crop.** UP-06.
**Score (0–10).**
> - **0** — in a list/menu/form of ≥7 items, the single most consequential item (default choice, primary CTA, critical/destructive action) sits in the dead-middle positions with no distinctiveness treatment *(source: Universal Principles "Serial Position Effects" "0"; p.220)*.
> - **2** — the item sits near but not at an end (position 2 or n−1), still with no compensating treatment *(Universal Principles "Serial Position Effects" "3")*.
> - **4** — the item sits at position 1 or the final position, but emphasis ratio across the list exceeds ~35% (nothing else stands out, diluting the win) *(Universal Principles "Von Restorff" "0-3", cross-checked)*.
> - **5 — THRESHOLD:** the item sits at position 1 or the final position, OR (if mid-list) carries a von-Restorff-style distinctive treatment compensating for position *(Universal Principles "Serial Position Effects" "5-6"; p.221 ballot-position stake)*.
> - **6** — + emphasized-element ratio across the qualifying list is at or below ~20%, so the compensating treatment actually reads as distinct *(Universal Principles "Von Restorff" "5-6"; p.254 "if everything is highlighted, nothing is")*.
> - **8** — threshold met, placement additionally matches convention (danger options at the end, primary defaults first) for the item's actual semantics *(Universal Principles "Serial Position Effects" "7-8")*.
> - **10** — position AND (where relevant) isolation treatment both correctly applied, no consequential item anywhere left unmarked mid-list, emphasis ratio never dilutes the signal *(Universal Principles "Serial Position Effects" "9-10" + "Von Restorff" "9-10")*.
> Score = highest rung whose condition + all below hold.
**Weight.** med (2) — Universal Principles: med.

### TABLE-4 — Cells can group; columns aren't sacred
**Rule.** Related data (name+role, amount+type) can share one visually-hierarchical cell, cutting column count and adding scannability; one-datum-per-column is habit, not law — reserve separate columns for what must sort independently.
**Grounding.**
- Refactoring UI, p.244
- The book's own demonstration: a 6-flat-column policy-holder table (Name/Role/Policy/Policy Type/Location/Status) drops to 4 richer columns by merging Name+Role and Policy-amount+Policy-type into two-line hierarchical cells (p.244).
- Broader mechanism, pp.241–243 — inherited component conventions are conditioning, not constraints; sortability is the only real reason a datum needs its own column.
**Objective test.** Count columns holding naturally-paired fields (name+role, amount+type, city+state): any pair that is not independently sorted or filtered is a merge candidate into a two-line hierarchical cell (primary field prominent, secondary field smaller/lighter). A table where every such non-sortable pair still occupies separate flat equal-weight columns = fail.
**✗ WRONG.** Name / Role / Amount / Type / Location / Status as six flat equal columns — none of Role, Type independently sortable, every cell the same visual weight, nothing scannable.
**✓ RIGHT.** "Name over role" and "amount over type" merged into two-line cells — four columns, primary values prominent, secondary values smaller and lighter: hierarchy built into the table itself.
**Crop.** RU-11.
**Score (0–10).**
> - **0** — every table column holds exactly one atomic field despite clearly-related pairs (name+role, amount+type, city+state), none independently sorted or filtered *(source: Refactoring UI #34 "0"; p.244 6-column ✗)*.
> - **2** — a partial attempt exists (1 of several related-column pairs merged) *(Refactoring UI #34 "3")*.
> - **4** — ≥1 pair merged into a shared cell, but fields sit on two lines of equal size/weight (stacked, not hierarchical) *(Refactoring UI #34 "5-6", partial — hierarchy not yet built)*.
> - **5 — THRESHOLD:** no non-sortable, naturally-paired field sits in a separate flat equal-weight column (all such pairs merged, or none exist) *(Refactoring UI p.244)*.
> - **6** — + merged cells render the primary field prominent and the secondary field smaller AND lighter (≥2 visual channels differ) *(Refactoring UI #34 "5-6"; p.244 own demonstration: 6 columns → 4)*.
> - **8** — richer, purpose-fit merged-hierarchy treatment applied consistently across every qualifying pair in the table *(Refactoring UI #34 "7-8")*.
> - **9** — + every field that is independently sorted or filtered still keeps its own column (no sort/filter target buried inside a merge) *([derived] — sortability carve-out from p.244's own "if a column doesn't need to be sortable" clause)*.
> - **10** — matches the book's own worked example exactly: naturally-paired fields merged into two-line hierarchical cells, sortable fields left standalone, column count reduced with zero information loss *(Refactoring UI #34 "9-10"; p.244)*.
> Score = highest rung whose condition + all below hold.
**Weight.** low (1) — Refactoring UI: low (delight/polish opportunity, rarely the primary usability defect).

### TABLE-5 — Numeric columns: right-aligned, uniform precision/units
**Rule.** Right-align numbers so decimals stack for at-a-glance comparison; one precision and one unit notation per column. In a comparison table the best value of each row is one weight step heavier, and the cells carry no fills `[derived]`.
**Grounding.**
- Refactoring UI, p.130
- Mechanism: magnitude comparison is done visually by digit position — decimals stacked in one vertical line let the eye read magnitude from length alone; left-aligned or mixed-precision figures scatter the decimal point so every comparison becomes a re-read.
- Uniform precision/units is the same mechanism extended: a column mixing 2dp and 0dp (or "€" and "EUR") breaks the digit-position alignment the right-align just bought. System framing → DATA-8.
**Objective test.** (a) `text-align: right` (or equivalent) on every currency/quantity/percentage column — a left-aligned numeric column = fail. (b) One decimal precision per column: mixed precisions (2dp and 0dp in the same column) = fail. (c) One unit notation per column; verify decimal points fall at a single horizontal position down the column. (d) `[derived]` In a comparison table, one weight step marks the best value of each row; a cell fill in green, amber or red = fail.
**✗ WRONG.** A price column left-aligned, mixing "1,200" with "89.50" and "€14" — decimal points at three different horizontal positions, magnitudes unreadable at a glance. A plan table with green, amber and red cells.
**✓ RIGHT.** Prices right-aligned at uniform 2dp with one currency notation — every decimal in one vertical line, magnitude readable from row length alone. Plain cells; the best value of each row at weight 600.
**Crop.** RU-21.
**Score (0–10).**
> - **0** — a numeric table column is left-aligned (decimals don't line up) *(source: Refactoring UI #17 "0"; p.130 "right-align them")*.
> - **2** — column is right-aligned but mixes ≥2 decimal precisions (e.g. 2dp with 0dp) in the same column *(Refactoring UI p.130 mechanism, [derived] extension — mixed precision breaks the same digit-position alignment)*.
> - **4** — right-aligned, single precision, but mixes unit notations ("€" and "EUR") within the column *([derived] — same alignment mechanism, unit axis)*.
> - **5 — THRESHOLD:** every currency/quantity/percentage column is right-aligned, with one decimal precision and one unit notation throughout *(Refactoring UI #17 "5-6"; p.130)*.
> - **7** — threshold met consistently across all relevant screens/tables in the surface, not just one instance *(Refactoring UI #17 "7-8")*.; in a comparison table the best value per row is one weight step heavier, and no cell is filled *([derived])*
> - **8** — + decimal points (or implied decimal position for integers) verified to fall at a single horizontal position down the column (tabular figures) *(Refactoring UI p.130 "decimal... always in the same place")*.
> - **10** — matches the ✓ example exactly: fully right-aligned table, uniform precision/notation, decimals stacked in one vertical line, magnitude readable from row length alone *(Refactoring UI #17 "9-10"; p.130)*.
> Score = highest rung whose condition + all below hold.
**Weight.** med (2) — Refactoring UI: medium.

### TABLE-6 — List chrome only when there's something to act on
**Rule.** Filter bars, sort controls, and search boxes over an empty (or trivially small) list are dead chrome; hide content-dependent controls until content exists. A tab row with one tab is hidden `[derived]`.
**Grounding.**
- Refactoring UI, p.236
- The book's own demonstration: the discounts panel hides its All/Active/Scheduled/Expired filter tabs when no discount exists, leaving headline + CTA (p.236).
- Mechanism, p.236 — dead controls in that first frame add choice-noise, imply complexity, and compete with the one action that matters (creating the first item).
**Objective test.** Render every list view with zero data: any visible filter bar, sort control, tab row, or search box above the empty body = fail. The empty render shows only a headline, encouraging copy, and the create/primary CTA. (Same check at trivially-small counts: a filter set with fewer items than filter options is dead chrome.) `[derived]` A panel with a single tab shows no tab row until a second view exists.
**✗ WRONG.** A full All/Active/Scheduled/Expired tab bar plus a search box rendered above "No discount codes yet" — six controls, none of which can do anything. A lone "Overview" tab over a panel.
**✓ RIGHT.** Chrome hidden at zero data; a headline, one line of encouraging copy, and a single "Create discount" CTA — the tabs and search appear with the first record. No tab row until a second view exists.
**Crop.** RU-10.
**Score (0–10).**
> - **0** — full content-dependent chrome (filter tabs, sort, search) renders over every zero-data view, with no icon/copy/CTA — a bare status string at best *(source: Refactoring UI p.236)*.
> - **2** — chrome is hidden in ≥1 empty view but still rendered in ≥1 other empty view (inconsistent) *([derived] — partial application of the book's own pattern)*.
> - **4** — chrome hidden at zero data throughout, but the empty render shows only one or two of {headline, encouraging copy, CTA} *(Refactoring UI p.236, partial)*.
> - **5 — THRESHOLD:** no filter bar, sort control, tab row, or search box is visible above any empty list body *(Refactoring UI p.236 discounts-panel demonstration)*.
> - **6** — + the empty render shows all three of: a headline, encouraging copy, and a single create/primary CTA *(Refactoring UI p.236 "Empty states are a user's first interaction")*.
> - **8** — full pass — illustration, copy, prominent CTA, AND dead chrome hidden until content exists, across every list view on the surface *(Refactoring UI #32 "7-8")*.
> - **9** — + no filter/tab set has more options than the items it filters at trivially-small counts *(Refactoring UI p.236 mechanism, [derived] extension to the small-count case)*.; no tab row holds a single tab *([derived])*
> - **10** — matches the ✓ examples exactly: Contacts-style illustration + encouraging copy + prominent CTA, filter tabs/search fully hidden until the first record exists *(Refactoring UI #32 "9-10"; p.236)*.
> Score = highest rung whose condition + all below hold.
**Weight.** med (2) — Refactoring UI: medium.

### TABLE-7 — Selection is a first-class state [derived]
**Rule.** In master-detail patterns the selected row/item is unmistakably marked (≥2 simultaneous cues, never one subtle shade) and its selection visibly drives the detail region — the list item and its detail read as one connected unit. A selected row or tile takes a pale accent tint with a hairline ring, never an underline or a side edge, and a bulk-action bar floats without moving the table `[derived]`.
**Grounding.** Derived — three books each supply one leg:
- Krug (cue strength), p.109 And, p.109
- Universal Principles (binding to the detail region), p.246 — a shared region/accent binds row and pane harder than adjacency can.
- About Face (state as a control's duty), p.596 — a selectable row is a control; its rendering must announce that it IS the selection.
- Convergence: a selected master row is simultaneously a "you are here" marker (needs doubled cues), a state-bearing control (must show its state at rest), and one half of a connected unit with the detail it drives (needs uniform connectedness) — the master-detail application is the synthesis of all three.
**Objective test.** (a) The selected item carries ≥2 independent visual cues vs siblings (of: fill, a full outline, weight, icon, size; never a colored bar down one side of the row: CRAFT-5) — a single-channel difference such as a slightly darker shade = fail; a fill that marks the selected row or tile is a tint of the accent of 6 to 15 percent, never the accent at full strength, paired with a 1px ring of the accent near 20 percent, never an underline or a side edge, and hover is the next neutral step `[derived]`. (b) A visible connection (shared accent color, aligned/continuous edge, pointer) ties the selected row to the detail pane. (c) Changing selection visibly repopulates the detail region within FEED-1's response budget. (d) A fresh screenshot at rest suffices to state which item is selected. (e) `[derived]` Tick a row: a floating bar shows the count and the actions, the table top does not move, and Escape clears the selection.
**✗ WRONG.** The active claim row rendered 5% darker grey — same weight, no second cue, nothing tying it to the right-hand panel; a screenshot cannot say which claim the detail pane shows. Selection shown by an underline; a bulk bar that pushes the table down.
**✓ RIGHT.** Row filled in the accent tint with a hairline ring + bold title + a chevron toward the pane (four cues), the same accent color heading the detail pane it drives — row and pane read cold as one unit. A floating bar "3 selected · Archive · Delete" over a table that stays still.
**Crop.** KR-05.
**Score (0–10).** [derived — rungs synthesized from Krug #15, Universal Principles "Uniform Connectedness", About Face #25]
> - **0** — no distinguishable selected state exists at all (active and inactive rows render identically), AND nothing connects row to detail pane *(source: Krug #15 "0"; About Face #25 "0")*.
> - **2** — exactly 1 weak channel differs (a slight shade difference only) — the subtle-failure case named explicitly — and the row-detail tie rests on adjacency/layout alone *(Krug #15 "3"; Universal Principles "Uniform Connectedness" "3")*.
> - **4** — exactly 1 clear channel differs (e.g. a distinct fill only), state is technically readable at rest, but no shared visual device ties row to detail *(Krug #15 "5-6" partial; About Face #25 "5-6")*.
> - **5 — THRESHOLD:** the selected item carries ≥2 independent visual cues vs siblings (of: fill, a full outline, weight, icon, size), AND a visible device (shared accent color, aligned/continuous edge, pointer) ties the selected row to the detail pane *(Krug #15 "7-8" for cue count; Universal Principles "Uniform Connectedness" "5-6" for the tie; About Face p.596 "duty... to inform users of their current state")*.
> - **7** — + changing selection visibly repopulates the detail region within FEED-1's response budget *([derived] — About Face's control-state duty extended to the live update)*.
> - **8** — threshold met and the grouping/connection region is visually clean (no double-boundaries, no crowding), legible at a glance *(Universal Principles "Uniform Connectedness" "7-8")*.; a bulk-action bar floats over the table without moving it *([derived])*
> - **9** — ≥3 simultaneous channels distinguish the active/selected item (per Krug's own "unmissable" standard) *(Krug #15 "9-10")*.
> - **10** — a fresh static screenshot at rest suffices to state which item is selected, cues + connection + live-update all matching the ✓ case (filled row + bold title + chevron, same accent heading the detail pane) *(Krug #15 "9-10"; Universal Principles "Uniform Connectedness" "9-10"; About Face #25 "9-10")*.
> Score = highest rung whose condition + all below hold. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** med (2) — majority of contributing books: Krug (#15): med; Universal Principles (Uniform Connectedness): med.

### TABLE-8 — Choose several, act once
**Rule.** A list on which people do the same act line after line lets them choose several lines and act once. The acts appear with the first chosen line, with the number of chosen lines, and say whether lines beyond the visible page are in.
**Grounding.** Outside sources, no book:
- nextlevelbuilder/ui-ux-pro-max-skill (MIT): a list of many records lets a person choose several and change them together.
- Six publishers of design systems name this bar.
- Mechanism: the same five presses, forty times, is work that the machine should do.
**Objective test.** Find the act that people repeat on this list. Choose three lines: the number and the acts appear, and nothing moves. Choose all: the words say all on this page or all that match. The act names its number ("Archive 12 orders"), is one step for undo (ERR-6), and tells which lines it could not change. Escape empties the choice.
**✗ WRONG.** Forty late invoices, and "Send reminder" only inside each one.
**✓ RIGHT.** A tick at the head of the list, "40 chosen" and "Send 40 reminders".
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a common act is done one line at a time `[derived]`.
- **5 — THRESHOLD:** several lines are chosen, counted and changed at once, with undo `[derived]`.
- **10 — ✓** the choice is kept over pages and filters, and the result says what was left out and why `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): for lists that are worked through.

### TABLE-9 — A fact list sets the label at the left and the value at the right
**Rule.** In a list of facts (label with value), the label stands at the left end of the line and its value at the right end.
**Grounding.** Measured, not derived from a book: the label stands at the left on 80 of 100 (80%) of the fact lists read, and the value stands at the right on 81 of 100 (81%). *(source: the real screens read for this library, counted by kind of part and by job of the screen)*
**Objective test.** Take one line of the list. The label is its first piece and the value its last. Count the lines that swap them: there should be none.
**✗ WRONG.** A value at the left and its label at the right.
**✓ RIGHT.** Label at the left, value at the right, on every line.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the value stands before its label.
- **5 — THRESHOLD:** label left, value right.
- **10 — ✓** + the values share one right edge.
**Weight.** low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit.
