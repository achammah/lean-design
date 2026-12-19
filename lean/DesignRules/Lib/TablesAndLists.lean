import DesignRules.Basic

/-! The rule file `tables-and-lists.md` as source. -/

namespace DesignRules.Lib.TablesAndLists
open DesignRules

def prose1 : Block := .prose [
  [.text "# Tables & Lists"],
  [],
  [.text "Pillars: 2, 3."],
  [],
  [.text "---"],
  []
]

def TABLE_1 : Rule := {
  id := .TABLE_1
  title := "Rows scannable, differentiated, never horizontally scrolled"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Long text-only lists need per-row visual differentiators (icons/thumbnails/previews); a text list must never require horizontal scrolling to read an item (spreadsheet-class tables with frozen headers are the sanctioned exception). A truncated value always has a way to its full value `[derived]`: wrap first; else an expand, a detail link, or a tooltip that also opens on focus and on tap, never on hover alone. Each kind of field has one overflow mode, and a row folds its decorations before it truncates what matters; a list that can pass about ", .val .tableVirtualiseRows 0 [.num 0, .sep " to ", .num 1], .text " rows renders only what is visible or pages it `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "About Face, p.602 — icons in listviews are what make rows differentiable at scanning speed."],
      .bullet [.text "About Face design principle, p.603"],
      .bullet [.text "About Face on horizontal scroll, p.606 — the first letters are exactly what scanning keys on, so scrolling destroys legibility and continuity; scroll text horizontally only in large tables such as spreadsheets, with locked headers for context (p.606)"],
      .bullet [.text "Mechanism: users scan lists by shape and leading characters, not by reading; a differentiator per row and intact item-starts are what keep the scan possible."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Any list of ", .val .tableListDiffMinItems 0 [.sep "≥", .num 0], .text " similar text items: ", .val .tableDiffPerRowMin 0 [.sep "≥", .num 0], .text " visual differentiator (icon, thumbnail, color chip, avatar) per row; on an app screen a chip in colour on every row follows ", .ref .COLOR_3, .text ": colour marks the exception `[derived]`; a pure-text list with zero differentiators fails; on a narrow screen the differentiator may fold away as (b) says, its fact kept in a muted second line. (b) Any text list/column that is not a spreadsheet-class table with frozen row/column headers: reading a single item's full text must never require horizontal scroll — wrap, or truncate with ellipsis + a route to the full value that works without a pointer (an expand, a detail link, or a tooltip that also opens on focus and on tap), instead; any h-scroll to read = fail; a full value reachable by hover alone = flag `[derived]`. Overflow modes `[derived]`: names and titles wrap (two lines are fine); secondary text truncates at its end; file names, emails and paths truncate in the middle; numbers, amounts and dates never truncate. Put a ", .num .example "60", .text "-character unbroken name and email in each row at ", .num .example "400px", .text ": the text column shrinks, and the avatar, icon, badge and row actions never do. An empty optional field leaves no orphan separator, label or blank line, and a figure with no data keeps its dash (", .ref .DATA_8, .text "). When text wraps, the avatar aligns to its first line. A box of fixed height that scrolls shows a scrollbar, or an edge fade where the system scrollbar hides itself at rest; the page never hides the scrollbar (", .ref .FORM_9, .text "). On a narrow screen the row drops avatars, icon squares and chips first and moves their facts into a muted second line. (c) `[derived]` The rows of one table are separated by ONE means: space or a hairline; a wide table may take stripes instead, and then it has no row lines. (d) `[derived]` Row height: ", .val .tableRowStandard 0 [.num 0, .sep "px"], .text " in the standard band and ", .val .tableRowDense 0 [.num 0, .sep "px"], .text " in the dense band, with a cell padding of ", .val .tableCellPadding 0 [.num 0, .sep "px by ", .num 1, .sep "px"], .text "; lower only in a tool that states the dense band (", .ref .SPACE_1, .text "), and never under the target floor of ", .ref .SPACE_6, .text " where the row is clicked: ", .val .spacePointerFloor 0 [.num 0, .sep "px"], .text " with a pointer, ", .val .spaceTouchFloor 0 [.num 0, .sep "px"], .text " wherever touch is possible. (e) `[derived]` Long lists: load ", .val .tableVirtualiseTestRows 0 [.num 0], .text " rows, and the page holds about ", .val .tableDomRowNodesMax 0 [.num 0], .text " row nodes or fewer, or the list pages; a ranked list past ", .val .tableRankedListMax 0 [.num 0], .text " rows ends with \"Show more\". (f) `[derived]` A list of people or companies, a summary card included, names each one in text and says why it is listed (what is owed, what is late, what changed). An initials disc stands only beside its name: discs of initials in place of names = fail. (c) Names `[derived]`: in a set of ", .val .tableSameNameSetMin 0 [.sep "≥", .num 0], .text " like items (rows, cards, blocks of a schedule), each name stands on at most ", .val .tableSameNameMax 0 [.num 0], .text " item; two items that would carry the same name show what differs in the name itself, never only in a smaller line under it. Measured on ", .num .source "29", .text " graded screens: the check flags ", .num .source "6 of 7", .text " rejected screens and ", .num .source "0 of 22", .text " accepted ones."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A file manager shows 200 files as bare filename text in one narrow column — no type icons, long names cut off behind a horizontal scrollbar, so identifying a file means scrolling every row. An amount cut to \"€12,4…\" while an avatar keeps its 40px; all 5,000 rows in the page, and the scroll stutters. A card titled Late payers that shows four tinted discs of initials and nothing else."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Each row carries a small file-type icon before the name; the name column wraps, or truncates in the middle so the extension stays, with the full name on hover, focus and tap — every row identifiable without a single horizontal scroll. The avatar drops at 375px while the amount stays whole; a virtual list, and a ranking that shows 10 rows and \"Show more\". The card lists each payer by name with the amount and the days late."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-16."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — a qualifying list (", .val .tableListDiffMinItems 0 [.sep "≥", .num 0], .text " similar text items) is pure undifferentiated text AND requires horizontal scroll to read a single item fully ", .source "*(source: About Face #27 \"0\"; p.606 first-letters-hidden mechanism)*", .text "."],
      .rung true 2 "2" [.text " — either the missing-differentiator problem or the horizontal-scroll problem is present, not both ", .source "*(About Face #27 \"3\")*", .text "."],
      .rung true 4 "4" [.text " — differentiators exist per row, no h-scroll needed, but differentiators are generic/identical on every row (decoration, not information) ", .source "*(About Face p.603 \"distinguish... with graphic icons,\" partially met)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " a visual differentiator (icon/thumbnail/avatar/chip) exists per row on every qualifying list, AND no text-list item requires horizontal scroll to read fully (spreadsheet-class frozen-header tables exempt), AND in every set of ", .val .tableSameNameSetMin 0 [.sep "≥", .num 0], .text " like items each name stands on at most ", .val .tableSameNameMax 0 [.num 0], .text " item `[derived]` ", .source "*(About Face #27 \"5-6\"; p.602, p.606)*", .text "."],
      .rung true 6 "6" [.text " — + overflow values are recoverable in place (wrap, or ellipsis with the full value on hover, focus and tap; never by hover alone) rather than hard-clipped ", .source "*(About Face p.606 mechanism, [derived] extension)*", .text ".; each field keeps its own overflow mode, and numbers, amounts and dates are never cut ", .source "*([derived])*"],
      .rung true 8 "8" [.text " — + differentiators convey real per-row information (file-type-specific icons, status-specific marks), not generic bullets ", .source "*(About Face #27 \"7-8\")*", .text ".; a list that can grow long is virtual or paged ", .source "*([derived])*"],
      .rung true 10 "10" [.text " — full craft: informative differentiator per row + wrap, or ellipsis with a route to the full value, on every column + zero horizontal scroll anywhere ", .source "*(About Face #27 \"9-10\")*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — About Face: med."] } ]
  gap := [""]
}

def TABLE_2 : Rule := {
  id := .TABLE_2
  title := "Default order tells the story (or hides it)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Choose the default sort for meaning (severity/magnitude/recency); offer resort for the data's other stories."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces, the alphabetical failure: sorted alphabetically, the Texas cancer-mortality data prompts no interesting questions (p.441)."],
      .bullet [.text "The numeric fix, pp.441–442."],
      .bullet [.text "Mechanism, p.442 — order is a legibility decision, and a bad default actively buries the finding."],
      .bullet [.text "Full system treatment → ", .ref .DATA_5, .text "."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " For any table/chart of ", .val .tableSortMinRows 0 [.sep "≥", .num 0], .text " rows presenting a quantitative metric: (a) a sort control exists for at least the numeric column of primary interest — its absence = fail; (b) the default order is meaningful (severity/magnitude/recency); an arbitrary default (alphabetical/insertion order where a meaningful order exists) = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A findings table lists issues in insertion order while a severity column sits unsortable — the one critical finding lands at row 14, indistinguishable in position from trivia."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Default severity-descending, the outlier at row 1; one click on any column header re-sorts to expose the data's other stories."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-04."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — a ", .val .tableSortMinRows 0 [.sep "≥", .num 0], .text "-row quantitative table has a fixed, non-meaningful default order (alphabetical/insertion) AND no sort control at all ", .source "*(source: Designing Interfaces #15 \"0\"; p.441 alphabetical-failure example)*", .text "."],
      .rung true 2 "2" [.text " — a sort control exists but only for a non-primary column, or only via a hidden/overflow menu ", .source "*(Designing Interfaces #15 \"3\")*", .text "."],
      .rung true 4 "4" [.text " — a sort control exists on the primary numeric column but the default order is still arbitrary and buries the outlier ", .source "*(Designing Interfaces p.441-442, partial)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " a sort control exists for at least the numeric column of primary interest ", .source "*(Designing Interfaces #15 \"5-6\")*", .text "."],
      .rung true 6 "6" [.text " — + the default order is meaningful (severity/magnitude/recency-keyed), even if the outlier isn't yet in the top rows ", .source "*(Designing Interfaces p.442 \"sorting... reveal unexpected relationships\")*", .text "."],
      .rung true 7 "7" [.text " — + the currently sorted column is visibly indicated (arrow/highlight), direction not yet shown ", .source "*([derived] — feedback extension of the book's sort mechanism)*", .text "."],
      .rung true 8 "8" [.text " — multiple columns are user-sortable with clear visual feedback on both sorted column AND direction ", .source "*(Designing Interfaces #15 \"7-8\")*", .text "."],
      .rung true 9 "9" [.text " — + the default order's most consequential row sits in the top ", .num .rung "3", .text ", matching the Galveston-outlier standard ", .source "*(Designing Interfaces p.441-442 Fig. 9-8 example)*", .text "."],
      .rung true 10 "10" [.text " — sorting surfaces genuine outliers/relationships immediately and multiple sort dimensions are combinable ", .source "*(Designing Interfaces #15 \"9-10\")*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Designing Interfaces: med (high for exploratory data tables, low for short fixed-order lists)."] } ]
  gap := [""]
}

def TABLE_3 : Rule := {
  id := .TABLE_3
  title := "Position effects: start and end are prime slots"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " First and last items get disproportionate recall and pick-rate; critical actions/rows never sit buried mid-sequence without compensating distinctiveness."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Universal Principles, p.220"],
      .bullet [.text "The measured real-world stake, p.221 — tied explicitly to the 2000 Florida \"butterfly ballot\": position alone moves choices, before any content is read."],
      .bullet [.text "Compensation mechanism: a mid-list item can only carry importance via isolation-effect distinctiveness — \"If everything is highlighted, then nothing is highlighted.\" (p.254)"] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " For any list/menu/form of ", .val .tablePositionMinItems 0 [.sep "≥", .num 0], .text " items: identify the single most consequential item (default choice, primary CTA, critical/destructive action); it sits at position ", .val .tableCritEndPosition 0 [.num 0], .text " or the last position, not positions ", .val .tableMidPosFrom 0 [.num 0], .text " through (n−", .val .tableMidPosToOffset 0 [.num 0], .text "). If it must be mid-list, verify a distinct visual treatment (color block, weight, separation) carries it — mid-list AND styled like siblings = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 12-item settings menu buries \"Permanently delete all data\" at position 7, visually identical in weight to the 11 routine options around it."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The destructive option moves to the end of the list (recency-favored, matching the danger-convention slot) — or stays mid-list only inside a visually distinct danger-red block."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-06."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — in a list/menu/form of ", .val .tablePositionMinItems 0 [.sep "≥", .num 0], .text " items, the single most consequential item (default choice, primary CTA, critical/destructive action) sits in the dead-middle positions with no distinctiveness treatment ", .source "*(source: Universal Principles \"Serial Position Effects\" \"0\"; p.220)*", .text "."],
      .rung true 2 "2" [.text " — the item sits near but not at an end (position ", .num .rung "2", .text " or n−", .num .rung "1", .text "), still with no compensating treatment ", .source "*(Universal Principles \"Serial Position Effects\" \"3\")*", .text "."],
      .rung true 4 "4" [.text " — the item sits at position ", .num .rung "1", .text " or the final position, but emphasis ratio across the list exceeds ", .num .rung "~35%", .text " (nothing else stands out, diluting the win) ", .source "*(Universal Principles \"Von Restorff\" \"0-3\", cross-checked)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " the item sits at position ", .val .tableCritEndPosition 0 [.num 0], .text " or the final position, OR (if mid-list) carries a von-Restorff-style distinctive treatment compensating for position ", .source "*(Universal Principles \"Serial Position Effects\" \"5-6\"; p.221 ballot-position stake)*", .text "."],
      .rung true 6 "6" [.text " — + emphasized-element ratio across the qualifying list is at or below ", .num .rung "~20%", .text ", so the compensating treatment actually reads as distinct ", .source "*(Universal Principles \"Von Restorff\" \"5-6\"; p.254 \"if everything is highlighted, nothing is\")*", .text "."],
      .rung true 8 "8" [.text " — threshold met, placement additionally matches convention (danger options at the end, primary defaults first) for the item's actual semantics ", .source "*(Universal Principles \"Serial Position Effects\" \"7-8\")*", .text "."],
      .rung true 10 "10" [.text " — position AND (where relevant) isolation treatment both correctly applied, no consequential item anywhere left unmarked mid-list, emphasis ratio never dilutes the signal ", .source "*(Universal Principles \"Serial Position Effects\" \"9-10\" + \"Von Restorff\" \"9-10\")*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Universal Principles: med."] } ]
  gap := [""]
}

def TABLE_4 : Rule := {
  id := .TABLE_4
  title := "Cells can group; columns aren't sacred"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Related data (name+role, amount+type) can share one visually-hierarchical cell, cutting column count and adding scannability; one-datum-per-column is habit, not law — reserve separate columns for what must sort independently."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI, p.244"],
      .bullet [.text "The book's own demonstration: a 6-flat-column policy-holder table (Name/Role/Policy/Policy Type/Location/Status) drops to 4 richer columns by merging Name+Role and Policy-amount+Policy-type into two-line hierarchical cells (p.244)."],
      .bullet [.text "Broader mechanism, pp.241–243 — inherited component conventions are conditioning, not constraints; sortability is the only real reason a datum needs its own column."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count columns holding naturally-paired fields (name+role, amount+type, city+state): any pair that is not independently sorted or filtered is a merge candidate into a two-line hierarchical cell (primary field prominent, secondary field smaller/lighter). A table where every such non-sortable pair still occupies separate flat equal-weight columns = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Name / Role / Amount / Type / Location / Status as six flat equal columns — none of Role, Type independently sortable, every cell the same visual weight, nothing scannable."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Name over role\" and \"amount over type\" merged into two-line cells — four columns, primary values prominent, secondary values smaller and lighter: hierarchy built into the table itself."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-11."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — every table column holds exactly one atomic field despite clearly-related pairs (name+role, amount+type, city+state), none independently sorted or filtered ", .source "*(source: Refactoring UI #34 \"0\"; p.244 6-column ✗)*", .text "."],
      .rung true 2 "2" [.text " — a partial attempt exists (", .num .rung "1", .text " of several related-column pairs merged) ", .source "*(Refactoring UI #34 \"3\")*", .text "."],
      .rung true 4 "4" [.text " — ", .num .rung "≥1", .text " pair merged into a shared cell, but fields sit on two lines of equal size/weight (stacked, not hierarchical) ", .source "*(Refactoring UI #34 \"5-6\", partial — hierarchy not yet built)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " no non-sortable, naturally-paired field sits in a separate flat equal-weight column (all such pairs merged, or none exist) ", .source "*(Refactoring UI p.244)*", .text "."],
      .rung true 6 "6" [.text " — + merged cells render the primary field prominent and the secondary field smaller AND lighter (", .num .rung "≥2", .text " visual channels differ) ", .source "*(Refactoring UI #34 \"5-6\"; p.244 own demonstration: 6 columns → 4)*", .text "."],
      .rung true 8 "8" [.text " — richer, purpose-fit merged-hierarchy treatment applied consistently across every qualifying pair in the table ", .source "*(Refactoring UI #34 \"7-8\")*", .text "."],
      .rung true 9 "9" [.text " — + every field that is independently sorted or filtered still keeps its own column (no sort/filter target buried inside a merge) ", .source "*([derived] — sortability carve-out from p.244's own \"if a column doesn't need to be sortable\" clause)*", .text "."],
      .rung true 10 "10" [.text " — matches the book's own worked example exactly: naturally-paired fields merged into two-line hierarchical cells, sortable fields left standalone, column count reduced with zero information loss ", .source "*(Refactoring UI #34 \"9-10\"; p.244)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1) — Refactoring UI: low (delight/polish opportunity, rarely the primary usability defect)."] } ]
  gap := [""]
}

def TABLE_5 : Rule := {
  id := .TABLE_5
  title := "Numeric columns: right-aligned, uniform precision/units"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Right-align numbers so decimals stack for at-a-glance comparison; one precision and one unit notation per column. In a comparison table the best value of each row is one weight step heavier, and the cells carry no fills `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI, p.130"],
      .bullet [.text "Mechanism: magnitude comparison is done visually by digit position — decimals stacked in one vertical line let the eye read magnitude from length alone; left-aligned or mixed-precision figures scatter the decimal point so every comparison becomes a re-read."],
      .bullet [.text "Uniform precision/units is the same mechanism extended: a column mixing 2dp and 0dp (or \"€\" and \"EUR\") breaks the digit-position alignment the right-align just bought. System framing → ", .ref .DATA_8, .text "."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) `text-align: right` (or equivalent) on every currency/quantity/percentage column — a left-aligned numeric column = fail. (b) One decimal precision per column: mixed precisions (", .num .example "2dp", .text " and ", .num .example "0dp", .text " in the same column) = fail. (c) One unit notation per column; verify decimal points fall at a single horizontal position down the column. (d) `[derived]` In a comparison table, one weight step marks the best value of each row; a cell fill in green, amber or red = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A price column left-aligned, mixing \"1,200\" with \"89.50\" and \"€14\" — decimal points at three different horizontal positions, magnitudes unreadable at a glance. A plan table with green, amber and red cells."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Prices right-aligned at uniform 2dp with one currency notation — every decimal in one vertical line, magnitude readable from row length alone. Plain cells; the best value of each row at weight 600."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-21."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — a numeric table column is left-aligned (decimals don't line up) ", .source "*(source: Refactoring UI #17 \"0\"; p.130 \"right-align them\")*", .text "."],
      .rung true 2 "2" [.text " — column is right-aligned but mixes ", .num .rung "≥2", .text " decimal precisions (e.g. ", .num .example "2dp", .text " with ", .num .example "0dp", .text ") in the same column ", .source "*(Refactoring UI p.130 mechanism, [derived] extension — mixed precision breaks the same digit-position alignment)*", .text "."],
      .rung true 4 "4" [.text " — right-aligned, single precision, but mixes unit notations (\"€\" and \"EUR\") within the column ", .source "*([derived] — same alignment mechanism, unit axis)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " every currency/quantity/percentage column is right-aligned, with one decimal precision and one unit notation throughout ", .source "*(Refactoring UI #17 \"5-6\"; p.130)*", .text "."],
      .rung true 7 "7" [.text " — threshold met consistently across all relevant screens/tables in the surface, not just one instance ", .source "*(Refactoring UI #17 \"7-8\")*", .text ".; in a comparison table the best value per row is one weight step heavier, and no cell is filled ", .source "*([derived])*"],
      .rung true 8 "8" [.text " — + decimal points (or implied decimal position for integers) verified to fall at a single horizontal position down the column (tabular figures) ", .source "*(Refactoring UI p.130 \"decimal... always in the same place\")*", .text "."],
      .rung true 10 "10" [.text " — matches the ✓ example exactly: fully right-aligned table, uniform precision/notation, decimals stacked in one vertical line, magnitude readable from row length alone ", .source "*(Refactoring UI #17 \"9-10\"; p.130)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Refactoring UI: medium."] } ]
  gap := [""]
}

def TABLE_6 : Rule := {
  id := .TABLE_6
  title := "List chrome only when there's something to act on"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Filter bars, sort controls, and search boxes over an empty (or trivially small) list are dead chrome; hide content-dependent controls until content exists. A tab row with one tab is hidden `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI, p.236"],
      .bullet [.text "The book's own demonstration: the discounts panel hides its All/Active/Scheduled/Expired filter tabs when no discount exists, leaving headline + CTA (p.236)."],
      .bullet [.text "Mechanism, p.236 — dead controls in that first frame add choice-noise, imply complexity, and compete with the one action that matters (creating the first item)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Render every list view with zero data: any visible filter bar, sort control, tab row, or search box above the empty body = fail. The empty render shows only a headline, encouraging copy, and the create/primary CTA. (Same check at trivially-small counts: a filter set with fewer items than filter options is dead chrome.) `[derived]` A panel with a single tab shows no tab row until a second view exists."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A full All/Active/Scheduled/Expired tab bar plus a search box rendered above \"No discount codes yet\" — six controls, none of which can do anything. A lone \"Overview\" tab over a panel."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Chrome hidden at zero data; a headline, one line of encouraging copy, and a single \"Create discount\" CTA — the tabs and search appear with the first record. No tab row until a second view exists."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-10."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — full content-dependent chrome (filter tabs, sort, search) renders over every zero-data view, with no icon/copy/CTA — a bare status string at best ", .source "*(source: Refactoring UI p.236)*", .text "."],
      .rung true 2 "2" [.text " — chrome is hidden in ", .num .rung "≥1", .text " empty view but still rendered in ", .num .rung "≥1", .text " other empty view (inconsistent) ", .source "*([derived] — partial application of the book's own pattern)*", .text "."],
      .rung true 4 "4" [.text " — chrome hidden at zero data throughout, but the empty render shows only one or two of {headline, encouraging copy, CTA} ", .source "*(Refactoring UI p.236, partial)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " no filter bar, sort control, tab row, or search box is visible above any empty list body ", .source "*(Refactoring UI p.236 discounts-panel demonstration)*", .text "."],
      .rung true 6 "6" [.text " — + the empty render shows all three of: a headline, encouraging copy, and a single create/primary CTA ", .source "*(Refactoring UI p.236 \"Empty states are a user's first interaction\")*", .text "."],
      .rung true 8 "8" [.text " — full pass — illustration, copy, prominent CTA, AND dead chrome hidden until content exists, across every list view on the surface ", .source "*(Refactoring UI #32 \"7-8\")*", .text "."],
      .rung true 9 "9" [.text " — + no filter/tab set has more options than the items it filters at trivially-small counts ", .source "*(Refactoring UI p.236 mechanism, [derived] extension to the small-count case)*", .text ".; no tab row holds a single tab ", .source "*([derived])*"],
      .rung true 10 "10" [.text " — matches the ✓ examples exactly: Contacts-style illustration + encouraging copy + prominent CTA, filter tabs/search fully hidden until the first record exists ", .source "*(Refactoring UI #32 \"9-10\"; p.236)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Refactoring UI: medium."] } ]
  gap := [""]
}

def TABLE_7 : Rule := {
  id := .TABLE_7
  title := "Selection is a first-class state [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " In master-detail patterns the selected row/item is unmistakably marked (", .val .tableSelectedCuesMin 0 [.sep "≥", .num 0], .text " simultaneous cues, never one subtle shade) and its selection visibly drives the detail region — the list item and its detail read as one connected unit. A selected row or tile takes a pale accent tint with a hairline ring, never an underline or a side edge, and a bulk-action bar floats without moving the table `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived — three books each supply one leg:"],
      lines := [
      .bullet [.text "Krug (cue strength), p.109 And, p.109"],
      .bullet [.text "Universal Principles (binding to the detail region), p.246 — a shared region/accent binds row and pane harder than adjacency can."],
      .bullet [.text "About Face (state as a control's duty), p.596 — a selectable row is a control; its rendering must announce that it IS the selection."],
      .bullet [.text "Convergence: a selected master row is simultaneously a \"you are here\" marker (needs doubled cues), a state-bearing control (must show its state at rest), and one half of a connected unit with the detail it drives (needs uniform connectedness) — the master-detail application is the synthesis of all three."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) The selected item carries ", .val .tableSelectedCuesMin 0 [.sep "≥", .num 0], .text " independent visual cues vs siblings (of: fill, a full outline, weight, icon, size; never a colored bar down one side of the row: ", .ref .CRAFT_5, .text ") — a single-channel difference such as a slightly darker shade = fail; a fill that marks the selected row or tile is a tint of the accent of ", .val .tableSelectedTint 0 [.num 0, .sep " to ", .num 1], .text " percent, never the accent at full strength, paired with a ", .val .tableSelectedRing 0 [.num 0, .sep "px"], .text " ring of the accent near ", .val .tableSelectedRingAlpha 0 [.num 0], .text " percent, never an underline or a side edge, and hover is the next neutral step `[derived]`. (b) A visible connection (shared accent color, aligned/continuous edge, pointer) ties the selected row to the detail pane. (c) Changing selection visibly repopulates the detail region within ", .ref .FEED_1, .text "'s response budget. (d) A fresh screenshot at rest suffices to state which item is selected. (e) `[derived]` Tick a row: a floating bar shows the count and the actions, the table top does not move, and Escape clears the selection."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The active claim row rendered 5% darker grey — same weight, no second cue, nothing tying it to the right-hand panel; a screenshot cannot say which claim the detail pane shows. Selection shown by an underline; a bulk bar that pushes the table down."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Row filled in the accent tint with a hairline ring + bold title + a chevron toward the pane (four cues), the same accent color heading the detail pane it drives — row and pane read cold as one unit. A floating bar \"3 selected · Archive · Delete\" over a table that stays still."] },
    { kind := .crop, label := "Crop.",
      head := [.text " KR-05."] },
    { kind := .score, label := "Score (0–10).",
      head := [.text " [derived — rungs synthesized from Krug #", .num .source "15", .text ", Universal Principles \"Uniform Connectedness\", About Face #", .num .source "25", .text "]"],
      lines := [
      .rung true 0 "0" [.text " — no distinguishable selected state exists at all (active and inactive rows render identically), AND nothing connects row to detail pane ", .source "*(source: Krug #15 \"0\"; About Face #25 \"0\")*", .text "."],
      .rung true 2 "2" [.text " — exactly ", .num .rung "1", .text " weak channel differs (a slight shade difference only) — the subtle-failure case named explicitly — and the row-detail tie rests on adjacency/layout alone ", .source "*(Krug #15 \"3\"; Universal Principles \"Uniform Connectedness\" \"3\")*", .text "."],
      .rung true 4 "4" [.text " — exactly ", .num .rung "1", .text " clear channel differs (e.g. a distinct fill only), state is technically readable at rest, but no shared visual device ties row to detail ", .source "*(Krug #15 \"5-6\" partial; About Face #25 \"5-6\")*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " the selected item carries ", .val .tableSelectedCuesMin 0 [.sep "≥", .num 0], .text " independent visual cues vs siblings (of: fill, a full outline, weight, icon, size), AND a visible device (shared accent color, aligned/continuous edge, pointer) ties the selected row to the detail pane ", .source "*(Krug #15 \"7-8\" for cue count; Universal Principles \"Uniform Connectedness\" \"5-6\" for the tie; About Face p.596 \"duty... to inform users of their current state\")*", .text "."],
      .rung true 7 "7" [.text " — + changing selection visibly repopulates the detail region within ", .ref .FEED_1, .text "'s response budget ", .source "*([derived] — About Face's control-state duty extended to the live update)*", .text "."],
      .rung true 8 "8" [.text " — threshold met and the grouping/connection region is visually clean (no double-boundaries, no crowding), legible at a glance ", .source "*(Universal Principles \"Uniform Connectedness\" \"7-8\")*", .text ".; a bulk-action bar floats over the table without moving it ", .source "*([derived])*"],
      .rung true 9 "9" [.text " — ", .num .rung "≥3", .text " simultaneous channels distinguish the active/selected item (per Krug's own \"unmissable\" standard) ", .source "*(Krug #15 \"9-10\")*", .text "."],
      .rung true 10 "10" [.text " — a fresh static screenshot at rest suffices to state which item is selected, cues + connection + live-update all matching the ✓ case (filled row + bold title + chevron, same accent heading the detail pane) ", .source "*(Krug #15 \"9-10\"; Universal Principles \"Uniform Connectedness\" \"9-10\"; About Face #25 \"9-10\")*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — majority of contributing books: Krug (#15): med; Universal Principles (Uniform Connectedness): med."] } ]
  gap := [""]
}

def TABLE_8 : Rule := {
  id := .TABLE_8
  title := "Choose several, act once"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A list on which people do the same act line after line lets them choose several lines and act once. The acts appear with the first chosen line, with the number of chosen lines, and say whether lines beyond the visible page are in."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "nextlevelbuilder/ui-ux-pro-max-skill (MIT): a list of many records lets a person choose several and change them together."],
      .bullet [.text "Six publishers of design systems name this bar."],
      .bullet [.text "Mechanism: the same five presses, forty times, is work that the machine should do."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the act that people repeat on this list. Choose three lines: the number and the acts appear, and nothing moves. Choose all: the words say all on this page or all that match. The act names its number (\"Archive ", .num .example "12", .text " orders\"), is one step for undo (", .ref .ERR_6, .text "), and tells which lines it could not change. Escape empties the choice."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Forty late invoices, and \"Send reminder\" only inside each one."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A tick at the head of the list, \"", .num .example "40", .text " chosen\" and \"Send ", .num .example "40", .text " reminders\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a common act is done one line at a time `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " several lines are chosen, counted and changed at once, with undo `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the choice is kept over pages and filters, and the result says what was left out and why `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): for lists that are worked through."] } ]
  gap := [""]
}

def TABLE_9 : Rule := {
  id := .TABLE_9
  title := "A fact list sets the label at the left and the value at the right"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " In a list of facts (label with value), the label stands at the left end of the line and its value at the right end."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: the label stands at the left on ", .num .source "80", .text " of ", .num .source "100", .text " (", .num .source "80%", .text ") of the fact lists read, and the value stands at the right on ", .num .source "81", .text " of ", .num .source "100", .text " (", .num .source "81%", .text "). ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*"] },
    { kind := .test, label := "Objective test.",
      head := [.text " Take one line of the list. The label is its first piece and the value its last. Count the lines that swap them: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A value at the left and its label at the right."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Label at the left, value at the right, on every line."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the value stands before its label."],
      .rung false 5 "5 — THRESHOLD:" [.text " label left, value right."],
      .rung false 10 "10 — ✓" [.text " + the values share one right edge."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "tables-and-lists.md"
  blocks := [prose1, .rule TABLE_1, .rule TABLE_2, .rule TABLE_3, .rule TABLE_4, .rule TABLE_5, .rule TABLE_6, .rule TABLE_7, .rule TABLE_8, .rule TABLE_9] }

end DesignRules.Lib.TablesAndLists
