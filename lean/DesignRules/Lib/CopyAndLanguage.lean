import DesignRules.Basic

/-! The rule file `copy-and-language.md` as source. -/

namespace DesignRules.Lib.CopyAndLanguage
open DesignRules

def prose1 : Block := .prose [
  [.text "# Copy & Language"],
  [],
  [.text "Words on the interface. Pillars: 2, 3."],
  [],
  [.text "---"],
  []
]

def COPY_1 : Rule := {
  id := .COPY_1
  title := "Omit needless words; instructions must die"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Cut instructional text, welcome blurbs, and promotional filler ruthlessly (halve, then halve again); the goal for instructions is elimination via self-evidence, with survivors at ", .val .copyInstructionSentencesMax 0 [.sep "≤", .num 0], .text " short sentence. Applies to button labels, headers, hints, and status text alike. On a working screen the words do three jobs only `[derived]`: they orient, report a state and enable an action. A section title, a column head, a field label or a cell names its thing in a few words; a full sentence where a label belongs, and a marketing voice on a dashboard (a banner of hero numbers, a motivational sub-heading), are needless words. A heading and the line under it never say the same thing, and one label appears once per container `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Krug's Third Law, p.77. Mechanism — the payoff is triple, p.77; default stance, p.62"],
      .bullet [.text "Krug on instructions, p.78. His worked rewrite cuts 103 words to 34 with zero loss (pp.78–79)."],
      .bullet [.text "Universal Principles: \"Excess is noise.\" (p.224); mechanism (p.224)"] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Remove any sentence/paragraph and check whether task completion or comprehension changes — unchanged = it goes. A first audit pass must achieve ", .val .copyAuditWordReduction 0 [.sep "≥", .num 0, .sep "%"], .text " word-count reduction on instructional blocks without losing a fact the user needs; if it can't, the block wasn't audited hard enough. Remove ALL helper text from a control: if a first-time user still operates it correctly (labeling, placeholder convention, affordance), the instruction was unnecessary; any surviving instruction is ", .val .copyInstructionSentencesMax 0 [.sep "≤", .num 0], .text " short sentence. `[derived]` Labels: every section title, column head, field label and cell reads as a name, not as a sentence with a subject and a verb; count the sentence-shaped labels: target ", .val .copySentenceLabels 0 [.num 0], .text ". `[derived]` Say it once: delete the line under each heading, and when nothing is lost it goes; the same visible string ", .val .copyRepeatedStringFail 0 [.num 0], .text " times in one card = fail; on a dashboard no sentence stands outside a tooltip, an empty state or an error note (", .ref .ERR_3, .text "), and no generated paragraph of insights sits on the page."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A settings page opens with Welcome to your account settings page! Here you can manage all aspects of your account, including your profile, security, and notification preferences. Feel free to explore the options below… — and the search box above it carries a paragraph explaining how to type keywords and click Search. A section titled \"What our customers are saying about delivery\"; a table cell \"Depot North can spare 8\"; a dashboard under the banner Your business at a glance, and it is looking great. \"Invoices\" over \"Here are your invoices\"; a generated summary paragraph of insights above the figures."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The page opens directly with the \"Profile / Security / Notifications\" section headers and their controls; the search control is a box + magnifier + \"Search\", nothing else. \"Delivery feedback\"; \"Depot North · 8\"; the dashboard opens on its first figures. \"Invoices\" over the table; a suggested question in the assistant panel."] },
    { kind := .crop, label := "Crop.",
      head := [.text " KR-08 (Krug Ch.5 \"Before: 103 Words / After: 34 Words\" figure, pp.78–79)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a full welcome-blurb/promotional paragraph precedes the actual content with zero functional information, AND a control requires a full instructional paragraph to operate ", .source "*(source: Don't Make Me Think Krug Third Law p.77 + instructions p.78, \"Welcome to your account settings page\" case)*", .text "."],
      .rung false 2 "2" [.text " — filler paragraph gone, but ", .num .rung "≥2", .text " sentences in the block are removable by the deletion test (unchanged task completion/comprehension without them) ", .source "*(Krug — deletion test, p.77)*", .text "."],
      .rung false 4 "4" [.text " — exactly ", .num .rung "1", .text " removable sentence remains; maximal-cut attempt still recovers ", .num .rung "20–40%", .text " of the block's words ", .source "*(Krug Third Law, p.77)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .copyRemovableSentences 0 [.num 0], .text " removable sentences; maximal-cut attempt recovers ", .val .copyMaxCutRecovery 0 [.sep "≤", .num 0, .sep "%"], .text " further words; no control requires a full paragraph to operate ", .source "*(Krug — \"get rid of half... then half again\" p.77; instructions p.78)*", .text "."],
      .rung false 6 "6" [.text " — + every control operable without its helper text, but ", .num .rung "≥1", .text " surviving instruction is multi-sentence ", .source "*(Krug — instructions, p.78)*", .text "."],
      .rung false 7 "7" [.text " — + every surviving instruction ", .val .copyInstructionSentencesMax 0 [.sep "≤", .num 0], .text " short sentence ", .source "*(Krug p.78)*", .text "; ", .val .copySentenceLabels 0 [.num 0], .text " sentence-shaped labels (a section title, a column head or a cell that reads as a sentence) ", .source "*([derived])*", .text ".; no line under a heading repeats it, and no string stands ", .val .copyRepeatedStringFail 0 [.num 0], .text " times in one card ", .source "*([derived])*"],
      .rung false 8 "8" [.text " — + ", .num .rung "0", .text " instructional text of any kind; labeling/placeholder/affordance alone suffice (at most a one-word microcopy hint) ", .source "*(Krug — instructions p.78)*", .text "."],
      .rung false 9 "9" [.text " — + ", .num .rung "0", .text " filler blocks of any size (no welcome text, self-promotion, or restated-page-purpose text) anywhere on the surface ", .source "*(Krug — \"presumed guilty until proven innocent\" p.62; Universal Principles — Signal-to-Noise/Excess-is-noise p.224)*", .text "."],
      .rung false 10 "10" [.text " — zero removable words remain anywhere in the block; every word carries a fact the user needs, matching the ", .num .example "103", .text "→", .num .example "34", .text "-word rewrite ", .source "*(Krug — worked rewrite pp.78–79; Universal Principles p.224)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Krug (Third Law + instructions, both weighted high) and Universal Principles (Signal-to-Noise, high) agree."] } ]
  gap := [""]
}

def COPY_2 : Rule := {
  id := .COPY_2
  title := "Write for scanning"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Users scan and satisfice — design copy as billboard, not literature: front-loaded keywords, headings, bolded anchor fragments that alone carry the task-critical path."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Krug, p.39"],
      .bullet [.text "Krug, p.40. Mechanism — users are \"usually on a mission\" and \"know they don't need to read everything,\" so scanning, not reading, is how they find the relevant bits (p.40)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Strip the page's body copy of everything except headings/bold/links: a reader following ONLY the emphasized fragments must still complete the primary task. An incomplete or misleading emphasized-only path = the copy relies on reading, not scanning — fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"No setup fee, cancel anytime\" buried mid-paragraph under a generic \"Details\" heading, indistinguishable from surrounding prose."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"No setup fee · cancel anytime\" bolded directly under the price; the paragraph, if kept, only elaborates."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — the single most important fact (differentiator, price, CTA condition) is buried in unstyled prose with no scannable echo anywhere ", .source "*(source: Don't Make Me Think Krug p.40, buried \"no setup fee\" case)*", .text "."],
      .rung false 2 "2" [.text " — some facts are scannable but the primary task-critical fact is not; the emphasized-only path is misleading or incomplete ", .source "*(Krug — scanning behavior, p.40)*", .text "."],
      .rung false 4 "4" [.text " — the primary task-critical fact is emphasized and the task is completable from the emphasized-only path, but ", .num .rung "≥2", .text " secondary task-relevant facts (price condition, differentiator, CTA condition) still require reading unstyled prose ", .source "*(Krug p.40)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " task completable from headings/bold/links alone; ", .val .copyUnechoedSecondaryFacts 0 [.sep "≤", .num 0], .text " secondary task-relevant fact has no heading/bold/link echo ", .source "*(Krug — \"billboard going by at 60 miles an hour\" p.39)*", .text "."],
      .rung false 6 "6" [.text " — + ", .num .rung "0", .text " unechoed task-relevant facts remain; only nice-to-know detail requires reading prose ", .source "*(Krug p.40)*", .text "."],
      .rung false 7 "7" [.text " — + all headings/links front-load their differentiating keyword in the first two words, with ", .num .rung "≤1", .text " exception ", .source "*(Krug — scanning/keyword prominence, p.40)*", .text "."],
      .rung false 8 "8" [.text " — + zero front-loading exceptions across every heading/link on the surface ", .source "*(Krug p.40)*", .text "."],
      .rung false 9 "9" [.text " — + body prose, where kept, is verified optional enrichment only — removing it changes nothing about task completion ", .source "*(Krug — scanning vs. reading, p.40)*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ case exactly: bolded \"No setup fee · cancel anytime\" directly under price, prose (if any) purely elaborates ", .source "*(Krug — billboard principle pp.39–40)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Krug weights scanning high (\"foundational... underlies almost every other principle\")."] } ]
  gap := [""]
}

def COPY_3 : Rule := {
  id := .COPY_3
  title := "Plain, active, precise — in the user's vocabulary"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Simple language, active voice, audience-matched precision; task vocabulary, never system vocabulary (no raw statuses, codes, internal nouns) — and never over-simplified into imprecision. Interface text is written, not spoken `[derived]`: a label names the thing (\"Changes\", \"This depot\") where a spoken line would address the reader (\"Here is what changed\", \"Your depot\"); a spoken register is a choice of the product's voice (", .ref .COPY_4, .text "), never the default. A status string states its form: in progress, done, failed, unavailable or partial, a partial one with both counts (\"", .num .example "7 of 10", .text " rows imported. ", .num .example "3", .text " failed: retry\"). A working label ends in an ellipsis (\"Saving…\"), a count beside its noun is a digit, and a section heading names a thing or makes a plain claim `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Universal Principles, p.198; the explicit caution (p.198); and \"do not write for the formula\" — readability formulas are only rough guides that should not outweigh other considerations (p.198)."],
      .bullet [.text "About Face (unified file model, Ch14): Save/Save As/Close dialogs mirror how the machine stores data rather than how users think (p.325); the fix removes any user-facing sign of the two copies (p.338), design principle \"Save documents and settings automatically.\" (p.337). Mechanism — copy exposing the implementation model is excise: work serving the system's internal bookkeeping, not the user's goal (pp.283–285)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Run the copy through a readability formula (the book cites Fry's Graph): the estimated grade level must MATCH the intended audience's reading level, not merely be minimized. Zero internal-concept leaks (temp filenames, status codes, table names, implementation nouns) outside debug surfaces. Each term is one the target user would themselves use for the thing. `[derived]` Spoken style: count the labels and headings that address the reader or narrate (a pronoun, \"here is\", \"let's\") where the product's voice does not call for it (", .ref .COPY_4, .text "): target ", .val .copySpokenLabels 0 [.num 0], .text ". Status strings: each one shows which of the five forms it is, and a partial result gives both counts. `[derived]` Working labels, counts and headings: a loading label ends in the ellipsis character (\"Loading…\", never three dots); a count next to a noun is a digit (\"", .num .example "8", .text " invoices\"); \"&\" stands only in labels under ", .val .copyAmpersandLabelMax 0 [.num 0], .text " characters; a section heading names a thing or makes a plain claim in ", .val .copyHeadingWords 0 [.num 0, .sep " to ", .num 1], .text " words, with no bare command, no question outside an FAQ and no colon heading; an FAQ question is in the buyer's words, ", .val .copyFaqQuestionChars 0 [.num 0], .text " characters at most, and its answer starts with the answer."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Oopsie, something went wonky!\" in a developer API error; \"Do you want to save changes to Untitled-4.tmp?\" exposing the memory-vs-disk distinction the user never asked to think about; a stock tool that labels its panels \"Here is what changed\" and \"Pick one from\", and reports an import as \"Done\" when 3 of 10 rows failed. \"Loading...\" with three dots over \"eight invoices\"; a section heading \"Why choose us?\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Request failed: missing required field `apiKey`. See docs/auth.\"; silent autosave with rename-in-place — no save dialog at all; the panels read \"Changes\" and \"Available at\", and the import reports \"7 of 10 rows imported. 3 failed: retry\". \"Loading…\"; \"8 invoices\"; a section heading \"Same-day payouts\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — register mismatched to audience in a way that obscures meaning (childish for a technical audience, or jargon-heavy for a general one), AND a user-facing internal concept (temp filename, storage-model exposure) leaks with an equivalent user-goal phrasing available and unused ", .source "*(source: Universal Principles p.198; About Face #19 p.… \"save changes to Untitled-4.tmp\" case)*", .text "."],
      .rung false 2 "2" [.text " — register roughly appropriate but inconsistent across copy, and ", .num .rung "≥2", .text " internal-concept leaks remain ", .source "*(Universal Principles p.198; About Face #19)*", .text "."],
      .rung false 4 "4" [.text " — register mostly consistent, exactly ", .num .rung "1", .text " internal-concept leak remains after most have been translated to user-goal language ", .source "*(About Face #19)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " estimated grade level (Fry's-graph style: sentence length + syllable count) matches the intended audience's reading level — not merely minimized — on the sampled passage; ", .val .copyInternalLeaks 0 [.num 0], .text " internal-concept leaks outside true debug surfaces ", .source "*(Universal Principles p.198; About Face #19)*", .text "."],
      .rung false 6 "6" [.text " — + the grade-level match holds across ", .num .rung "≥2", .text " sampled passages, each within the audience's level ", .source "*(Universal Principles — Fry's-graph measure, p.198)*", .text "; every status string states its form, a partial one with both counts ", .source "*([derived])*", .text ".; working labels end in \"…\", counts are digits, and every section heading names a thing or makes a plain claim ", .source "*([derived])*"],
      .rung false 7 "7" [.text " — + ", .num .rung "0", .text " passive-voice sentences in the sampled instructional/status copy ", .source "*(Universal Principles — readability factors, p.198; [derived])*", .text "; ", .val .copySpokenLabels 0 [.num 0], .text " labels in a spoken style that the product's voice did not choose ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + the underlying mechanism a leak would expose (save/sync state) is handled automatically rather than merely relabeled ", .source "*(About Face #19)*", .text "."],
      .rung false 9 "9" [.text " — + ", .num .rung "0", .text " phrasings where simplification/cuteness removed a detail the user needs to act (no vague term where the audience's own precise term exists) ", .source "*(Universal Principles — \"overly simple language obscures meaning\" p.198)*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ case: plain, active, fully precise for its technical audience with no meaning lost to simplification, and the internal mechanism fully absorbed (no exposing dialog at all) ", .source "*(Universal Principles p.198; About Face #19, unified-file-model case)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Universal Principles weights Readability med; About Face weights the internal-model leak high only where save/sync/storage state is user-facing (conditional), noted; med carried as the general case."] } ]
  gap := [""]
}

def COPY_4 : Rule := {
  id := .COPY_4
  title := "Tone is a system axis; clarity beats cleverness"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Copy register (formal vs casual) is a personality axis applied consistently everywhere; error/alert tone is polite and never blaming; and when a clever/branded phrasing costs comprehension, the obvious word wins. One thing has one name everywhere `[derived]`: the word on the menu is the word in its toast and in its confirmation; the product speaks of the user in one person (\"my\" or \"your\", never both; \"your\" on a new surface); labels and headings are set in sentence case (small spaced capitals are allowed for the group labels of a side bar and for column heads, and for the label of the one main figure only when the design record picks it in the Label case setting); a done state is reported flat, with no exclamation mark (\"Changes saved\"). Exclamation marks follow the voice card of the design record and never touch an error, money, a form or a done state; a label, button, caption or cell of one clause ends without a period; jokes, puns and emoji stay away from loss `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI, p.26; register is one of the concrete personality factors picked once and held with typeface, color, and radius (pp.20–26)."],
      .bullet [.text "About Face, p.647. Mechanism — an error dialog is the application's report that it failed at its job (p.647), so blame-language inverts reality."],
      .bullet [.text "Krug, p.102. Mechanism — a label needing close inspection to justify itself fails the glance test (p.51)."],
      .bullet [.text "Outside source for the voice card and the exclamation, period and humour checks: unslop, impeccable and taste-skill. Credit: Damir Sokolovsky, unslop (CC BY 4.0), for the adopted sentences of this rule."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Register consistent across onboarding/confirmations/errors — no formal↔jokey swings between screens. Zero fault-attributing error phrasing (no \"you entered,\" \"invalid,\" \"you must\" — ", .ref .ERR_3, .text " scan). Standard-function labels use the standard word (Search/Cart/Home); any deviation carries a written rationale (", .ref .AFFORD_1, .text "). `[derived]` Pick three actions and follow each word from menu to toast to confirmation: one name per thing, or fail. \"My\" and \"your\" for the same owner on one surface = fail. Title Case or ALL CAPS on labels and headings = flag, except small spaced capitals on the group labels of a side bar and on column heads, and on the label of the one main figure when the record picks it in the Label case setting. Search the visible strings for \"!\": ", .val .copyExclamationsGuarded 0 [.num 0], .text " on errors, money, forms and done states, and elsewhere only where the voice card picks an exclamatory voice. A one-clause label, button, caption or cell that ends in \".\" = flag; paragraphs and CJK sentences keep theirs. A joke, a pun or an emoji on payment, delete, permission, error or form copy = fail. The design record holds a voice card: register, person, sentence length, humour, house words and a never-list."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Please provide a phone number\" on one screen, \"Sweet, thanks!\" on the next; a search control branded \"Quick Find\" with placeholder prose instructing the user to type a keyword; \"Archive\" in the menu and \"Moved To Storage!\" in its toast; \"My account\" beside \"Your settings\". \"Payment failed! Oops 🙈.\" on a declined card."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One register held throughout every screen and dialog; the search control says \"Search\" beside a magnifier, no instructional placeholder; \"Archive\" in the menu, \"Archived\" in its toast; \"Changes saved\". \"Payment failed. Card declined: try another card\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-32 (Refactoring UI pp.25–26, formal vs casual \"Verify your identity\" copy-tone pair)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — copy alternates formal↔casual register screen-to-screen with no consistent choice, AND an error dialog blames the user with only a bare OK (\"Invalid input. User must type xyz.\") ", .source "*(source: Refactoring UI #35 p.… + About Face p.647, \"Invalid input\" case)*", .text "."],
      .rung false 2 "2" [.text " — register consistent on ", .num .rung "≥1", .text " axis but still drifting on ", .num .rung "≥2", .text " of the ", .num .rung "4", .text " personality axes (typeface/color/radius/tone); error copy carries only ", .num .rung "1", .text " of the ", .num .rung "3", .text " required elements (no-fault language / scope-impact / actionable path) ", .source "*(Refactoring UI #35; About Face #35)*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "1", .text " register swing remains across ", .num .rung "≥3", .text " sampled screens (onboarding/confirmation/error); error copy carries ", .num .rung "2 of 3", .text " required elements ", .source "*(Refactoring UI p.26; About Face p.647)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .copyRegisterSwings 0 [.num 0], .text " register swings across ", .val .copySampledScreens 0 [.sep "≥", .num 0], .text " sampled screens; every error/alert has ", .val .copyFaultTokens 0 [.num 0], .text " fault-attributing tokens (\"you entered\", \"invalid\", \"you must\") ", .source "*(Refactoring UI — personality coherence, p.26; About Face p.647)*", .text "."],
      .rung false 6 "6" [.text " — + every standard-function control (Search, Cart, Home…) uses the standard word, or every deviation carries a written rationale ", .source "*(Krug — search formula, p.102)*", .text "; one name per thing from menu to toast to confirmation ", .source "*([derived])*", .text "."],
      .rung false 7 "7" [.text " — + all ", .num .rung "3", .text " required error elements present (no-fault language, explicit scope/consequence, ", .num .rung "≥1", .text " actionable step beyond OK) ", .source "*(About Face p.647)*", .text "."],
      .rung false 8 "8" [.text " — + ", .num .rung "0", .text " branded/clever phrasings fail the glance test (a fresh reviewer decodes every label's function on first read) ", .source "*(Krug — glance test, p.51)*", .text "; labels and headings in sentence case (side bar group labels and column heads may be small spaced capitals, and the main figure's label when the record picks it), no exclamation mark on an error, money, a form or a done state, no period after a one-clause label, and no joke on loss ", .source "*([derived])*", .text "."],
      .rung false 9 "9" [.text " — + the chosen register direction plausibly matches the stated brand goal, verified across all ", .num .rung "4", .text " personality axes ", .source "*(Refactoring UI #35, pp.20–26)*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ case: one register held throughout every screen and dialog, search says \"Search\" beside a magnifier with no instructional placeholder, and any unavoidable error offers a genuinely helpful default action inline ", .source "*(Refactoring UI pp.25–26; Krug p.102; About Face p.647)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Refactoring UI (personality coherence) med and Krug (search formula) med form the majority; About Face weights error politeness high where an error dialog is unavoidable, noted."] } ]
  gap := [""]
}

def COPY_5 : Rule := {
  id := .COPY_5
  title := "Identity copy differentiates"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Titles/taglines/section names that would read equally true on a competitor's product are generic filler; identity copy is clear, informative, roughly ", .val .copyTaglineWords 0 [.num 0, .sep "–", .num 1], .text " words, and states a benefit only you can claim. The substitution test covers the main heading, the sub-line and every section heading, each swapped two ways: with a rival's name, and with the same trade in another town `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Krug, p.125. Mechanism — Nielsen's bar, cited by Krug, p.125"],
      .bullet [.text "Krug's anti-pattern: \"Bad taglines sound generic\" (p.125), and mission-statement language like empty claims about world-class solutions (p.124) is explicitly mocked."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Substitution test: paste the tagline onto a direct competitor's site — equally plausible there = fail. Word count in the ", .val .copyTaglineWords 0 [.num 0, .sep "–", .num 1], .text " band; outside ", .val .copyTaglineWordsOuter 0 [.num 0, .sep "–", .num 1], .text " words needs written justification. `[derived]` Run the same test on the main heading, the sub-line under it and every section heading, swapped two ways: a rival's name in place of ours, and the same trade in another town. A line that stays true after either swap is rewritten."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Tagline: \"World-class solutions for the modern enterprise.\" — sits unchanged on literally any competitor's homepage. A café headed \"Coffee made with care\", true of every café."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Tagline: \"Turn meeting notes into tracked action items, automatically.\" — names the specific mechanism and benefit a competitor without it couldn't honestly claim. The café headed \"Roasted on Rue Haute every Tuesday\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — tagline is fully generic/interchangeable with any competitor (\"World-class solutions for the modern enterprise\") — zero differentiation ", .source "*(source: Don't Make Me Think Krug pp.124–125)*", .text "."],
      .rung false 2 "2" [.text " — tagline gestures at the category but names no specific mechanism or benefit; still swappable onto a competitor's page ", .source "*(Krug p.125)*", .text "."],
      .rung false 4 "4" [.text " — tagline names the category and a vague benefit but not the specific mechanism; word count outside the ", .val .copyTaglineWordsOuter 0 [.num 0, .sep "–", .num 1], .text " band with no written justification ", .source "*(Krug p.125)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " substitution test fails — pasted onto a direct competitor's site, the tagline reads implausible there (claims a mechanism/benefit the competitor couldn't honestly state); word count within ", .val .copyTaglineWordsOuter 0 [.num 0, .sep "–", .num 1], .text " words ", .source "*(Krug p.125)*", .text "."],
      .rung false 6 "6" [.text " — + word count lands in the ", .val .copyTaglineWords 0 [.num 0, .sep "–", .num 1], .text " word band ", .source "*(Krug — \"six to eight words\" p.125)*", .text "."],
      .rung false 7 "7" [.text " — + a concrete noun/verb naming the product's actual mechanism appears (not an abstraction like \"solutions\"/\"empower\"/\"world-class\") ", .source "*(Krug p.125)*", .text "."],
      .rung false 8 "8" [.text " — + the tagline states a clear benefit AND the concrete mechanism together, per Nielsen's bar as cited by Krug ", .source "*(Krug p.125, Nielsen citation)*", .text "."],
      .rung false 9 "9" [.text " — + the substitution test fails decisively across every plausible direct competitor, not just the nearest one ", .source "*([derived] — extension of Krug's substitution test, p.125)*", .text ".; the main heading, the sub-line and every section heading pass both swaps ", .source "*([derived])*"],
      .rung false 10 "10" [.text " — matches the ✓ case exactly: \"Turn meeting notes into tracked action items, automatically\" — names the specific mechanism and benefit a competitor without it couldn't honestly claim, ", .val .copyTaglineWords 0 [.num 0, .sep "–", .num 1], .text " words ", .source "*(Krug p.125)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1) — Krug's own weight line: high leverage per-pixel, but a single small element relative to the whole page."] } ]
  gap := [""]
}

def COPY_6 : Rule := {
  id := .COPY_6
  title := "A number only where the order carries information [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A number stands before a label only where the order carries information: steps the user takes in sequence, ranks, versions. Sections, tabs, cards and menu items that have no order carry plain labels; no \"", .num .example "01", .text "\", \"", .num .example "02", .text "\" or \"Step ", .num .example "1", .text "\" by habit."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived — no book states it; feedback from the person who picked the look named it, and two sources entail it:"],
      lines := [
      .bullet [.text "Krug, quoted under ", .ref .COPY_1, .text ", p.62. Mechanism: a number before a label claims an order; where there is none, the number is noise that also states something false."],
      .bullet [.text "Universal Principles, quoted under ", .ref .COPY_1, .text ", p.224. Mechanism: a counter on every heading is one more symbol per heading, read first because it comes first."],
      .bullet [.text "Convergence: numbered headings are a default of generated layouts (", .ref .CRAFT_11, .text "); a reader who looks for the sequence and finds none trusts the next real sequence less."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " For each numbered label run the swap test: would swapping two items break a task or a meaning? No = the numbers go. A zero-padded counter (\"", .num .example "01", .text " Overview\") on navigation, section heads or cards = fail. A real sequence (a setup in ordered steps, a ranking, a version list) keeps its numbers."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A sidebar \"01 Overview · 02 Stock · 03 Changes\"; three unrelated cards titled \"Step 1\", \"Step 2\", \"Step 3\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Overview · Stock · Changes\"; a four-step import keeps \"2 of 4\", because each step needs the one before."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — navigation or section heads across the surface carry counters with no order behind them ", .source "*([derived])*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "≥2", .text " numbered groups on the surface have no order ", .source "*([derived])*", .text "."],
      .rung false 4 "4" [.text " — exactly ", .num .rung "1", .text " numbered group has no order ", .source "*([derived])*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every number before a label marks a real order (a sequence, a rank, a version); none stands by habit ", .source "*([derived])*", .text "."],
      .rung false 6 "6" [.text " — + a real sequence shows where the user stands (\"", .num .example "2 of 4", .text "\"), not a bare number ", .source "*([derived])*", .text "."],
      .rung false 7 "7" [.text " — + no zero-padded counter anywhere on the surface ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + one numbering form per kind of order across the surface (digits for steps on every screen) ", .source "*([derived])*", .text "."],
      .rung false 9 "9" [.text " — + the rule holds in every state and derived view (emails, exports, print) ", .source "*([derived])*", .text "."],
      .rung false 10 "10" [.text " — every number before a label passes the swap test on every screen of the product ", .source "*([derived])*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no numbered label and no ordered sequence)."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1) — derived principle with no direct expert weight line; seeded by ", .ref .COPY_1, .text " (high), and low by this file's convention for a single small element (", .ref .COPY_5, .text ")."] } ]
  gap := [""]
}

def COPY_7 : Rule := {
  id := .COPY_7
  title := "No default phrasing of generated text in visible text [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Visible text says what the thing is and does. It carries none of the default register of generated text: no sales word (delve, seamless, robust, elevate, empower, unlock, leverage, powerful, world-class, cutting-edge, next-generation, game-changing, holistic, streamline, supercharge), no set phrase (a contrast of the form \"it's not X, it's Y\" as a habit; three adjectives in a row; a promise with no object), and no long dash: a middle dot, a colon or a comma does its work. Filler words, virtue words about the product, stock lines, and the shapes and cadence of generated text count too, and a removed tell is never replaced by its substitute `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived — no book states it; feedback from the person who picked the look named it, and three sources entail it:"],
      lines := [
      .bullet [.text "Krug, quoted under ", .ref .COPY_5, .text ": \"Bad taglines sound generic\" (p.125). Mechanism: a sales word reads equally true on any product, so it carries no fact; the test that fails a tagline fails a button, an empty state and a toast the same way."],
      .bullet [.text "Krug, quoted under ", .ref .COPY_5, .text ", p.124. Mechanism: the book mocks the register that generated text falls into when nobody chose the words."],
      .bullet [.text "Krug, quoted under ", .ref .COPY_1, .text ", p.77. Mechanism: sales words and set phrases are the first half to go; removing them changes no fact on the page."],
      .bullet [.text "Convergence: these words, these phrase shapes and the long dash are met on many generated pages; a reader who knows them discounts every sentence near them (", .ref .CRAFT_11, .text ")."],
      .bullet [.text "Outside source for the added words, lines, shapes and cadence: unslop, impeccable and taste-skill. Credit: Damir Sokolovsky, unslop (CC BY 4.0), for the adopted sentences of this rule."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Scan every visible string (labels, buttons, headings, empty states, toasts, the emails the product sends). (", .num .marker "1", .text ") Count the listed sales words: target ", .val .copySalesWords 0 [.num 0], .text "; a claim of quality that survives stands beside its measured fact. (", .num .marker "2", .text ") Count the set phrases: a contrast \"not X, but Y\" used more than once on a surface; three adjectives in a row; a headline that promises with no object (\"Supercharge your workflow\"): target ", .val .copySetPhrases 0 [.num 0], .text ". (", .num .marker "3", .text ") Search the strings for the long dash between words: target ", .val .copyLongDashes 0 [.num 0], .text "; \"Stock · North depot\" or \"Stock: North depot\" in its place. (", .num .marker "4", .text ") Filler and sales words added to the list: magic, revolutionize, AI-powered, underscore, pivotal, tapestry, testament, realm, embark, beacon, multifaceted, paradigm, myriad, plethora, meticulous, intricate, interplay, garner, boasts, load-bearing, data-driven; a literal trade use passes. (", .num .marker "5", .text ") Virtue words about the product: honest, calm, quiet, genuinely, thoughtful, intentional. (", .num .marker "6", .text ") Stock lines: \"in today's fast-paced world\", \"look no further\", \"X made simple\", \"at your fingertips\", \"gone are the days\", \"whether you're\", \"let's dive in\", \"in conclusion\", \"the future of X is here\". (", .num .marker "7", .text ") Shapes: \"serves as\" for \"is\"; a trailing \"-ing\" rider; an answered question (\"The result? Three hours.\"); a dead metaphor (landscape, ecosystem, journey, where X meets Y); \"theater\" as a dismissal; a list of values (quality, community, passion). (", .num .marker "8", .text ") Cadence, each = flag: ", .val .copyRebuttalSections 0 [.num 0], .text " or more sections that end on a short rebuttal; more than ", .val .copyFragmentHeadingsMax 0 [.num 0], .text " heading of two fragments per page; more than ", .val .copyContrastFramesMax 0 [.num 0], .text " contrast frame per surface, its substitutes (\"rather than\", \"instead of\") counted with it; stacked hedges; ", .val .copySameLengthRun 0 [.num 0], .text " sentences in a row of one length; card bodies of one length (the longest under ", .val .copyCardBodySpread 0 [.num 0, .sep "%"], .text " over the shortest). (", .num .marker "9", .text ") A paragraph ends on information; the footer holds facts and the current year. (", .num .marker "10", .text ") Pages built in one round are compared by their first headings: a shared cadence or a shared joke = flag."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A dashboard headed \"Supercharge your stock — powerful, seamless, robust\"; an empty state It's not just a list, it's your command center. \"In today's fast-paced world, our seamless platform\" and \"Not a tool. A partner.\""] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Stock · North depot\"; the empty state reads \"No orders yet. New orders appear here.\" \"Book a court in two taps.\" \"38 clubs in Brussels.\""] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a headline or a primary button carries a sales word or a set phrase, AND long dashes run through the visible text ", .source "*([derived])*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "≥3", .text " visible strings carry a sales word, a set phrase or a long dash ", .source "*([derived])*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "1–2", .text " such strings remain ", .source "*([derived])*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .copySalesWords 0 [.num 0], .text " listed sales words, ", .val .copySetPhrases 0 [.num 0], .text " set phrases and ", .val .copyLongDashes 0 [.num 0], .text " long dashes in the visible text of the view ", .source "*([derived])*", .text "."],
      .rung false 6 "6" [.text " — + the same holds across every screen and state of the surface, its toasts and emails included ", .source "*([derived])*", .text ".; none of the filler words, virtue words, stock lines or shapes of checks (", .num .marker "4", .text ") to (", .num .marker "7", .text ") stands, and no removed tell is replaced by its substitute ", .source "*([derived])*"],
      .rung false 7 "7" [.text " — + every claim of quality that survives stands beside its measured fact ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + no string opens by praising the product or the reader ", .source "*([derived])*", .text ".; the cadence checks (", .num .marker "8", .text ") to (", .num .marker "10", .text ") pass ", .source "*([derived])*"],
      .rung false 9 "9" [.text " — + a second reader who scans the strings alone finds none of the three kinds ", .source "*([derived])*", .text "."],
      .rung false 10 "10" [.text " — every visible string names what the thing is or does in the product's own nouns; none could be pasted unchanged into another product (the substitution test of ", .ref .COPY_5, .text ", passed by body text too) ", .source "*([derived])*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived principle with no direct expert weight line; seeded by ", .ref .COPY_1, .text " (high) and ", .ref .COPY_5, .text " (low)."] } ]
  gap := [""]
}

def COPY_8 : Rule := {
  id := .COPY_8
  title := "A label is a name, never a sentence [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " On an app screen, a label, a status and a heading are names of at most ", .val .copyLabelWordsMax 0 [.num 0], .text " words, with a figure beside the name, never inside a sentence; a screen holds ", .val .copySentenceLabelsMax 0 [.num 0], .text " labels that read as a sentence. Order shows by position, never by numbers in front of headings."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived: no book states it; the person who judged two screens named it on both:"],
      lines := [
      .bullet [.text "On a screen of headings written as clauses: a label that reads as a sentence reads as written by a machine and makes the screen wordy."],
      .bullet [.text "On a staff schedule: a status line written as a sentence breaks the order of importance."],
      .plain [.text "Mechanism: a name is read at a glance and compared with its neighbours; a sentence must be read to its end, and its figure hides in the middle."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " List every label, status, heading and tab of the screen. A short text with a count inside words, or a short line that ends with a full stop, reads as a sentence. More than ", .val .copySentenceLabelsMax 0 [.num 0], .text " = fail. Running text in a body, a help panel or a message is exempt. Measured on ", .num .source "29", .text " graded screens: the sentence check flags ", .num .source "6 of 7", .text " rejected screens and ", .num .source "14 of 22", .text " accepted ones, because durations and amounts read as sentences (for example a count of days late); the rule does not yet separate the grades, and the check needs those forms left out."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A status line on a schedule that says five people are missing, written as a sentence in large type above the table."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Missing 5, as a name and a figure in the bar above the table, in the size of the other labels."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " three or more labels on the screen read as sentences."],
      .rung false 3 "3" [.text " one or two labels read as sentences."],
      .rung false 5 "5 — THRESHOLD:" [.text " no label reads as a sentence; each is a name with its figure beside it."],
      .rung false 8 "8" [.text " + no heading carries a number in front of it, and no line of explanation sits under a heading."],
      .rung false 10 "10 — ✓" [.text " + every label holds at most three words, and the same thing has the same name on every screen."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): the person who judges the screens rejected it twice, and it marks a screen as machine-made at first sight."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "copy-and-language.md"
  blocks := [prose1, .rule COPY_1, .rule COPY_2, .rule COPY_3, .rule COPY_4, .rule COPY_5, .rule COPY_6, .rule COPY_7, .rule COPY_8] }

end DesignRules.Lib.CopyAndLanguage
