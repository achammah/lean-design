import DesignRules.Basic

/-! The rule file `showcase-pages.md` as source. -/

namespace DesignRules.Lib.ShowcasePages
open DesignRules

def prose1 : Block := .prose [
  [.text "# Showcase Pages"],
  [],
  [.text "Pillars: 1, 3."],
  [],
  [.text "---"],
  []
]

def SHOW_1 : Rule := {
  id := .SHOW_1
  title := "The first screen works and says one thing"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The first screen of a showcase page holds the visitor's main action in working form and leaves one nameable thing."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky: the main task starts on the first screen; the top bar holds one filled button; no large empty band."],
      .bullet [.text "pbakaus/impeccable (Apache-2.0): a visitor names what the page offers after the first screen."],
      .bullet [.text "Leonxlnx/taste-skill (MIT): the first screen holds one hard fact; the hero holds few actions; a phone action bar never repeats an action already on screen."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) The main task (search, slots, add to cart) can start in the first viewport; a \"Learn more\" where a form belongs = fail. (b) After one viewport a reader names one thing, not a mood; ", .ref .NAV_1, .text " asks the same of a home hero. (c) The first screen holds one hard fact: a number, a place, a price or a date. (d) The hero holds one primary action and at most one secondary action. (e) The top bar holds one filled button; \"Log in\" is a text link. (f) At ", .val .showFirstScreenSize 0 [.num 0, .sep "x", .num 1], .text ", no empty band takes more than ", .val .showEmptyBandShare 0 [.num 0, .sep "%"], .text " of the height. (g) A fixed phone action bar appears only once the page's own copy of that action has scrolled away."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A hero of a slogan, three buttons and a \"Learn more\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A hero with the booking form, \"From €19 a night\" and one button."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check of the first viewport of a live page)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — the first viewport offers no working start of the main task, and the hero holds ", .num .rung "≥3", .text " actions ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky; Leonxlnx/taste-skill)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " the main task starts in the first viewport, the hero holds one primary and at most one secondary action, one hard fact shows, and no empty band exceeds ", .val .showEmptyBandShare 0 [.num 0, .sep "%"], .text " of the height ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky; Leonxlnx/taste-skill)*", .text "."],
      .rung false 10 "10" [.text " — + a cold reader names the one thing after one viewport, the top bar holds one filled button, and a phone action bar waits until the page's own copy has scrolled away ", .source "*(source: pbakaus/impeccable; heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky; Leonxlnx/taste-skill)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. N/A on an app screen."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): the first screen decides whether a visitor stays, in every look."] } ]
  gap := [""]
}

def SHOW_2 : Rule := {
  id := .SHOW_2
  title := "Hero composition"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A hero with a visual gives it half the width or more, centres text on it, and puts scene text on the calm part."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky: a split hero gives the visual real width and centres the text block on it; text over a scene sits on its calm part."],
      .bullet [.text "pbakaus/impeccable (Apache-2.0): a multi-column opening keeps its columns of similar length."],
      .bullet [.text "Conflict K44: unslop's centring stands for a split hero; a ban on vertical centring is one house style and is not taken."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) A split hero gives the visual half the width or more, or stacks the text above a large product view; a small visual under a centred stack = flag. A hero led by text alone, with no visual, passes. (b) In a split, the centre of the text block sits within ", .val .showHeroCentreOffset 0 [.num 0, .sep "%"], .text " of the hero height of the visual's centre. (c) In a full-bleed scene the text sits on the calm part, above the middle. (d) In a multi-column opening, no column runs far past the fold while its sibling ends inside it."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A centred headline, two buttons and a thumbnail screenshot below."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Text on the left and a large product view on the right; or a quiet centred text hero with no picture."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check of the hero of a live page)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — a thumbnail visual under a centred stack, or text set on the busy part of a scene ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " the visual takes half the width or more, or sits large under stacked text; split text centres within ", .val .showHeroCentreOffset 0 [.num 0, .sep "%"], .text " of the hero height; scene text sits on the calm part ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky)*", .text "."],
      .rung false 10 "10" [.text " — + no column of a multi-column opening runs far past the fold while a sibling ends inside it ", .source "*(source: pbakaus/impeccable)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. A hero with no visual passes this rule. N/A on an app screen."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): a weak hero costs a showcase page attention, not function."] } ]
  gap := [""]
}

def SHOW_3 : Rule := {
  id := .SHOW_3
  title := "A long page has pacing and proof"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A long showcase page alternates dense and quiet bands, shows what each heading promises, and ends on a real close."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "pbakaus/impeccable (Apache-2.0): a long page alternates dense and quiet bands and ends on a close; an article keeps one reading path; a themed look keeps its function."],
      .bullet [.text "Leonxlnx/taste-skill (MIT): every promise in a heading is shown in a picture; only a price list, an FAQ, a specs table or a form goes without one."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Two dense bands in a row with no quiet band between = flag. (b) The last viewport holds a primary action or a summary, not footer links alone. (c) Each heading's claim has a picture or a live example on the same screen. (d) A section shows the real thing; only a price list, an FAQ, a specs table or a form goes without a picture, and two such sections never touch. (e) An article keeps one reading path, with related links in one block at the end. (f) A world look still lets its navigation, text and actions work. (g) An object look keeps the object's real form: a book opens to two pages, never three."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A page of eight dense feature grids that ends in a footer."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Grids broken by a quiet quote band, ending on \"Start free\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check of a full-page scroll)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥3", .text " dense bands in a row, and the page ends on footer links alone ", .source "*(source: pbakaus/impeccable)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " no two dense bands touch, every heading's claim is shown on its screen, and the last viewport holds a primary action or a summary ", .source "*(source: pbakaus/impeccable; Leonxlnx/taste-skill)*", .text "."],
      .rung false 10 "10" [.text " — + only a price list, an FAQ, a specs table or a form goes without a picture and no two such touch; an article keeps one path; a world or object look keeps its navigation and its real form ", .source "*(source: Leonxlnx/taste-skill; pbakaus/impeccable)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. N/A on an app screen and on a page of one screen."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): pacing and proof keep a visitor reading; a lapse costs attention, not function."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "showcase-pages.md"
  blocks := [prose1, .rule SHOW_1, .rule SHOW_2, .rule SHOW_3] }

end DesignRules.Lib.ShowcasePages
