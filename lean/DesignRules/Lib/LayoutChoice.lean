import DesignRules.Basic

/-! The rule file `layout-choice.md` as source. -/

namespace DesignRules.Lib.LayoutChoice
open DesignRules

def prose1 : Block := .prose [
  [.text "# Layout Choice"],
  [],
  [.text "Pillars: 1, 3."],
  [],
  [.text "---"],
  []
]

def CHOICE_1 : Rule := {
  id := .CHOICE_1
  title := "Choose the layout from the list, part by part"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Before the first element, name the layout with entries of the layout list: one frame, one screen, one or two arrangements, the view of each set, and each layer. \"A dashboard\" is no layout."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from a count on whole screens; no book states it as a floor:"],
      lines := [
      .bullet [.text "The list merges ", .num .source "3,638", .text " entries of ", .num .source "172", .text " published catalogues into ", .num .source "488", .text " layouts; ", .num .source "962", .text " whole screens were named with it."],
      .bullet [.text "Two readers named ", .num .source "40", .text " screens apart: they gave the same screen on ", .num .source "36", .text " and a shared arrangement on ", .num .source "39", .text ". The names are stable enough to work with."],
      .bullet [.text "Mechanism: a layout with a name has known plans, a known phone form and known limits. One without a name is drawn from habit."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " The design file holds five lines before the first element is drawn: frame, screen, arrangement, views, layers. Each line is an entry of `layouts/README.md` of the skill, or it says in one sentence what stands where. A missing line = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A design file that says \"a clean dashboard with cards\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Frame: icon rail. Screen: inbox. Arrangement: list and detail. View: lines that start with an object. Layer: small tools at the selection."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over screens, kept with the atlas)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the page is drawn and no part of its layout has a name `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " all five parts are named before the first element, each with an entry of the list or one sentence of what stands where `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the phone and the desktop each have their own five lines, and each line that leaves the usual choice names its reason in the content `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): every later choice stands on this one, in every look."] } ]
  gap := [""]
}

def CHOICE_2 : Rule := {
  id := .CHOICE_2
  title := "Start from what the job usually takes"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " For a known job, start with the frame and the arrangement that most screens of that job and that kind take. Leave them only for a property of the content, written beside the choice."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from a count on whole screens; no book states it as a floor:"],
      lines := [
      .bullet [.text "Of ", .num .source "46", .text " pairs of a job and a kind of screen with six screens or more, ", .num .source "40", .text " share one arrangement on half of their screens or more."],
      .bullet [.text "Examples: payment on a desktop: main part and side column, ", .num .source "15", .text " of ", .num .source "16", .text "; overview on a desktop: bands from summary to detail, ", .num .source "59", .text " of ", .num .source "74", .text "; talk with one or a few on a phone: one column, ", .num .source "10", .text " of ", .num .source "10", .text "; page to look around on a phone: shelves, ", .num .source "11", .text " of ", .num .source "16", .text "."],
      .bullet [.text "Mechanism: people learned the form of the job in other products. A known form costs them no reading, and the new idea then stands out."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the job in `layouts/README.md` of the skill and read its usual choice. The same frame and arrangement = pass. Another one = the design file names the property of the content that asks for it: a count, a size, a relation, an order in time. \"Fresher\" or \"unlike others\" = fail. ", .ref .LAY_11, .text " asks the same of every division of the page; ", .ref .NAV_4, .text " keeps the frame across pages."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A payment page with the sum above a chart, because it looks new."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A staff schedule that keeps people down and days across, and puts its new idea inside the cells."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over screens, kept with the atlas)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the layout differs from the usual one of the job and no reason is written `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the frame and the arrangement are the usual ones of the job, or each departure names the property of the content behind it `[derived]`."],
      .rung false 10 "10 — ✓" [.text " a person who knows the job finds everything at the place they expect, and the new idea sits on top of that form `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): a daily tool that leaves its known form is read again each time."] } ]
  gap := [""]
}

def CHOICE_3 : Rule := {
  id := .CHOICE_3
  title := "A phone screen is chosen again"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A phone screen is a choice of its own, never the desktop screen made narrow. Each region of the desktop takes its phone form."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from a count on whole screens; no book states it as a floor:"],
      lines := [
      .bullet [.text "One column of content on ", .num .source "335", .text " of ", .num .source "339", .text " phone screens; no menu at the side on ", .num .source "339", .text " of ", .num .source "339", .text "."],
      .bullet [.text "A list and its detail never stand side by side on a phone: ", .num .source "339", .text " of ", .num .source "339", .text ". A set is drawn without a table on ", .num .source "280", .text " of ", .num .source "286", .text "."],
      .bullet [.text "Mechanism: a phone shows about a quarter of the area of a desktop window, under a thumb. A region that only shrinks is neither read nor pressed."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Write the phone form of each desktop region. A region with no phone form, or one that is only narrower = fail. ", .ref .LAY_6, .text " rules the sizes, ", .ref .LAY_9, .text " the overflow and ", .ref .LAY_13, .text " the edges."],
      lines := [
      .bullet [.text "Side menu: a bar of places at the foot, or a back arrow."],
      .bullet [.text "Side column: under the main part, or a sheet from the foot."],
      .bullet [.text "List and detail: two screens with a way back."],
      .bullet [.text "Table: lines or cards, name first."],
      .bullet [.text "Board: one column at a time, the others beside it."],
      .bullet [.text "Dialog: a sheet from the foot, or the whole screen."],
      .bullet [.text "Figures in a row: two across, or one large with the rest under it."]] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A side menu of words squeezed to a strip, and a table of six columns that scrolls sideways."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A bar with four places at the foot; each line of the table as a name, two facts and a value; the detail on a screen of its own."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over screens, kept with the atlas)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the phone shows the desktop layout, narrower `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every desktop region has a phone form from the list above, and nothing scrolls sideways but a row made for it `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the phone screen would stand alone as the design of the job on a phone, with the main act in reach of the thumb `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): the phone is where most people open most products."] } ]
  gap := [""]
}

def CHOICE_4 : Rule := {
  id := .CHOICE_4
  title := "Columns of content by kind of screen"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A phone holds ", .val .choicePhoneColumns 0 [.num 0], .text " column of content, a tablet at most ", .val .choiceTabletColumns 0 [.num 0], .text ", a desktop at most ", .val .choiceDesktopColumns 0 [.num 0], .text " beside its menu."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from a count on whole screens; no book states it as a floor:"],
      lines := [
      .bullet [.text "Phone: ", .num .source "335", .text " of ", .num .source "339", .text " screens. Tablet: ", .num .source "97", .text " of ", .num .source "104", .text ". Desktop: ", .num .source "491", .text " of ", .num .source "503", .text "."],
      .bullet [.text "Mechanism: each column is one more place to look; past three, a person no longer knows where the next thing appears."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count the regions of content that stand side by side at the working window, without the menu. More than the number of the kind = fail, unless the columns are equal lanes of one set (states, people, days)."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A desktop page with a menu, a list, a record, a feed and a help column."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A menu, the list and the record; the feed behind a tab of the record."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over screens, kept with the atlas)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a phone with two columns of text, or a desktop with five regions side by side `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the count holds at each working window `[derived]`."],
      .rung false 10 "10 — ✓" [.text " each column has one job that a person can name, and the widest one holds what they came for `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): it holds on nearly all screens, and a board or a calendar is a fair exception."] } ]
  gap := [""]
}

def CHOICE_5 : Rule := {
  id := .CHOICE_5
  title := "The menu keeps its size"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A side menu of words takes ", .val .choiceMenuShare 0 [.num 0, .sep "–", .num 1, .sep "%"], .text " of a desktop window. A bar at the foot of a phone holds ", .val .choiceFootPlaces 0 [.num 0, .sep " to ", .num 1], .text " places."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from a count on whole screens; no book states it as a floor:"],
      lines := [
      .bullet [.text "Side menu: ", .num .source "177", .text " of ", .num .source "195", .text " desktop screens with one."],
      .bullet [.text "Foot bar: ", .num .source "80", .text " of ", .num .source "109", .text " phone screens with one. Material Design names the same count for its navigation bar."],
      .bullet [.text "Mechanism: a wider menu takes room from the work; a narrower one cuts its words. More than five places leave each too small for a thumb."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Measure the menu against the window at each working width. Outside the band = flag; fold it to icons under the tablet width. Count the places of the foot bar; a sixth goes behind the last one."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A menu of ", .num .example "360px", .text " on a window of ", .num .example "1280px", .text ", or a foot bar with seven places."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A menu of ", .num .example "232px", .text " on that window; four places and one for the rest."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over screens, kept with the atlas)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the menu takes a third of the window, or the foot bar holds more than five places `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the menu stays in the band at each working width and the foot bar holds its count `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the menu holds its words on one line, folds to icons when the window narrows, and the open place is marked by fill and weight `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): a floor for the frame; ", .ref .NAV_2, .text " rules what may stand in the menu."] } ]
  gap := [""]
}

def CHOICE_6 : Rule := {
  id := .CHOICE_6
  title := "Few ways to draw sets on one screen"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " One screen draws its sets in few ways: at most ", .val .choiceViewsSmall 0 [.num 0], .text " on a phone or a tablet, at most ", .val .choiceViewsDesktop 0 [.num 0], .text " on a desktop."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from a count on whole screens; no book states it as a floor:"],
      lines := [
      .bullet [.text "Phone and tablet: ", .num .source "410", .text " of ", .num .source "443", .text " screens. Desktop: ", .num .source "451", .text " of ", .num .source "503", .text "."],
      .bullet [.text "Mechanism: each view (figures, chart, table, cards, lines) has its own way of reading. A person pays for each one again."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " List the views of the screen by their names in `layouts/README.md` of the skill: a row of figures is one, a chart is one, a table is one. Over the number = merge two sets into one view, or move one to its own page. ", .ref .DENS_3, .text " asks what each one earns."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " An overview with figures, a chart, a ring, a table, cards and a feed."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Figures, one chart, and the list of what needs a look."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over screens, kept with the atlas)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " five views or more on one desktop screen `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the count holds on every screen `[derived]`."],
      .rung false 10 "10 — ✓" [.text " a person reads the whole screen with two ways of reading, and the second one answers the question that the first one raises `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): the count behind most cluttered screens."] } ]
  gap := [""]
}

def CHOICE_7 : Rule := {
  id := .CHOICE_7
  title := "Figures stand above what they sum up"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " On an overview or an analysis, the figures or the picture stand above the list that they sum up."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from a count on whole screens; no book states it as a floor:"],
      lines := [
      .bullet [.num .source "87", .text " of ", .num .source "90", .text " overview and analysis screens that hold both."],
      .bullet [.text "Mechanism: the answer first, the proof after. A list on top makes the person do the sum."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " On each screen with figures and a list of the same thing, the figures come first in reading order. A list above its own sum = fail. ", .ref .HIER_11, .text " rules the rest of the order."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A table of invoices with the total due under its last line."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The total due on top, the late ones beside it, the invoices under them."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over screens, kept with the atlas)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the list stands above its figures `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " figures, then picture, then list, on every overview `[derived]`."],
      .rung false 10 "10 — ✓" [.text " each figure is also the way into the lines behind it `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): it holds on nearly every overview that was counted."] } ]
  gap := [""]
}

def CHOICE_8 : Rule := {
  id := .CHOICE_8
  title := "A line starts with its object"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Each line of a list starts with a small object that tells its kind or its state: a face, a logo, an icon, a box to tick, a picture."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from a count on whole screens; no book states it as a floor:"],
      lines := [
      .bullet [.num .source "337", .text " of ", .num .source "395", .text " screens with a list."],
      .bullet [.text "Mechanism: the eye runs down the left edge. An object there is told apart faster than a word."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Look at the first ", .num .marker "24px", .text " of each line. The same generic icon on every line tells nothing = fail; leave it out and start with the name. ", .ref .TABLE_1, .text " rules the rest of the line."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Twelve lines that all start with the same folder icon."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The face of the person, the logo of the bank, or a ring that shows the state."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over screens, kept with the atlas)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " every line starts with the same mark `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the object at the start differs where the things differ, or the line starts with its name in strong ink `[derived]`."],
      .rung false 10 "10 — ✓" [.text " a person finds one line by its object alone, without reading `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): a help for lists that people scan; a list of plain names may go without."] } ]
  gap := [""]
}

def CHOICE_9 : Rule := {
  id := .CHOICE_9
  title := "One layer, from its own place"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " At most ", .val .choiceOpenLayers 0 [.num 0], .text " layer is open over a page. On a phone it rises from the foot or fills the screen. On a desktop it hangs from its control, or stands in the middle for a task of its own."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from a count on whole screens; no book states it as a floor:"],
      lines := [
      .bullet [.text "One layer open at a time: ", .num .source "116", .text " of ", .num .source "119", .text " screens with a layer."],
      .bullet [.text "On a phone, from the foot or over the whole screen: ", .num .source "32", .text " of ", .num .source "39", .text "."],
      .bullet [.text "Mechanism: the place of a layer tells what it belongs to. Two layers hide that, and the way back."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Open every layer at the working window. A second layer over the first = fail (", .ref .DLG_6, .text "). On a phone, a box in the middle that holds more than one question and two acts = fail. ", .ref .DLG_3, .text " says when a layer blocks the page."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A date box over a filter box over a list."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The dates inside the filter sheet; the sheet rises from the foot."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a count over screens, kept with the atlas)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " layers lie over layers `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " one layer at a time, anchored by the kind of screen `[derived]`."],
      .rung false 10 "10 — ✓" [.text " each layer keeps its subject in view, and a person knows from its place what it belongs to `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): it decides whether a person feels lost."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "layout-choice.md"
  blocks := [prose1, .rule CHOICE_1, .rule CHOICE_2, .rule CHOICE_3, .rule CHOICE_4, .rule CHOICE_5, .rule CHOICE_6, .rule CHOICE_7, .rule CHOICE_8, .rule CHOICE_9] }

end DesignRules.Lib.LayoutChoice
