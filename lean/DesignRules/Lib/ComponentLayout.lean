import DesignRules.Basic

/-! The rule file `component-layout.md` as source. -/

namespace DesignRules.Lib.ComponentLayout
open DesignRules

def prose1 : Block := .prose [
  [.text "# Component Layout"],
  [],
  [.text "Pillars: 1, 3."],
  [],
  [.text "---"],
  []
]

def COMP_1 : Rule := {
  id := .COMP_1
  title := "Build from named parts, level by level"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Name what you build with the five levels of atomic design: atoms, molecules, organisms, templates, pages. Each part has one name of three pieces: its level, its component, its layout. Choose the layout of each molecule and organism from the list before you draw it. \"A card\" is no layout; \"molecule-card-image-top-tags\" is one."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "The list holds ", .num .source "1,095", .text " component layouts of ", .num .source "71", .text " components. They come from ", .num .source "9,985", .text " components written down piece by piece, on ", .num .source "2,344", .text " pictures and in ", .num .source "44", .text " published design systems."],
      .bullet [.text "Two readers wrote down the same ", .num .source "40", .text " pictures apart: they made the same choice on ", .num .source "349", .text " of ", .num .source "379", .text " points of the components that both named alike."],
      .bullet [.text "Mechanism: a person has learned where the price of a plan or the state of an order stands. A part that keeps its usual places is read at once, and the attention goes to the content."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " The design file names one layout per component, and the code uses the same name in its short form (o-chart, o-chart--bars-title-top, o-chart__legend). A molecule does one job; an organism holds several jobs or a set of like things. A layout of your own is allowed where the list has none that holds the data; the file then says what each usual one fails to hold. The layout of the screen comes first (", .ref .CHOICE_1, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A plan that says \"a list, a card and a chart\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A plan that says: \"organism-chart-bars-figure-top; organism-list-avatar-first-two-lines-value-end\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the parts have no names and their pieces stand where there was room `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " each component follows a named layout or says why it leaves it `[derived]`."],
      .rung false 10 "10 — ✓" [.text " two people who read the plan draw the same screen `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (", .num .example "3", .text "): it decides what stands where, on every part."] } ]
  gap := [""]
}

def COMP_2 : Rule := {
  id := .COMP_2
  title := "One piece leads in each component"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " In each component exactly ", .val .compStrongestPieces 0 [.num 0], .text " piece is the strongest, and it is the one that people know for this component: the value of a stat, the title of a page header, the price of a plan, the chosen tab."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "The strongest piece, on real screens: the value in ", .num .source "98", .text "% of stats, the title in ", .num .source "95", .text "% of page headers and in ", .num .source "95", .text "% of first bands of sites, the price in ", .num .source "74", .text "% of plans."],
      .bullet [.text "Mechanism: when two pieces shout, the eye reads none first. When another piece than usual shouts, the eye reads the wrong one."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Blur each component. One dark place is left, and it is the piece that answers the question of the component. Labels, units, notes and dates are never it."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A stat whose label is as large and dark as its number."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A small grey \"Collected this week\" over a large dark $", .num .example "184,620", .text "."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " nothing leads, or a label leads `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " one piece leads in every component `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the leading pieces of all components together tell the story of the screen `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (", .num .example "3", .text "): the first look reads only these."] } ]
  gap := [""]
}

def COMP_3 : Rule := {
  id := .COMP_3
  title := "The name of a block stands at its top left"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A block that has a name carries it at its top left: a chart, a table, a list, a form, a dialog. What the name is about (a period, a place, a count) stands beside it or under it, in grey."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "Titles at the top left: ", .num .source "279", .text " of ", .num .source "294", .text " charts, ", .num .source "101", .text " of ", .num .source "105", .text " tables, ", .num .source "312", .text " of ", .num .source "322", .text " lists, ", .num .source "110", .text " of ", .num .source "122", .text " forms."],
      .bullet [.text "The second line stands under the title: ", .num .source "101", .text " of ", .num .source "111", .text " charts, ", .num .source "121", .text " of ", .num .source "135", .text " page headers."],
      .bullet [.text "Mechanism: the eye starts at the top left of each block, so the name is read before the content."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Cover all but the top left corner of each block. The names alone tell what is on the screen. A block without a name is allowed where the block over it already names it. A centred name stands only in a dialog, an empty state or a first band of a site."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A chart with its title centred under the plot."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Receivables\" at the top left, \"Tue, Mar ", .num .example "11", .text "\" beside it in grey."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " names stand in different corners, or are missing `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every named block has its name at the top left `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the names alone, read from the top, say what the screen is for `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (", .num .example "2", .text "): it holds for every block of a work screen."] } ]
  gap := [""]
}

def COMP_4 : Rule := {
  id := .COMP_4
  title := "What acts on a block stands at the right end of its first line"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The act of a block stands on the line of its title, at the right end. The main act is the last one. At most ", .val .compActsWritten 0 [.num 0], .text " acts are written out; the rest go behind one sign."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "Main button at the right end: ", .num .source "264", .text " of ", .num .source "268", .text " top bars, ", .num .source "54", .text " of ", .num .source "56", .text " page headers, ", .num .source "48", .text " of ", .num .source "64", .text " toolbars."],
      .bullet [.text "Signs at the right end: ", .num .source "88", .text " of ", .num .source "99", .text " lists. Close sign at the right: ", .num .source "30", .text " of ", .num .source "33", .text " dialogs, ", .num .source "60", .text " of ", .num .source "62", .text " alerts."],
      .bullet [.text "Mechanism: the line reads as a sentence, first the thing, then what can be done with it."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " For each block, find its act with the pointer at the right end of the first line. An act for one item stands on that item, never in the head. The rank of the buttons follows ", .ref .AFFORD_2, .text "."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"New invoice\" at the left of the title, \"Export\" under the table."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Invoices\" at the left, \"Export\" and the filled \"New invoice\" at the right of the same line."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " acts stand under, over and beside their blocks `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the act of each block stands at the right end of its first line `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the act of any block is found on the first try `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (", .num .example "2", .text "): it decides where the hand goes."] } ]
  gap := [""]
}

def COMP_5 : Rule := {
  id := .COMP_5
  title := "A figure has its label over it and its change under or beside it"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " In a stat, the small label stands over the value. The change and what it is compared with stand right under the value or on its line, and never before it."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "On ", .num .source "320", .text " stats: the label stands over the value in ", .num .source "73", .text "% and under it in ", .num .source "17", .text "%. The change stands over the value in ", .num .source "2", .text "%."],
      .bullet [.text "Mechanism: the label asks, the value answers, the change comments. This is the order in which a person needs them."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Read each stat from the top: what, how much, better or worse. All stats of one row have the same order, so that one look runs along the values. A label under the value is for a row of large figures on a site."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A green +", .num .example "12", .text "% on the first line, the number under it, the name at the foot."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Overdue\", then $", .num .example "41,960", .text ", then \"", .num .example "12", .text " invoices\" in red."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the order differs from one stat to the next `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " label, value, change, in this order, on every stat `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the values of the row can be read alone, along one line `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (", .num .example "2", .text "): stats are on most overviews."] } ]
  gap := [""]
}

def COMP_6 : Rule := {
  id := .COMP_6
  title := "An item starts with its sign and ends with its answer"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " In a list, each item starts at the left with the sign that people recognise it by, then its name with at most one line under it, and ends at the right with the one fact that they look for."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "At the left: the avatar on ", .num .source "55", .text " of ", .num .source "63", .text " items, the image on ", .num .source "40", .text " of ", .num .source "56", .text ". At the right: the arrow on ", .num .source "29", .text " of ", .num .source "32", .text "."],
      .bullet [.num .source "81", .text "% of list items have one or two lines of words."],
      .bullet [.text "Mechanism: two edges are read down: the left one to find the item, the right one to compare."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Put a ruler down the left edge, then down the right edge: each gives one kind of thing. An item has at most ", .val .compItemTextLines 0 [.num 0], .text " lines of words; a third line means that the item is a card. A sign that is the same on every item goes."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The same folder sign on forty lines, and the amount in the middle of the text."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A face, a name with \"Invoice ", .num .example "2041", .text "\" under it, and the amount at the right edge."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the fact that is looked for stands at another place on each item `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " one kind of thing at each edge `[derived]`."],
      .rung false 10 "10 — ✓" [.text " a person finds an item by the left edge and judges it by the right edge, with no reading between `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (", .num .example "3", .text "): lists are the body of most work screens."] } ]
  gap := [""]
}

def COMP_7 : Rule := {
  id := .COMP_7
  title := "A table has its names first and its heads always"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The first column holds the name of the record. Before it stands only a box to choose the line, or a sign. Each column has a head. Facts follow in the order in which people ask for them, and the acts of a line stand at its right end."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.num .source "85", .text "% of tables have column heads. The box to choose stands at the left on ", .num .source "46", .text " of ", .num .source "46", .text " tables."],
      .bullet [.text "The name stands in the left third on ", .num .source "167", .text " of ", .num .source "219", .text " tables."],
      .bullet [.text "Mechanism: a fact without its name at the left must be traced back along the line."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Cover all columns but the first: each line still says which record it is. Heads stay in view while the table scrolls. Numbers stand at the right edge of their column (", .ref .TABLE_5, .text "). A table without heads is a list, and follows the rule for items."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A first column of codes, with the customer in the fourth column."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A box, the customer with a face, the invoice, the amount, the due date, the state."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the lines cannot be told apart by their first column `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " names first, a head on each column, acts at the right end `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the order of the columns is the order of the questions that people ask `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (", .num .example "3", .text "): a table with the wrong first column is searched, not read."] } ]
  gap := [""]
}

def COMP_8 : Rule := {
  id := .COMP_8
  title := "A chart says what it shows before it shows it"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Over the plot stand, from the left, its title or its figure, and at the right the choice of the period. Axis words stand at the left and at the foot. Colours are explained on top of the plot or at the marks themselves."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "On ", .num .source "485", .text " charts, a title or the figure stands over the plot in ", .num .source "74", .text "%. With a legend, it stands on top or under the plot more often than at the side (", .num .source "22", .text "% against ", .num .source "3", .text "% of all charts)."],
      .bullet [.num .source "75", .text "% of charts have no legend at all."],
      .bullet [.text "Mechanism: a plot without a title is a puzzle. The eye needs the question before the shape."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Cover the plot: the words over it still say what is measured, for what and for when. The main number, where there is one, is printed over the plot or at its point (", .ref .DATA_4, .text "). A legend with one entry goes."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A plot with a title in a tooltip and a box of colours at its right."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Collected this week\" and $", .num .example "184,620", .text " over the bars, three colour points beside it, week, month and quarter at the right."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the plot comes first and its meaning is searched `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the title or the figure stands on top, and the choice at the right `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the answer is known before the plot is read, and the plot proves it `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (", .num .example "2", .text "): for every chart of an app."] } ]
  gap := [""]
}

def COMP_9 : Rule := {
  id := .COMP_9
  title := "A side menu goes from the product to the person"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " From the top: the product or the workspace, then search, then the places, then at the foot the settings and the person. Each place has its sign at the left, its word, and a count at the right only where something waits."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "On ", .num .source "476", .text " side menus: the logo at the top left on ", .num .source "241", .text " of ", .num .source "253", .text ", the person at the foot on ", .num .source "81", .text " of ", .num .source "133", .text "."],
      .bullet [.num .source "79", .text "% carry a sign and a word on each line; ", .num .source "18", .text "% are signs only."],
      .bullet [.text "Mechanism: the corners hold what is used rarely, the middle holds what is used all day."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " More than seven places are split into two or three groups with a small name or a free space between them (", .ref .NAV_1, .text "). A count stands on at most three places. On a phone the menu becomes a bar at the foot (", .ref .CHOICE_1, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The person at the top, the logo at the foot, and a grey zero on every line."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The workspace on top, seven places, \"Queues\" as a group name, the person at the foot."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the order follows the order in which the pages were built `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " product, places, person, in this order `[derived]`."],
      .rung false 10 "10 — ✓" [.text " each place is found by its position after two days `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (", .num .example "2", .text "): it is on every screen of the app."] } ]
  gap := [""]
}

def COMP_10 : Rule := {
  id := .COMP_10
  title := "An alert reads from its sign to its act"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " An alert has its sign at the left, its words in the middle, and its act or its close sign at the right. With two lines, the first says what happened, the second what to do."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "The sign stands at the left on ", .num .source "98", .text " of ", .num .source "111", .text " alerts, the close sign at the right on ", .num .source "60", .text " of ", .num .source "62", .text "."],
      .bullet [.num .source "56", .text "% of alerts have one line of words."],
      .bullet [.text "Mechanism: the sign gives the kind, the words the fact, the right end the way out."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Read it in one breath. An alert with an act never has a close sign as its only other way out when the problem stays. Its words follow ", .ref .ERR_2, .text "."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A red box with a title, four lines of text and the button in a second row."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A sign, \"", .num .example "12", .text " reminders did not leave\", and \"Send again\" at the right."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the act is missing or under the text `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " sign, words, act, on one line `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the act solves the problem from the alert itself `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (", .num .example "1", .text "): small, and read under stress."] } ]
  gap := [""]
}

def COMP_11 : Rule := {
  id := .COMP_11
  title := "An empty place says what will stand there and gives one act"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " An empty state is, from the top: a sign or a drawing, a short title, one line of text, one act."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "On ", .num .source "63", .text " empty states: a sign or a drawing on top on ", .num .source "71", .text "%, a line of text under the title on ", .num .source "92", .text "%, at most two buttons on all."],
      .bullet [.text "Mechanism: a person who sees nothing asks: is it broken, or is it my turn?"]] },
    { kind := .test, label := "Objective test.",
      head := [.text " The title names the thing that is missing, the text says when it appears, and the act makes the first one. It stands where the first item will stand (", .ref .EMPTY_1, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A large drawing and \"Nothing here yet\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A small sign, \"No visits planned\", \"Visits of this week appear here\", and \"Plan a visit\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a blank area, or a joke `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " sign, title, one line, one act `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the act leads to the first item in one step `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (", .num .example "1", .text "): seen once by each person, on the first day."] } ]
  gap := [""]
}

def COMP_12 : Rule := {
  id := .COMP_12
  title := "A plan shows its name, its price, its act and what it holds"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A plan is, from the top: the name, the price with its unit, the act, and the list of what it holds with a sign before each line. All plans of a page have these parts at the same heights."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "On ", .num .source "68", .text " plans: the name at the top left on ", .num .source "50", .text " of ", .num .source "52", .text ", the price in the top third on ", .num .source "52", .text " of ", .num .source "66", .text ". ", .num .source "87", .text "% have a sign before each thing they hold."],
      .bullet [.text "The button stands over the list on ", .num .source "35", .text "% and under it on ", .num .source "54", .text "%."],
      .bullet [.text "Mechanism: plans are compared along lines. A part at another height breaks the line."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Draw a line through the prices, one through the buttons and one through the first lines of the lists: all three are straight. The button goes over the list when the lists differ in length. One plan at most is marked."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Three plans with the button at three heights."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Name, $", .num .example "24", .text " per month, \"Start\", then six lines with a tick."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the parts stand in another order on each plan `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the same parts at the same heights on all plans `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the difference between two plans is read along one line `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (", .num .example "1", .text "): for pages that sell."] } ]
  gap := [""]
}

def COMP_13 : Rule := {
  id := .COMP_13
  title := "The first band of a site: title, one text, at most two acts"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " From the top: the title, one text of a few lines, then the acts, the main one first. A small line over the title stands only when it tells a fact (", .ref .HIER_12, .text ")."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Counted on real screens and published components `[derived]`; no book states it as a floor:"],
      lines := [
      .bullet [.text "On ", .num .source "450", .text " first bands: two buttons on ", .num .source "33", .text "%, one on ", .num .source "26", .text "%, three or more on ", .num .source "0", .text "%."],
      .bullet [.text "The main button stands in the lower third on ", .num .source "226", .text " of ", .num .source "249", .text "."],
      .bullet [.text "Mechanism: what it is, why it matters to me, what I do now."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " The title alone says what the thing is. The text adds one reason. The second act is a quieter one for people who are not ready. The picture stands beside, under or behind the words, never between the title and the acts."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A title, a picture, three lines, four buttons and a row of logos in one window."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A title of eight words, two lines of text, \"Start\" and \"See it work\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over components, kept with the list of component layouts)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the act is out of view, or there are four `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " title, text, at most two acts, all in the first window `[derived]`."],
      .rung false 10 "10 — ✓" [.text " a stranger says after five seconds what it is and what to press `[derived]`."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (", .num .example "2", .text "): it is the page most people see."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "component-layout.md"
  blocks := [prose1, .rule COMP_1, .rule COMP_2, .rule COMP_3, .rule COMP_4, .rule COMP_5, .rule COMP_6, .rule COMP_7, .rule COMP_8, .rule COMP_9, .rule COMP_10, .rule COMP_11, .rule COMP_12, .rule COMP_13] }

end DesignRules.Lib.ComponentLayout
