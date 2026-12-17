import DesignRules.Basic

/-! The rule file `assistant-and-generated-content.md` as source. -/

namespace DesignRules.Lib.AssistantAndGeneratedContent
open DesignRules

def prose1 : Block := .prose [
  [.text "# Assistant and Generated Content"],
  [],
  [.text "Pillars: 2, 4."],
  [],
  [.text "---"],
  []
]

def GEN_1 : Rule := {
  id := .GEN_1
  title := "Each generated claim opens its source"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A figure, a name or a claim that a model wrote carries a mark that opens its source: the line of the document, the record or the run. A claim with no source says so in words."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "Two published component studies: a small chip after each claim opens the cited line, and a line joins each extracted value to the words it came from."],
      .bullet [.text "nextlevelbuilder/ui-ux-pro-max-skill (MIT): text and pictures made by a model are named as such."],
      .bullet [.text "Mechanism: a fluent sentence reads as true. Only the source lets a person check it, and a check that costs a search is not made."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Take five claims of the screen. Each opens its source in ", .val .assistSourcePresses 0 [.num 0], .text " press, with the exact words marked. A value taken from a document stands beside the words it came from, and a field with no match says \"not in the document\" and shows no guess. Where a reader could take the text for the work of a person, one quiet line says that a model wrote it."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A summary of a contract with three dates and no way to see where they stand in it."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Each date ends with a small chip; a press shows the page with the sentence marked; the missing date reads \"not in the document\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a claim of a model with no source and no word about it `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every figure, name and date opens its source in one press, and what has none says so `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the reader checks a claim without leaving the text, and a correction there changes the record `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): on every screen that shows the work of a model."] } ]
  gap := [""]
}

def GEN_2 : Rule := {
  id := .GEN_2
  title := "A running answer never moves the reader"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " While an answer is written, the screen follows its end only as long as the reader is at the end. The first scroll up stops it, and one button leads back to the newest line."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "shadcn-ui/ui (MIT): a thread follows its newest text, lets go at the first scroll up, and shows the way back only then."],
      .bullet [.text "Mechanism: text that moves under the eyes cannot be read. ", .ref .FEED_8, .text " rules how the words land; this rule rules where the reader stands."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Ask for a long answer and scroll up in the middle of it: the text stands still under the eyes. A button to the newest line appears, and only then. Open an old thread: it stands at its end in the first frame, with no visible run down. The own message that started the answer stays in view at its start."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The page jumps to the last line at each new word."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The reader scrolls up, the text stays; \"Newest\" appears at the foot."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the reader is pulled to the end against their scroll `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the screen lets go at the first scroll up and offers one way back `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the place of reading is kept too when the answer ends, or when the reader comes back to the thread `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): on every thread or log that grows while it is read."] } ]
  gap := [""]
}

def GEN_3 : Rule := {
  id := .GEN_3
  title := "An act of the machine waits as one card"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " An act that a model proposes waits in one card of its own: what will happen, to whom, how much, and from where. Both answers stand in the card, the button names the act, and the card turns into its own result."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "A published component study: a payment card says payee, sum and account in one sentence, and the account is changed in place."],
      .bullet [.text "shadcn-ui/ui (MIT): an approval that waits stands outside the list of finished steps, with both answers."],
      .bullet [.text "Mechanism: the person answers for the act, so the person must see all of it at the moment of the yes. ", .ref .ERR_5, .text " rules the weight of the step, ", .ref .DATA_13, .text " the problem with its act."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find an act that waits. Cover the rest of the screen: the card alone tells what will happen, to whom, how much and from where. The button says the act and its object (", .ref .AFFORD_9, .text "). After the yes the same card shows the result; after the no it says what did not happen. A waiting act drawn as one more line among the steps that ran = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A line \"Waiting for approval\" in a log, with the details behind a link."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Send the reminder to North Shop at nine?\", the text of the reminder, \"Not now\" and \"Send at nine\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the person says yes to an act whose object or sum is not in view `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " one card holds the act, its object, its size and both answers `[derived]`."],
      .rung false 10 "10 — ✓" [.text " what can be changed is changed inside the card, and the result stands where the question stood `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): a yes given blind is the worst fault of an assistant."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "assistant-and-generated-content.md"
  blocks := [prose1, .rule GEN_1, .rule GEN_2, .rule GEN_3] }

end DesignRules.Lib.AssistantAndGeneratedContent
