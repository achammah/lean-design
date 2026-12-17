import DesignRules.Basic

/-! The rule file `diagrams.md` as source. -/

namespace DesignRules.Lib.Diagrams
open DesignRules

def prose1 : Block := .prose [
  [.text "# Diagrams"],
  [],
  [.text "Pillars: 2, 3."],
  [],
  [.text "---"],
  []
]

def DIAG_1 : Rule := {
  id := .DIAG_1
  title := "A diagram answers one question"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Draw a diagram where the answer is a relation, an order, an exchange or a structure. It answers one question, its title says which, and what goes beyond goes into a second view."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "tt-a1i/archify (Apache License): one short title, no subtitle that repeats it, and several views where all lines cross."],
      .bullet [.text "Mechanism: boxes and lines show all relations with the same strength. With two questions in one drawing, no line can be left out."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Read the title, then ask a stranger for the answer after one look. A title that only names the system (\"Architecture\") = fail. A box or a line that can go without a change of the answer goes. The count of nodes follows ", .ref .CRAFT_6, .text ". A list with no relation between its items is a list, never a diagram."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"System overview\": thirty boxes and all that they ever send each other."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"What happens when a payment fails\": six boxes, one path, two ways back."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the drawing holds all that is known and answers nothing `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " one question in the title, and every part serves its answer `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the next question has its own view, one press away, with the same boxes in the same places `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): on every page that explains how something works."] } ]
  gap := [""]
}

def DIAG_2 : Rule := {
  id := .DIAG_2
  title := "A line is followed without a guess"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " No line passes through a box that it does not join, and no two lines run on top of each other. Where a crossing cannot be avoided, the upper line has a border in the colour of the ground."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "tt-a1i/archify (Apache License): lines never cross a strange box, ends on one side are spread evenly, and short jogs are removed."],
      .bullet [.text "Mechanism: the eye follows a smooth line by itself. At a box in the way, or at a shared piece, it must guess."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Follow each line with a finger from end to end. One that touches a strange box, or shares its path with another, = fail. Several lines that end on one side of a box are spread evenly over it. What belongs to one box stands right beside it, joined by one straight piece. The middle piece of a bent line is at least ", .val .diagramLineBend 0 [.num 0, .sep "px"], .text " long."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Three lines that enter a box at one point and leave it as one."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Each line has its own place on the edge; the store stands right under the service that owns it."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a line cannot be followed from end to end `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every line is followed at the first try `[derived]`."],
      .rung false 10 "10 — ✓" [.text " no line crosses another, since the boxes stand in the order of the story `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): the first thing that makes a diagram hard."] } ]
  gap := [""]
}

def DIAG_3 : Rule := {
  id := .DIAG_3
  title := "The usual path runs one way"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The usual course runs in one direction, on one line of boxes. Waits, refusals, second tries and ways back stand beside it. A decision is drawn as a decision, and each line that leaves it carries its answer."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "tt-a1i/archify (Apache License): the good path keeps one lane; waits and failures have their own; a step that asks a question is a decision."],
      .bullet [.text "Mechanism: a person reads the usual case first. Exceptions mixed into it hide both."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Cover all but the usual course: it reads as one straight line of steps. Each way back runs outside of that line. Each box whose words end in a question mark has two named lines out of it or more. A second try that only a note mentions = fail: it is drawn."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Success, refusal and second try in one zigzag."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Order, pay, ship on one line; \"card refused\" below it, with a line back to \"pay\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the usual case cannot be told from the exceptions `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the usual course is one line, the exceptions stand beside it, and each decision names its answers `[derived]`."],
      .rung false 10 "10 — ✓" [.text " a person tells the usual case after one look, and each exception from its own place `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): for a process, a state or an exchange."] } ]
  gap := [""]
}

def DIAG_4 : Rule := {
  id := .DIAG_4
  title := "Each mark has one meaning, and the key holds what is drawn"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The style of a line and the sign at its end tell the kind of relation; the words on it name what moves. The key holds the kinds that are drawn and no other. At most ", .val .diagramStressedParts 0 [.num 0], .text " parts carry emphasis."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "tt-a1i/archify (Apache License): a key lists only what is drawn, a label names the thing that moves, and colour means change where the drawing shows a change."],
      .bullet [.text "Mechanism: a person learns each mark once. A mark with two meanings, or a key with absent kinds, makes them learn in vain."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " List each line style, end sign and colour with its meaning: one meaning each. Compare the key with the drawing: the same set. Read the words on each line: a thing (\"invoice\", \"stock level\"), never only \"sends\" or \"uses\". In a view that shows a change, colour means change alone, and what was removed stays in its place as a pale outline."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Dashed lines for \"later\" on the left side and for \"optional\" on the right."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Dashed for what nobody waits for; the key says so; the words on the line read \"receipt\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a mark has two meanings, or the key names what is not drawn `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " each mark has one meaning, each line names what moves, and the key matches the drawing `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the drawing is understood with no key at all `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): the finish of a diagram that already answers its question."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "diagrams.md"
  blocks := [prose1, .rule DIAG_1, .rule DIAG_2, .rule DIAG_3, .rule DIAG_4] }

end DesignRules.Lib.Diagrams
