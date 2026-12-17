import DesignRules.Basic

/-! The rule file `empty-states-and-onboarding.md` as source. -/

namespace DesignRules.Lib.EmptyStatesAndOnboarding
open DesignRules

def prose1 : Block := .prose [
  [.text "# Empty States & Onboarding"],
  [],
  [.text "Pillars: 1, 3."],
  [],
  [.text "---"],
  []
]

def EMPTY_1 : Rule := {
  id := .EMPTY_1
  title := "The zero state is a first impression, designed with equal care"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A bare \"no items\" message on a feature the user just entered is a dead end; the empty state gets an icon/illustration, encouraging copy, and one prominent CTA driving the very next action — and content-dependent chrome is hidden until content exists (", .ref .TABLE_6, .text "). An empty state is one of five kinds `[derived]`: first use, cleared by the user, no results, no permission, error. It says which kind it is and gives the ONE next action that fits the kind (create the first item; nothing to do; change or clear the search; ask for access; retry). A first-use view with no data never reads as good news: it shows the setup step, never an all-clear."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.236 The failure scene is drawn concretely: after spending long on realistic sample data, an excited user opens the new item in the nav only to see a bare \"No contacts found.\" (pp.234–235) On dead supporting UI, p.236 Mechanism: the zero state is the moment of maximum motivation and minimum content — designing it as an afterthought converts an excited first click into a letdown, while dead filter/sort/search controls advertise actions that cannot do anything yet."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Render every list/table/dashboard view with zero data and inspect what appears. Fail = a bare text string (\"No X found\") with no icon/illustration and no CTA button, OR a fully-rendered filter bar / sort control / search input still visible above the empty body (dead chrome with nothing to act on). Pass = an icon or illustration + encouraging copy + one prominent CTA to create the first item, with all content-dependent controls (filter/sort/search tabs) hidden until content exists. `[derived]` Name the kind of each empty view (first use, cleared, no results, no permission, error): the copy says which it is, and its one action fits the kind; \"No data\" with no kind and no action = fail; a create button on a no-permission state = fail; a search with no hits keeps its search field. Render a new account with no data: any \"all good\" wording or a green state = fail. Only a view the person cleared may say there is nothing to do. An error empty state names its failure class (", .ref .ERR_3, .text "), and a failed fetch is said once for the screen, never one empty state per card. While the first load runs, the empty state never shows (expo/skills, MIT)."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A messaging app's new \"Contacts\" feature, when empty, shows only a centered grey \"No contacts found.\" text string — no icon, no button, no next step; a discount-codes admin panel, when empty, still renders its full \"All / Active / Scheduled / Expired\" filter tab bar and a search box above the blank body; a search with no hits shows the first-use picture and \"Create your first invoice\". \"Nothing urgent today\" on a new account that has connected nothing."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The empty Contacts screen shows a friendly illustration, the line \"Add a new contact and start messaging,\" and a prominent \"+ Add contact\" button; the empty discounts panel hides tabs and search entirely, showing a large \"Create a discount code\" headline, supporting copy, and a single prominent CTA; the search with no hits reads \"No invoice matches 'north'\" with the one action \"Clear search\". The new account reads \"Connect your bank to see payments\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-10 (pp.234–236: bare vs illustrated-CTA \"Contacts\" pair; dead-filter-chrome vs hidden-chrome discounts panel)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a zero-data view shows a bare text string (\"No X found\") with no icon/illustration and no CTA ", .source "*(source: Refactoring UI p.234–236, principle 32)*", .text "."],
      .rung false 2 "2" [.text " — a bare string, but at least a link-styled/generic CTA now exists (\"Learn more\") ", .source "*(RU p.236)*", .text "."],
      .rung false 3 "3" [.text " — an icon or illustration exists, or a CTA exists, but not both; dead filter/search/sort chrome still renders above the empty body ", .source "*(RU p.236, principle 32)*", .text "."],
      .rung false 4 "4" [.text " — icon/illustration AND a CTA both present, but the CTA is generic (\"Learn more\") rather than naming the first-item action ", .source "*(RU p.236)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " icon/illustration + encouraging copy + a CTA naming the create-first-item action are all present — objective-test met — but content-dependent chrome (filter/sort/search/tabs) is still shown despite nothing to filter/sort/search ", .source "*(RU p.236, principle 32)*", .text "."],
      .rung false 6 "6" [.text " — as ", .num .marker "5", .text ", AND the CTA is the single most visually prominent control in the view (largest filled/primary-styled element), but dead chrome is still visible ", .source "*(RU p.236)*", .text "."],
      .rung false 8 "8" [.text " — full pass on one view: illustration + copy + prominent, correctly-labeled CTA, AND all content-dependent chrome hidden until content exists ", .source "*(RU p.236, ✓ Contacts/discounts examples)*", .text "."],
      .rung false 9 "9" [.text " — the full pass (rung ", .num .marker "8", .text ") holds across every empty-capable list/table/dashboard view on the surface, not just one ", .source "*(RU p.234–236, principle 32 — \"first interaction with a new product or feature\")*", .text "; each empty view says its kind (first use, cleared, no results, no permission, error) and offers the one action that fits it ", .source "*([derived])*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ examples exactly across every view: illustration + exact next-action copy + single prominent CTA, chrome fully hidden, with zero views regressing to a bare string ", .source "*(RU p.234–236, ✓ Contacts + discounts pair)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Refactoring UI: high-value first-impression moment, but scoped to views that can be empty, not universal."] } ]
  gap := [""]
}

def EMPTY_2 : Rule := {
  id := .EMPTY_2
  title := "Users act first, read never: help lives in the flow"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Nobody reads instructions before acting; guidance is embedded in context — sensible empty states, inline hints, tooltips at the point of need — never relegated to external docs or a one-shot tutorial that can't be re-found. Onboarding can be skipped at every step and found again, and a hint the person dismissed stays dismissed."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Laws of UX (Paradox of the Active User), p.115, quoting Carroll & Rosson 1987, IBM User Interface Institute Mechanism, p.115. Krug (instructions must die), p.78 Krug's novel-gesture case (Clear app): after a ten-screen tour plus tutorial, first-time users asked to create a list with three items, and none managed it (pp.193–195) Mechanism: a one-shot tour is memory-bound guidance for users who act, not read — without a persistent affordance and re-openable help, the interaction vocabulary is unrecoverable under real task pressure."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") For each nontrivial control/feature: in-context guidance (tooltip, inline hint, contextual empty-state copy) is reachable WITHOUT navigating away from the current screen — hovering/focusing the control or viewing its empty state surfaces guidance inline, zero navigation. (", .num .marker "2", .text ") Remove all instructional/helper text: if a first-time user can still operate the control via labeling, placeholder convention, or affordance alone, the instruction was excise; anything surviving is ", .val .emptyInstructionSentencesMax 0 [.sep "≤", .num 0], .text " short sentence. (", .num .marker "3", .text ") Novel-interaction features: a persistent visible affordance for the primary task AND a way to re-open the tutorial/help exist; give a first-time user the stated onboarding exactly once, then assign the most common primary task with zero further help — a team that cannot state the measured first-attempt success rate is presumptively failing. (", .num .marker "4", .text ") A tour, when one exists, has ", .val .emptyTourSteps 0 [.num 0, .sep " to ", .num 1, .sep " steps"], .text ", a skip on each step and a replay in the help menu. Its welcome step says in one short sentence what the product does and how long setup takes (", .ref .COPY_1, .text "). (", .num .marker "5", .text ") Dismiss a hint, reload and switch account: the hint stays gone for that person only."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A complex filter-builder has no inline hint — its only explanation lives on a Help Center page three clicks away; a note-taking app's only way to create a folder is a two-finger swipe shown once in an onboarding animation, with no persistent icon and no way to re-open the tutorial. A tour of twelve steps with no skip; a dismissed hint that returns on every reload."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The filter-builder shows a first-hover tooltip explaining its syntax and one example filter directly in its empty state; the gesture survives as a power-user shortcut beside a persistent visible \"+\" button, and a \"?\" icon reopens the tour at any time. A four-step tour with \"Skip\" on each step and \"Replay tour\" in Help."] },
    { kind := .crop, label := "Crop.",
      head := [.text " KR-08."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a nontrivial/complex control has no inline hint at all; its only explanation lives on a separate help page reached via multiple clicks ", .source "*(source: Laws of UX — Paradox of the Active User p.115; Krug \"Instructions must die\" p.78)*", .text ". If a novel gesture is ALSO the only path to a core action with no persistent control and no re-openable tutorial, score ", .num .marker "0", .text " regardless of other rungs ", .source "*(Krug pp.193–195, Clear-app Catch-22)*", .text "."],
      .rung false 2 "2" [.text " — inline guidance exists for some entry points only, or requires an explicit \"?\" click rather than hover/focus/empty-state ", .source "*(Laws of UX p.115)*", .text "; a required instruction is still full-paragraph-length ", .source "*(Krug p.78)*", .text "."],
      .rung false 4 "4" [.text " — in-context guidance (tooltip/inline hint/empty-state copy) is reachable for every nontrivial control WITHOUT navigating away — zero-navigation met — but any surviving instruction is still multi-sentence ", .source "*(Laws of UX p.115; Krug p.78)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " zero-navigation guidance covers every nontrivial control, AND any surviving instructional text is ", .val .emptyInstructionSentencesMax 0 [.sep "≤", .num 0], .text " short sentence, control mostly self-evident without it ", .source "*(Laws of UX p.115; Krug p.78, \"instruction ≤1 sentence\" band)*", .text ". Every tour step offers a skip, and a dismissed hint stays dismissed."],
      .rung false 6 "6" [.text " — as ", .num .marker "5", .text ", AND a novel gesture (if any) has at least a re-openable tutorial, even without a persistent conventional control ", .source "*(Laws of UX — Learnability collapses #25 p.pp.193-195 band 3)*", .text "."],
      .rung false 7 "7" [.text " — as ", .num .marker "5", .text ", AND ", .val .emptyGuidanceExamplesMin 0 [.sep "≥", .num 0], .text " guidance instance includes a concrete working example (not just abstract description) ", .source "*(Laws of UX p.115, \"7-8\" band)*", .text "."],
      .rung false 8 "8" [.text " — no instructional text remains anywhere beyond one-word microcopy (e.g. placeholder \"Search\"); affordance/labeling/convention alone suffice ", .source "*(Krug p.78, \"7–8\" band)*", .text "; AND, if a novel gesture is used for a core action, a persistent visible conventional control now exists alongside it ", .source "*(Laws of UX — Learnability collapse, \"novel gesture + persistent button\" pass)*", .text "."],
      .rung false 9 "9" [.text " — as ", .num .marker "8", .text ", AND the flow's first-attempt success is verified: a first-time user given the stated onboarding exactly once completes the most common primary task unaided, OR re-opens help at most once ", .source "*(Laws of UX #25 band 7-8; rule's stated onboarding-once test)*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ filter-builder case exactly: zero instructional text anywhere, a working example live in the UI, gesture (if any) is a pure optional shortcut beside a persistent \"+\"-style control and a re-openable \"?\" tutorial, and a measured first-attempt success rate is stated and passing ", .source "*(Laws of UX p.115 band 9-10; Krug p.78 band 9-10; Laws of UX #25 band 9-10)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — majority: Krug \"instructions must die\" high, Krug learnability-collapse high (when novel interactions present); Laws of UX rates the active-user paradox medium (noted disagreement)."] } ]
  gap := [""]
}

def EMPTY_3 : Rule := {
  id := .EMPTY_3
  title := "Give complexity a familiar way in (Rosetta Stone)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Introduce novel/complex surfaces through a key of already-understood elements — an unmistakably familiar example/template first — revealing complexity in stages where each solved stage scaffolds the next."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Universal Principles (Rosetta Stone), p.206 The two-step method is given directly, p.206 Mechanism: crossword-puzzle logic — each solved stage supplies the vocabulary the next stage needs, so a first-time user always has a familiar referent to decode the unfamiliar against."] },
    { kind := .test, label := "Objective test.",
      head := [.text " For an onboarding flow or complex-form introduction: (", .num .marker "1", .text ") the first step contains an unambiguously familiar anchor for the target audience (a recognizable icon, a known concept, a pre-filled recognizable template, a solved example) BEFORE any abstract/unfamiliar step; (", .num .marker "2", .text ") complexity is revealed in stages where each solved stage scaffolds the next — stage-removal test: delete stage ", .num .marker "1", .text " and check whether stage ", .num .marker "2", .text " becomes unsolvable/confusing without it (yes = the scaffold was real, pass); (", .num .marker "3", .text ") a flow opening directly on its most abstract step = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A complex configuration wizard opens directly on its most abstract, unfamiliar step (\"define your data schema\") with no prior familiar anchor for a first-time user to orient from."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The wizard opens on a fully pre-filled, familiar \"Customer list\" template the user can inspect and modify; that familiar example becomes the key that scaffolds the abstract schema step that follows."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (concept spread; book anchor: p.207 Pioneer plaque + Rosetta Disk)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — the flow opens directly on its most abstract/unfamiliar step, with no familiar anchor anywhere in the flow ", .source "*(source: Universal Principles — Rosetta Stone p.206–207, band 0)*", .text "."],
      .rung false 2 "2" [.text " — a familiar anchor exists somewhere in the flow, but the first step is already abstract/unfamiliar (anchor mis-sequenced) ", .source "*(UP p.206, band 3)*", .text "."],
      .rung false 3 "3" [.text " — the anchor is now first, but it is buried or unlabeled — a first-time user cannot tell it is the thing to decode against ", .source "*(UP p.206, \"key must be identifiable\" requirement + band 3)*", .text "."],
      .rung false 4 "4" [.text " — the full complexity lands on one screen at once even though a familiar anchor opens it (no staged reveal yet) ", .source "*(UP p.206, \"revealed in stages\" requirement unmet)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " the flow opens with an unambiguously familiar, explicitly-labeled anchor (a recognizable example/template, inspectable/modifiable) before any abstract step, AND complexity is revealed across sequential stages ", .source "*(UP p.206, band 5–6)*", .text "."],
      .rung false 6 "6" [.text " — as ", .num .marker "5", .text ", AND at least the first stage-to-stage transition passes the removal test — deleting stage ", .num .marker "1", .text " makes stage ", .num .marker "2", .text " meaningfully harder ", .source "*(UP p.206, stage-removal test)*", .text "."],
      .rung false 8 "8" [.text " — every later stage, not just the first, becomes unsolvable/confusing when its predecessor is hypothetically removed — the full scaffold chain verified ", .source "*(UP p.206, band 7–8, \"verified by literally removing the first stage\")*", .text "."],
      .rung false 10 "10" [.text " — matches the book's crossword-puzzle-logic standard exactly: a fully scaffolded, stage-by-stage reveal where every solved layer is indispensable to the next, anchor unmistakably familiar and explicitly presented as the key ", .source "*(UP p.206–207, band 9–10)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Universal Principles rates Rosetta Stone medium."] } ]
  gap := [""]
}

def EMPTY_4 : Rule := {
  id := .EMPTY_4
  title := "Flows borrow story structure"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Guided flows carry six elements: setting (orient up front), characters (name the actors/roles), plot (visible cause-effect between steps), invisibility (chrome recedes), mood (one deliberate tone), movement (no dead stalls) — elements are rarely subtractable without damage."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Universal Principles (Storytelling), p.230 Two elements defined, p.230 Mechanism: the six elements are load-bearing, not decorative — the book's worked example annotates the Civil Rights Memorial against all six (p.231), and any missing element is a felt detriment, which is why the audit runs element-by-element rather than by overall impression."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Audit a wizard/onboarding flow against all six, per the book's worked example: Setting — does the flow establish context up front? Characters — are the actors/roles named? Plot — is each step's \"because\" visible (cause-effect sequence, not just a list — \"now that we know X, let's set Y\")? Invisibility — does the chrome recede, or does it visually compete with content? Mood — one deliberate, consistent tone? Movement — continuous transitions, no dead stalls or loading voids? Each absent element is a documented gap."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " An eight-step onboarding wizard of disconnected forms: no sense of why each step follows the last (no plot), no acknowledgment of who is involved (no characters), and progress bars/borders that visually compete with the content (no invisibility)."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The same eight steps re-framed with a visible thread — Step 3 of 8: now that we know your team size, let's set up permissions for them (explicit plot causality) — chrome receded to a minimal progress indicator, and continuous motion between steps instead of jarring reloads."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-22."] },
    { kind := .score, label := "Score (0–10).",
      head := [.text " Run the ", .val .emptyStoryElements 0 [.num 0], .text "-element story audit (setting/characters/plot/invisibility/mood/movement) on the flow; count elements identifiably present, per rung's added qualifier."],
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "0–1", .text " of the ", .val .emptyStoryElements 0 [.num 0], .text " elements present: no causal plot (disconnected steps), no named characters/roles, chrome visually competes with content ", .source "*(source: Universal Principles — Storytelling p.230–231, band 0)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "2", .text " of ", .val .emptyStoryElements 0 [.num 0], .text " elements present, others clearly absent or weak ", .source "*(UP p.230, band 3, low end)*", .text "."],
      .rung false 3 "3" [.text " — ", .num .rung "3", .text " of ", .val .emptyStoryElements 0 [.num 0], .text " elements present, others clearly absent or weak ", .source "*(UP p.230, band 3)*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "4", .text " of ", .val .emptyStoryElements 0 [.num 0], .text " elements present, but at least one of the two omissions is plot or invisibility (the elements the rule treats as load-bearing: visible cause-effect, chrome recession) ", .source "*([derived] — UP p.230 band 5–6 floor + rule's own emphasis on plot/invisibility as annotated in the book's worked example)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " at least ", .val .emptyStoryElementsPass 0 [.num 0], .text " of the ", .val .emptyStoryElements 0 [.num 0], .text " elements are identifiably present in the flow ", .source "*(UP p.230, band 5–6)*", .text "."],
      .rung false 6 "6" [.text " — ", .num .rung "5", .text " of ", .val .emptyStoryElements 0 [.num 0], .text " elements present, but the still-missing element is not yet remedied ", .source "*(UP p.230, band 7–8 floor)*", .text "."],
      .rung false 8 "8" [.text " — ", .num .rung "5", .text " of ", .val .emptyStoryElements 0 [.num 0], .text " elements present, AND the flow's chrome genuinely recedes with progress feeling continuous — no dead stalls ", .source "*(UP p.230, band 7–8)*", .text "."],
      .rung false 9 "9" [.text " — all ", .val .emptyStoryElements 0 [.num 0], .text " elements present, but at least one is only weakly/inconsistently expressed across steps (e.g. mood held in copy but not visuals) ", .source "*([derived] — UP p.230 band 9–10 requires independent verifiability of each element, treated as the gate between 8 and 10)*", .text "."],
      .rung false 10 "10" [.text " — all ", .val .emptyStoryElements 0 [.num 0], .text " elements present and each independently verifiable in the flow, matching the book's own Civil-Rights-Memorial standard ", .source "*(UP p.230–231, band 9–10)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1) — Universal Principles rates Storytelling low."] } ]
  gap := [""]
}

def EMPTY_5 : Rule := {
  id := .EMPTY_5
  title := "A right is asked for at the moment of need"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The question of the system for the camera, the place, the contacts or notices comes only after an act that needs it, and after one sentence that says what the person gains. A no leaves a way that works."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "expo/skills (MIT): a screen of the app explains first, and the question never comes by itself at the start."],
      .bullet [.text "Mechanism: the system asks once. A no given at the start, before the person knows the product, is hard to turn back."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Start the product as a new person: no question of the system appears before the first act that needs it. At that act, one sentence says what it is for. Answer no: the task still has a way, such as typing the address by hand, and the way to change the answer is shown there."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Three questions of the system before the first screen."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Scan a receipt\" is pressed; one sentence; then the question for the camera; after a no, \"Add a photo\" still works."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the system asks at the start, with no reason given `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " each question follows the act that needs it and one sentence of reason `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the product works without the right, and says what it would add `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): on phones, and for notices in a browser."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "empty-states-and-onboarding.md"
  blocks := [prose1, .rule EMPTY_1, .rule EMPTY_2, .rule EMPTY_3, .rule EMPTY_4, .rule EMPTY_5] }

end DesignRules.Lib.EmptyStatesAndOnboarding
