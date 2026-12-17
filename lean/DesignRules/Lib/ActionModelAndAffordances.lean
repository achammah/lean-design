import DesignRules.Basic

/-! The rule file `action-model-and-affordances.md` as source. -/

namespace DesignRules.Lib.ActionModelAndAffordances
open DesignRules

def prose1 : Block := .prose [
  [.text "# Action Model & Affordances"],
  [],
  [.text "What looks interactive, what each control promises, how actions are ranked and reached. Covers view-vs-edit, context menus, primary/secondary, honest affordances. Pillars: 2, 3, 4."],
  [],
  [.text "---"],
  []
]

def AFFORD_1 : Rule := {
  id := .AFFORD_1
  title := "Mental-model alignment: match what users learned everywhere else"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Users transfer expectations from every other product onto yours; deviate from convention only with a stated reason, stage large changes with opt-in/preview/revert, and keep even novel designs recognizable as their category."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Laws of UX* (Jakob's Law), p.1 Mechanism: familiarity lets people apply an existing mental model — \"what we think we know about a system\" (p.3) — so zero effort goes to re-learning structure. Paired evidence: Snapchat's untested 2018 redesign cost it ad views, revenue and users (p.4), while YouTube's 2017 redesign of similar magnitude let users preview the new design, give feedback and revert to the old one (p.5) — same change size, no backlash, because the transition was staged."],
      .bullet [.text "*Universal Principles* (Mental Model), p.154 Mechanism: the ABS-brakes case — despite measurable benefits in controlled tests, antilock brakes did not cut real-world accidents (p.155) because drivers kept the old pump-the-brakes reflex. (MAYA), p.162 — novelty wins only inside a recognizable category envelope for non-expert audiences."],
      .bullet [.text "*Don't Make Me Think*, p.51 — a replacement must be self-evident with no learning curve, or add value worth the curve (p.47, 51). Search specifically must look like search, p.102 — no clever relabeling, no premature scope options."],
      .bullet [.text "*About Face*, p.430 and \"Consistency doesn't imply rigidity.\" (p.431) — diverge in the spirit, not the letter, of the established pattern."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " For any new/changed pattern: (a) does a platform convention or top-", .val .affordTopCompetitors 0 [.num 0], .text "-by-traffic competitor already use this pattern in this location — yes/no; (b) if no, a written rationale exists (not \"we like it\"); (c) a structural redesign of an existing product ships with an opt-in/preview/revert path for ", .val .affordStagedReleaseCycles 0 [.sep "≥", .num 0], .text " release cycle. Any (a)+(b) double-no, or (c)-no on a structural change, fails. Pre-ship prediction test for model-violating behaviors: ask users to predict what the control will do BEFORE using it — most users predicting the OLD behavior = revert or add explicit onboarding/signifiers (UP p.", .num .source "155", .text "). (d) Where the platform supplies the menu, sheet, tab bar, header or navigator, the product uses the real one; rebuilding such chrome in script = flag unless a written rationale names what the native one cannot do. (e) A pattern carried to another platform is translated, never transplanted: a tab bar becomes a navigation bar, rail or drawer; an action sheet becomes a bottom sheet or dialog; an edge-swipe back becomes the predictive back of the target."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Settings search moved to a floating bottom-right icon with no rationale, shipped to 100% in one release; swipe-left silently remapped from delete to archive — trained users silently archive mail they meant to delete."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Search stays in the top bar; the variant ships as an opt-in beta first; the remap either keeps the trained gesture or signposts the new mapping with a distinct color/icon during the gesture itself."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-01, UP-13, UP-24."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " double-no pattern mismatches (no convention/competitor match, no rationale) AND a structural redesign shipped to ", .num .rung "100%", .text " with no opt-in/preview/revert ", .source "*(source: Laws of UX — Jakob's Law p.1,4 Snapchat case; About Face p.430)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " double-no pattern with no rationale; redesigns, if any, still shipped with no staged path ", .source "*(DMMT p.51)*", .text "."],
      .rung false 4 "4" [.text " — no double-no patterns remain, but a structural redesign (if present) ships with no staged disclosure at all ", .source "*(LU p.4-5 contrast case)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every new/changed pattern either matches a platform convention/top-", .val .affordTopCompetitors 0 [.num 0], .text " competitor in that location, or carries a written specific rationale ", .source "*(DMMT p.51; About Face p.430)*", .text ". A menu, sheet, tab bar or navigator that the platform supplies is the platform's own, or carries a written rationale ", .source "*(source: expo/skills, vercel-labs/agent-skills, pbakaus/impeccable)*", .text "."],
      .rung false 6 "6" [.text " — + any structural redesign discloses the departure somewhere (release note, settings), even if only away from point of use ", .source "*(LU p.5 YouTube case, partial)*", .text "."],
      .rung false 7 "7" [.text " — + structural redesigns ship with an opt-in/preview/revert path for ", .val .affordStagedReleaseCycles 0 [.sep "≥", .num 0], .text " release cycle ", .source "*(LU p.4-5, YouTube vs Snapchat)*", .text "."],
      .rung false 8 "8" [.text " — + trained-gesture/behavior remaps are signposted during the gesture itself (distinct color/icon/label) rather than only in a settings note ", .source "*(UP — Mental Model p.155 mechanism)*", .text "."],
      .rung false 9 "9" [.text " — + core controls (search/cart/nav/home) render in fully canonical, recognizable form ", .source "*(DMMT p.102)*", .text "."],
      .rung false 10 "10" [.text " — + a pre-ship prediction test on any model-violating behavior shows users correctly predicting the new behavior before use ", .source "*(UP — ABS-brakes p.155; DMMT p.47,51)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — LU (Snapchat retention evidence) and UP (Mental Model) both rate high; DMMT rates conventions med (justified exceptions allowed), UP MAYA med — majority high, disagreement noted."] } ]
  gap := [""]
}

def AFFORD_2 : Rule := {
  id := .AFFORD_2
  title := "Clickable must look clickable; the affordance is honest both ways"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Every interactive element carries a visible non-hover signal of interactivity (shape, fill, color, elevation), AND every element that looks interactive must actually respond — a false affordance is a broken contract in either direction."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Don't Make Me Think*, p.59 Mechanism: scanning users hunt for click cues, and hover cannot carry them — cursor-hover does not exist on touch screens, which have no cursor (p.59 fn.2)."],
      .bullet [.text "*About Face*, p.314 Underlying definition via Norman: affordance is what a thing visibly offers for use (p.312) — flattening trends remove the virtual cues and cost ease of use (p.313)."],
      .bullet [.text "*Universal Principles* (Mimicry), p.156 Mechanism: a mismatched mimic (a folder that doesn't contain, a checkbox that acts like a button) breaks the implication its own surface made (pp.156–157)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Two-direction census: (a) list everything interactive — each carries ", .val .affordNonHoverDifferentiators 0 [.sep "≥", .num 0], .text " non-hover visual differentiator from inert text/decoration (border, fill, consistent link color+underline, button shape, elevation); a text action inside running text takes an underline `[derived]`; `elementFromPoint` at the visual target's centre returns the actual interactive control, not a decorative sibling. (b) List everything that LOOKS interactive (button/chip/pill/card styling, mimicked object icons) — each responds to click/tap and its behavior matches what the surface implies (a folder icon opens/contains); styled-but-inert or surface-mismatched elements are findings; the soft label of a state that ", .ref .COLOR_6, .text " allows on a line to act on is a state mark, not control styling, as long as it does not take the look of the app's buttons (", .ref .AFFORD_3, .text ") `[derived]`. Zero tolerance in either direction."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"View report\" as plain body text identical to the paragraph around it; header status pills with borders and fills that invite clicks but do nothing; a folder icon that fires a flat \"share\" action."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Actions carry the app's one clickable grammar (fill/border/link treatment); inert status renders as flat text, or on a line to act on as the soft label of its state; the folder icon opens its contents and a differently-shaped icon carries \"share\" — nothing lies in either direction."] },
    { kind := .crop, label := "Crop.",
      head := [.text " KR-02, AF-12."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " interactive elements with zero non-hover visual differentiator from inert text, AND ", .num .rung "≥2", .text " styled-but-inert (clickable-looking, does nothing) elements ", .source "*(source: DMMT p.59; About Face p.314)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " miss in EITHER census (an interactive element with no differentiator, or a styled-but-inert element) ", .source "*(DMMT p.59; About Face p.314)*", .text "."],
      .rung false 4 "4" [.text " — both censuses clean at the surface level, but ", .num .rung "≥1", .text " mimicry mismatch exists (icon whose surface implies a behavior it doesn't perform) ", .source "*(UP — Mimicry p.156-157)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every interactive element carries ", .val .affordNonHoverDifferentiators 0 [.sep "≥", .num 0], .text " non-hover visual differentiator (border/fill/color+underline/shape/elevation) from inert text/decoration, AND zero styled-but-inert elements exist ", .source "*(DMMT p.59; About Face p.314)*", .text "."],
      .rung false 6 "6" [.text " — + `elementFromPoint` at each visual target's centre returns the actual interactive control for all but ", .num .rung "≤1", .text " element (", .num .rung "1", .text " decorative-sibling hit tolerated) ", .source "*(About Face p.312, actual-vs-perceived properties)*", .text "."],
      .rung false 7 "7" [.text " — + `elementFromPoint` hit-target integrity holds for every element, zero decorative-sibling hits ", .source "*(About Face p.312)*", .text "."],
      .rung false 8 "8" [.text " — + every mimicked-object icon's behavior matches what its surface implies (folder opens/contains, trash deletes) ", .source "*(UP — Mimicry p.156-157)*", .text "."],
      .rung false 9 "9" [.text " — + the differentiator used is consistent product-wide (one clickable grammar: e.g. always fill+border, never ad hoc per screen) ", .source "*(About Face p.313, flattening-trend critique)*", .text "."],
      .rung false 10 "10" [.text " — + touch-only surfaces pass every check above without relying on any hover-only cue (fully non-hover-dependent affordance system) ", .source "*(DMMT p.59 fn.2)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — DMMT #6 high (\"one of the book's three central mechanisms\"), AF #21 high (base discoverability gate); UP Mimicry med."] } ]
  gap := [""]
}

def AFFORD_3 : Rule := {
  id := .AFFORD_3
  title := "Element classes must be visually distinct"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Buttons, headings, links, inputs, disabled items, and inert text must not share near-identical styling; each class differs from every other on ", .val .affordStyleDimensionsDiffer 0 [.sep "≥", .num 0], .text " dimension."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Don't Make Me Think*, p.187 And on the flat-design tradeoff that produces the failure, p.188 Mechanism: the borders/bevels/fills ARE information — the book's \"I'M A HEADING / I'M A BUTTON / I'M NOT\" ambiguity demo (pp.186–188) shows heading, button, and plain text collapsing into one indistinguishable grey when the cues are stripped."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Enumerate the control classes present on the screen (button / heading / link / input / disabled / plain text). For each pair of classes, verify ", .val .affordStyleDimensionsDiffer 0 [.sep "≥", .num 0], .text " styling dimension (fill, border, shadow, color, weight, opacity, underline) differs; two classes visually identical at rest = stripped affordance, fail. Script proxy: compare computed style tuples {background, border, font-weight, text-decoration, opacity} across class exemplars — identical tuples across different classes = flag. A disabled control sits at about ", .val .affordDisabledOpacity 0 [.num 0], .text " percent of its strength `[derived]` and never looks as if it could be clicked; many disabled controls on one screen are a fault of the design = flag."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Buttons, section headings, and disabled controls all render as plain grey text after a flat redesign — no border, fill, or weight difference among three different classes."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Buttons filled+rounded; headings bold+larger; disabled at reduced opacity — three classes, three distinct treatments, distinguishable at a glance."] },
    { kind := .crop, label := "Crop.",
      head := [.text " KR-03."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " pairs of control classes render with identical computed-style tuples {background, border, font-weight, text-decoration, opacity} — the \"I'M A HEADING / I'M A BUTTON / I'M NOT\" collapse ", .source "*(source: DMMT p.186-188)*", .text "."],
      .rung false 3 "3" [.text " — exactly ", .num .rung "1", .text " pair identical ", .source "*(DMMT p.187-188)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every pair of control classes present (button/heading/link/input/disabled/plain text) differs on ", .val .affordStyleDimensionsDiffer 0 [.sep "≥", .num 0], .text " styling dimension ", .source "*(DMMT p.187)*", .text "."],
      .rung false 6 "6" [.text " — every pair differs, but ", .num .rung "≥1", .text " pair only on a single dimension (thin margin of distinction) ", .source "*(DMMT p.188)*", .text "."],
      .rung false 8 "8" [.text " — every class pair differs on ", .val .affordStyleDimensionsDifferTarget 0 [.sep "≥", .num 0], .text " styling dimensions ", .source "*(DMMT p.187-188)*", .text "."],
      .rung false 9 "9" [.text " — + few controls are disabled at once: a screen that holds many disabled controls is redesigned ", .source "*([derived])*", .text "."],
      .rung false 10 "10" [.text " — + disabled controls are distinguishable from active ones at a glance in a grayscale screenshot (clear opacity/fill delta, no color dependency) ", .source "*(DMMT p.188)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — DMMT #7 high (\"directly gates whether clickability is even possible\")."] } ]
  gap := [""]
}

def AFFORD_4 : Rule := {
  id := .AFFORD_4
  title := "Every control has two duties: enable action AND show current state"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A first-time viewer must read any control's CURRENT setting from its rendering alone — not just what clicking would do."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face*: state-switching controls must also show their current state (p.596) Mechanism: a control that only advertises its click-result forces trial interaction to discover state — the book extends the duty to \"switches, checkboxes, radio groups, and any indicator\" (p.596), with the standard iOS/Android switch (distinct on/off renderings, Fig. 21-9, p.598) as the passing form."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Fresh screenshot of the control at rest, never interacted with: a reviewer must state its current value/status from that single frame. Failure = any control whose state is only learnable by operating it. Run per control class (toggles, checkboxes, segmented controls, mode buttons) across the screen; every miss is a finding."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A \"Notifications\" bell button with no on/off distinction — you tap to find out whether notifications were enabled."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A switch with unambiguous states (filled + thumb-right = on; grey + thumb-left = off), instantly legible without interaction."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-02."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " stateful controls whose current value is unreadable from a single at-rest screenshot (state only learnable by operating them) ", .source "*(source: About Face p.596)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " such control ", .source "*(About Face p.596)*", .text "."],
      .rung false 4 "4" [.text " — every control's state is readable at rest, but on ", .num .rung "≥1", .text " control the two states differ on only a subtle single channel (e.g. faint color shift, no position change) ", .source "*(About Face p.598, Fig.21-9 contrast)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " from a single at-rest screenshot, a fresh reviewer states the current value of every stateful control (toggle, checkbox, segmented control, mode button) ", .source "*(About Face p.596)*", .text "."],
      .rung false 7 "7" [.text " — + every control's states differ on ", .val .affordStateChannelsTarget 0 [.sep "≥", .num 0], .text " visual channels (e.g. fill color + thumb position, matching the standard iOS/Android switch) ", .source "*(About Face p.598)*", .text "."],
      .rung false 8 "8" [.text " — + in a region with ", .num .rung "≥3", .text " sibling stateful controls, mixed states are individually readable only by comparing rows ", .source "*(About Face p.596, \"any indicator\")*", .text "."],
      .rung false 10 "10" [.text " — + in a region with ", .num .rung "≥3", .text " sibling stateful controls, mixed states are individually readable without row-to-row comparison (or fewer than ", .num .rung "3", .text " siblings exist) ", .source "*(About Face p.596)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — AF #25 high (universal control-legibility gate)."] } ]
  gap := [""]
}

def AFFORD_5 : Rule := {
  id := .AFFORD_5
  title := "State-switching toggles are ambiguous; pliancy feedback is mandatory"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A single control flipping between opposite meanings (play/pause-style) reads as either current-state or click-result — two reasonable, contradictory readings; avoid the idiom or pair it with an independent state confirmation. Every imperative control shows visible idle/hover/pressed/active changes."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face* (state-switching), pp.595–596 Mechanism: the real-estate saving \"comes at the cost of considerable user confusion\" — a music player passes only because audibly-playing audio independently confirms state."],
      .bullet [.text "*About Face* (pliancy), p.591 And the governing principle, p.315 — pliancy (visible pressability) is part of the button's affordance contract."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Single-icon toggles: an INDEPENDENT, always-visible confirmation of current state exists elsewhere (audible playback, a \"Paused/Playing\" status label, an advancing progress bar) — the icon as the ONLY state signal, showing the action-to-take, fails. (b) Pliancy: verify ", .val .affordPliancyStates 0 [.sep "≥", .num 0], .text " distinguishable visual states (idle, hover/focus, pressed/active) per imperative control; automated check: programmatically trigger `:hover` and `:active`/`:focus` pseudo-states and diff screenshots against idle — any control with zero pixel difference across states fails."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A muted video's lone triangle icon (paused, or silently playing with a stuck icon?); a `<div>`-button with identical CSS across idle/hover/active that gives no confirmation the click registered."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Icon plus an always-visible \"Paused/Playing\" label or advancing progress bar; the button darkens ~10% on hover and darkens one step further on press, confirming before any network response."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-03."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — any control with zero pixel delta across idle/hover/active states (no pliancy at all) ", .source "*(source: About Face p.591)*", .text "."],
      .rung false 2 "2" [.text " — controls show only ", .num .rung "2", .text " distinguishable states (hover-only or active-only), no zero-delta controls ", .source "*(About Face p.591)*", .text "."],
      .rung false 4 "4" [.text " — every imperative control shows ", .val .affordPliancyStates 0 [.sep "≥", .num 0], .text " distinguishable states (idle/hover/pressed), but feedback is response-gated (renders only after the server responds) on some controls ", .source "*(About Face p.591, p.315)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every imperative control shows ", .val .affordPliancyStates 0 [.sep "≥", .num 0], .text " distinguishable states (idle, hover/focus, pressed/active) via programmatic pseudo-state diffing ", .source "*(About Face p.591, p.315)*", .text "."],
      .rung false 6 "6" [.text " — + a single-icon state-switching toggle, if present, is paired with an independent state signal, even if tiny/low-contrast/intermittent ", .source "*(About Face p.595-596)*", .text "."],
      .rung false 7 "7" [.text " — + pressed/active feedback renders synchronously (CSS state, before any network response) on every control ", .source "*(About Face p.315, \"rich visual feedback\")*", .text "."],
      .rung false 8 "8" [.text " — + any single-icon state-switching toggle is paired with an always-visible, clearly legible independent state signal (audible playback, \"Paused/Playing\" label, advancing progress bar) — or no such toggle idiom is used at all ", .source "*(About Face p.595-596)*", .text "."],
      .rung false 10 "10" [.text " — + one consistent feedback grammar (the same one step on hover and one step further on press) holds across all imperative controls ", .source "*(About Face p.315)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — AF #22 pliancy high (\"did that do something?\" is a universal failure mode); AF #24 state-switching med-high (conditional on the idiom being present) — majority high, noted."] } ]
  gap := [""]
}

def AFFORD_6 : Rule := {
  id := .AFFORD_6
  title := "Targets: sized, separated, placed where the flow ends"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Exceed the ", .val .affordHitAreaTouch 0 [.sep "~", .num 0, .sep "px"], .text " floor on the HIT AREA of a touch surface; with a pointer on a desktop the hit area of a dense control may be ", .val .affordHitAreaPointer 0 [.num 0, .sep "px"], .text ", and no target is ever under ", .val .affordHitAreaAbsolute 0 [.num 0, .sep "px"], .text " `[derived]`; separate adjacent interactive elements (", .val .affordTargetGap 0 [.sep "≥", .num 0, .sep "px"], .text "; opposite-intent pairs ", .val .affordOppositeGap 0 [.sep "≥", .num 0, .sep "px"], .text " or a distinct zone); place terminal actions adjacent to the last input, in the reachable band on mobile; pin global controls to screen edges."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Laws of UX* (Fitts's Law), p.15 Size: the published minimums (Apple 44×44pt, Material 48×48dp, WCAG 44×44 CSS px, Table 2-1, p.18) are floors (p.18); undersized targets damage felt usability even at zero errors, p.18."],
      .bullet [.text "Spacing: fingertips run 16–20mm (MIT Touch Lab, p.19), so Google's guidance is quoted, p.19 — LinkedIn's cramped accept/deny pair is the book's failure case (p.21)."],
      .bullet [.text "Placement: submit buttons belong close to the last form input (p.21); on mobile, the centre of the phone screen is where touch is most accurate (p.19). Edges, p.23 — reserve edges/corners for frequent global controls (p.24)."],
      .bullet [.text "Pointer reading `[derived]`: the published minimums above are TOUCH sizes, set by the width of a fingertip; a mouse pointer acquires a smaller target, so a dense desktop tool may hold 32px controls. 24 by 24 CSS px is the floor of any target (WCAG 2.2, success criterion 2.5.8)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Scripted: `getBoundingClientRect()` width AND height ", .val .affordHitAreaTouch 0 [.sep "≥", .num 0], .text " CSS px for every `<button>`/`role=\"button\"`/`<a>`/`input[type=checkbox]` hit area (either axis failing = fail, even with a small glyph — pad the hit area). That is the touch reading. Pointer reading `[derived]`: on a desktop surface used with a mouse, a dense control (an icon button, a row action) passes at ", .val .affordHitAreaPointer 0 [.sep "≥", .num 0], .text " CSS px on both axes; under ", .val .affordHitAreaAbsolute 0 [.num 0], .text " CSS px fails on every surface. Gap between bounding boxes of adjacent interactive elements ", .val .affordTargetGap 0 [.sep "≥", .num 0, .sep "px"], .text "; a destructive/irreversible action opposite a benign one requires ", .val .affordOppositeGap 0 [.sep "≥", .num 0, .sep "px"], .text " gap OR a visually/positionally distinct grouping (different row, different color zone). Submit within one field-height of the last input with no unrelated content between; one-hand primary actions in the lower ⅔ of the mobile viewport, never the top corner opposite the holding hand; global/frequent desktop controls flush to an edge (computed margin = ", .val .affordEdgeMargin 0 [.num 0], .text " on ", .val .affordEdgeSides 0 [.sep "≥", .num 0], .text " side), not floating with margin all round."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Mobile checkout's Submit pinned in the top app bar, 600px from the last field; a 20×20px delete icon whose glyph IS the tap target; accept/deny circles 4px apart in identical styling; a global \"new\" action floating 40px from every edge."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Submit directly below the last field and sticky at the viewport bottom; the icon inside a 44×44 invisible hit area on touch (32×32 in a dense desktop table); accept filled-primary and deny ghost-styled on the opposite side with ≥8dp between; the action in an edge-flush bar you can throw the cursor at."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-11, LU-12, LU-03."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — any primary or frequent action's hit area is ", .val .affordHitAreaTouch 0 [.sep "<", .num 0], .text " CSS px on either axis on touch (", .val .affordHitAreaPointer 0 [.sep "<", .num 0], .text " CSS px with a pointer on a desktop), OR any target is under ", .val .affordHitAreaAbsolute 0 [.num 0], .text " CSS px, OR any adjacent interactive pair sits ", .val .affordTargetGap 0 [.sep "<", .num 0, .sep "px"], .text " apart ", .source "*(source: Laws of UX — Fitts's Law, Table 2-1 p.18; Google 8dp spacing p.19)*", .text "."],
      .rung false 2 "2" [.text " — all hit areas meet their floor (", .val .affordHitAreaTouch 0 [.num 0, .sep "px"], .text " on touch, ", .val .affordHitAreaPointer 0 [.num 0, .sep "px"], .text " with a pointer on a desktop), and all adjacent gaps ", .val .affordTargetGap 0 [.sep "≥", .num 0, .sep "px"], .text ", but a destructive/benign opposite pair sits at bare ", .num .rung "8px", .text " in identical styling ", .source "*(LU p.19,21, LinkedIn case)*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "1–2", .text " non-primary/non-frequent targets under their floor remain (none primary, none under ", .val .affordHitAreaAbsolute 0 [.num 0, .sep "px"], .text "), general spacing clean ", .source "*(LU p.18)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every `<button>`/`role=\"button\"`/`<a>`/checkbox hit area is ", .val .affordHitAreaTouch 1 [.sep "≥", .num 0, .sep "×", .num 1], .text " CSS px on a touch surface, or ", .val .affordHitAreaPointer 1 [.sep "≥", .num 0, .sep "×", .num 1], .text " CSS px with a pointer on a desktop (padding counts, glyph alone doesn't), none under ", .val .affordHitAreaAbsolute 0 [.num 0], .text ", AND all adjacent interactive bounding boxes are ", .val .affordTargetGap 0 [.sep "≥", .num 0, .sep "px"], .text " apart ", .source "*(LU p.18-19)*", .text "."],
      .rung false 6 "6" [.text " — + destructive/irreversible-vs-benign opposite pairs get ", .val .affordOppositeGap 0 [.sep "≥", .num 0, .sep "px"], .text " gap OR a visually/positionally distinct grouping ", .source "*(LU p.19,21)*", .text "."],
      .rung false 7 "7" [.text " — + terminal action (submit/primary CTA) sits on the same screen as the last input, though requiring scroll or with intervening content ", .source "*(LU p.21)*", .text "."],
      .rung false 8 "8" [.text " — + terminal action sits within one field-height of the last input with no unrelated content between; on mobile, in the lower ⅔ of the viewport ", .source "*(LU p.19,21)*", .text "."],
      .rung false 9 "9" [.text " — + desktop global/frequent controls are flush to a screen edge (computed margin ", .val .affordEdgeMargin 0 [.num 0], .text " on ", .val .affordEdgeSides 0 [.sep "≥", .num 0], .text " side), except the single most frequent action which floats ", .source "*(LU p.23-24)*", .text ". Touch-only surface = this rung by default (LU scopes edges to pointer UIs)."],
      .rung false 10 "10" [.text " — + every desktop global/frequent control, without exception, is edge-flush ", .source "*(LU p.23-24)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — LU rates size and spacing high (felt-usability damage even at zero errors; opposite-intent mis-taps); placement med, edges low-med — the load-bearing majority is high, noted."] } ]
  gap := [""]
}

def AFFORD_7 : Rule := {
  id := .AFFORD_7
  title := "Mapping: position and behavior reveal effect"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A control's placement/direction should make its effect inferable without labels — layout mirrors layout, direction mirrors direction, color carries learned meaning; one control driving many unrelated effects needs a visible mode indicator or a split."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Universal Principles*, p.152 On overloading, p.152 Mechanism: the book literally scores its stove-knob layouts (p.153) by spatial correspondence — poor (one row for a 2×2 grid), improved (knobs grouped with burners), good (knobs laid out like the burners)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Place the control layout and the effect layout side by side: a straight line/rotation should map one onto the other without a ", .val .affordMappingTwist 0 [.num 0, .sep "°"], .text "+ twist or an axis substitution. Unlabeled controls whose target cannot be guessed from position alone = fail. Any single control with ", .val .affordEffectsPerControl 0 [.sep ">", .num 0], .text " unrelated effect requires a visible mode indicator or gets split into per-effect controls."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Four knobs in a horizontal row controlling a 2×2 burner grid — which knob drives which burner is trial and error."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Knobs arranged in the same 2×2 spatial layout as their burners — front-left knob under front-left burner."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-05."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — no spatial relationship between control layout and effect layout (e.g. a row of knobs for a ", .num .example "2×2", .text " burner grid) AND ", .num .rung "≥2", .text " unlabeled controls require trial and error ", .source "*(source: UP — Mapping p.152-153)*", .text "."],
      .rung false 2 "2" [.text " — controls grouped near their effects but not in matching spatial arrangement (UP's \"improved\" middle case) ", .source "*(UP p.153)*", .text "."],
      .rung false 4 "4" [.text " — spatial layout correspondence achieved (straight translation/rotation, no ", .val .affordMappingTwist 0 [.num 0, .sep "°"], .text "+ twist, no axis substitution), but ", .num .rung "≥1", .text " overloaded control exists with no mode indicator ", .source "*(UP p.152)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " placing the control layout beside the effect layout, a straight translation/rotation maps one onto the other with no ", .val .affordMappingTwist 0 [.num 0, .sep "°"], .text "+ twist and no axis substitution ", .source "*(UP p.152-153, \"good\" stove case)*", .text "."],
      .rung false 7 "7" [.text " — + every unlabeled control's target is inferable from position/direction alone, save ", .num .rung "≤1", .text " exception ", .source "*(UP p.152)*", .text "."],
      .rung false 8 "8" [.text " — + every unlabeled control's target is inferable from position/direction alone with zero exceptions ", .source "*(UP p.152)*", .text "."],
      .rung false 9 "9" [.text " — + any control driving ", .val .affordEffectsPerControl 0 [.sep ">", .num 0], .text " unrelated effect carries a visible mode indicator, though displaced from the control itself ", .source "*(UP p.152)*", .text "."],
      .rung false 10 "10" [.text " — + no single control drives ", .val .affordEffectsPerControl 0 [.sep ">", .num 0], .text " unrelated effect, or any that does carries its mode indicator directly on/at the control ", .source "*(UP p.152, \"avoid a single control for multiple functions\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — UP Mapping high."] } ]
  gap := [""]
}

def AFFORD_8 : Rule := {
  id := .AFFORD_8
  title := "Links navigate, buttons act"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A text link only navigates; a mutation/send/delete/purchase is only triggered by a button-styled control — and never weaponize the size/weight disparity to steer users away from their intended choice."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face*: \"Use links for navigation and buttons for action.\" (p.593) Mechanism, p.593 On the manipulative variant — a big default button beside a small hyperlink for the disfavored choice, p.593"] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Programmatically enumerate every `<a>`/link-styled element in a flow and inspect its handler: any firing a POST/mutation/delete/send rather than GET-style navigation = fail. Enumerate every button-styled element: any purely changing route with no side effect = should be a link. Choice pairs where one option is a large filled button and the rival a low-contrast text link, with no consequence asymmetry justifying the disparity = dark-pattern flag."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Keep my plan\" as a big blue button, \"Cancel anyway\" as a faint text link beside it — the disparity engineered to discourage the user's actual intent."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Both choices as equally-weighted buttons (\"Keep my plan\" / \"Cancel my plan\"); only true navigation (\"Learn about plans\") styled as a link."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " link-styled elements fire a POST/mutation/delete/send, OR a large filled button sits beside a low-contrast text link for the user's likely intent (dark-pattern shape) ", .source "*(source: About Face p.593)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " link-styled element fires a mutation, or a disparity exists but the disfavored option is still a clearly visible button ", .source "*(About Face p.593)*", .text "."],
      .rung false 4 "4" [.text " — no link fires a mutation, but ", .num .rung "≥1", .text " button-styled element purely changes route with no side effect ", .source "*(About Face p.593)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " zero link-styled elements fire a mutation (POST/delete/send), and every choice pair of comparable consequence gets comparable visual weight ", .source "*(About Face p.593)*", .text "."],
      .rung false 7 "7" [.text " — + zero button-styled elements purely change route with no side effect ", .source "*(About Face p.593)*", .text "."],
      .rung false 8 "8" [.text " — + a single link treatment and a single button grammar hold product-wide, even if occasionally mixed non-manipulatively ", .source "*(About Face p.593)*", .text "."],
      .rung false 10 "10" [.text " — + one consistent link/button grammar holds with no exceptions anywhere in the product ", .source "*(About Face p.593)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — AF #23 high (dark-pattern risk and user trust)."] } ]
  gap := [""]
}

def AFFORD_9 : Rule := {
  id := .AFFORD_9
  title := "Label actions specifically and minimally"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Beyond a handful of universal glyphs, icon-only actions fail; and where the pending operation is knowable, the label states it (\"Undo Typing\", \"Add [person] to Contacts\") — specific, yet MINIMAL: verbose multi-clause labels are their own noise. A committing button reads as a verb and its object (\"Save invoice\", \"Delete ", .num .example "3", .text " files\") `[derived]`; a label that says nothing about its act (\"OK\", \"Submit\", \"Confirm\", \"Yes\", \"No\", \"Learn more\", \"Click here\", \"Read more\", \"Discover\", \"Explore\", a bare \"More\") sends the reader back to the question to learn what the button does. A \"More\" menu that holds the overflow of named actions stays. A keyboard shortcut shown on screen is drawn as a keycap."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Laws of UX*, p.49 — the heart/star glyphs alone span favorite/like/bookmark/rate/featured; once an interface is abstracted this far, it no longer shows which actions are available (p.48). Label anything beyond home/search/back/close/menu (p.49)."],
      .bullet [.text "Counted blind `[derived]`: ", .num .source "2", .text " of ", .num .source "5", .text " dashboards picked by one demanding person, against ", .num .source "0", .text " of ", .num .source "40", .text " others. The main button names its object or its moment (\"Send at nine\", \"Hold North Shore\")."],
      .bullet [.text "*Designing Interfaces* (Smart Menu Items), p.402 On undo specifically, dynamic labels are critical here, since they say what will happen (p.421) — users have no mental model of the undo stack."],
      .bullet [.text "*Don't Make Me Think*, p.77 — the minimality bound: extra label words are scanning noise."],
      .bullet [.text "Outside sources for the added barred labels and the keycap drawing: taste-skill and unslop (credit: Damir Sokolovsky, unslop, CC BY 4.0)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Icon-only controls outside the universal ", .val .affordUniversalIcons 0 [.num 0], .text "-set {home, search, back, close, menu}: visible text label or a discoverable tooltip required — an invisible `aria-label` alone fails sighted discovery. Context-dependent verbs (undo/delete/redo/apply/add): the label names the specific object/operation where knowable (\"Undo Typing\", not \"Undo\"); bulk operations name their scope. Word budget: a label restating context the surface already gives (multi-clause) = trim to verb+object. `[derived]` Committing buttons and dialog buttons: cover the dialog's text; each button still says what it does. \"OK\", \"Submit\", \"Confirm\", \"Yes\", \"No\", \"Learn more\" or \"Click here\" on a committing control = flag (the standard word of a standard function stays: \"Search\", ", .ref .COPY_4, .text "). \"Read more\", \"Discover\", \"Explore\" or a bare \"More\" on a committing control or on a link to content = flag. A \"More\" menu that holds overflow actions stays. A committing button reads as a verb and its object in ", .val .affordButtonLabelWords 0 [.num 0, .sep " to ", .num 1, .sep " words"], .text ". A shortcut shown on screen is a keycap: a radius of ", .val .affordKeycapRadius 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ", mono text, a hairline border and muted ink. A shortcut drawn as a pill = flag."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Eight unlabeled toolbar glyphs (share, duplicate, archive, flag, pin, mute, export, more); a bare \"Undo\" over a 17-record bulk change; \"Remove this item from this photograph\" as a button inside the item's own popover; a delete dialog that offers \"Yes\" and \"No\". \"Discover more\" on a pricing card; \"⌘K\" drawn as a pill."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Labeled icons or a labeled \"More\" menu; \"Undo Bulk Tag (17)\"; \"Remove\"; the delete dialog offers \"Delete file\" and \"Keep file\". \"Compare plans\" on the pricing card; ⌘ and K as two keycaps."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-06, DI-15."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥3", .text " icon-only controls beyond {home, search, back, close, menu} have no visible label/tooltip ", .source "*(source: Laws of UX p.48-49)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "1–2", .text " unlabeled non-universal icons remain ", .source "*(LU p.49)*", .text "."],
      .rung false 4 "4" [.text " — all icons beyond the universal ", .val .affordUniversalIcons 0 [.num 0], .text "-set are labeled, but bare generic verbs are used on destructive/bulk/ambiguous targets (e.g. bare \"Undo\" over a bulk change) ", .source "*(Designing Interfaces p.421)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every icon-only control beyond {home, search, back, close, menu} has a visible text label or a discoverable tooltip (invisible `aria-label` alone fails) ", .source "*(LU p.48-49)*", .text "."],
      .rung false 7 "7" [.text " — + context-dependent verbs (undo/delete/redo/apply/add) name their operation, though scope/target is sometimes omitted where knowable ", .source "*(DI p.402,421)*", .text "; no committing button carries a label that says nothing about its act (\"OK\", \"Submit\", \"Yes\") ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + context-dependent verbs name their specific object/operation where knowable, and bulk operations name their scope (\"Undo Bulk Tag (", .num .example "17", .text ")\") ", .source "*(DI p.402,421)*", .text "."],
      .rung false 9 "9" [.text " — + labels hold this specificity without restating context the surface already gives, save ", .num .rung "1–2", .text " multi-clause exceptions ", .source "*(DMMT p.77)*", .text "."],
      .rung false 10 "10" [.text " — + no label restates context the surface already gives; every label is a minimal verb+object ", .source "*(DMMT p.77, \"get rid of half the words\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — LU #10 high (unlabeled icons silently block completion), DMMT word-economy high; DI Smart Menu Items med — majority high, noted. (The DMMT-minimality vs DI-specificity pull is resolved by the verb+object bound, not a scoring conflict.)"] } ]
  gap := [""]
}

def AFFORD_10 : Rule := {
  id := .AFFORD_10
  title := "Action pyramid: exactly one primary, subordinate everything else"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Every screen/dialog/popover with multiple actions gets exactly ONE visually dominant primary (solid, high-contrast, at the end of eye travel); secondaries render as outline/lower-contrast, tertiaries as links. Style by pyramid position, not semantic drama — destructive ≠ big-red-bold unless it IS the surface's primary act (usually only its confirmation step); safe/reversible actions take the easy slot, irreversible ones deliberately less grabbable. One button look holds across the app `[derived]`: two button styles (the solid primary and one secondary) plus plain links make the three tiers; button heights come from one short scale (", .val .affordButtonHeights 0 [.num 0, .sep ", ", .num 1, .sep ", ", .num 2, .sep "px"], .text "); a view with more than ", .val .affordSecondaryActions 0 [.num 0], .text " secondary actions moves the rest behind a menu; no gradient and no shadow on a button of an app screen (", .ref .CRAFT_5, .text ")."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Refactoring UI*, p.60 On destructive styling, p.62"],
      .bullet [.text "*Designing Interfaces* (Prominent Done Button), p.396; place it where the eye's path ends (p.396). The graded airline comparison diagnoses the twin-button failure: Southwest gives two buttons the same design, so attention splits (p.399), vs. JetBlue's single high-contrast, generously-spaced CTA rated most effective."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count solid high-contrast fills per view: exactly ", .val .affordPrimaryFills 0 [.num 0], .text " = pass; ", .num .example "0", .text " (no clear CTA) or ", .num .example "≥2", .text " of equal weight (split attention) = fail. The primary shares no accent+size tuple with any other control on the surface. Destructive actions off the primary path render secondary/tertiary; the solid red treatment appears only in the confirmation step where deletion IS primary. CTA position = end of the natural reading path, after the content that motivates it. `[derived]` Across the app: count the distinct button looks, links apart: more than two = fail; button heights outside one scale (", .val .affordButtonHeights 0 [.num 0, .sep ", ", .num 1, .sep ", ", .num 2, .sep "px"], .text ") = flag; more than ", .val .affordSecondaryActions 0 [.num 0], .text " secondary actions visible in one view = move the rest behind a menu; a shadow on a button of an app screen = flag, and a gradient on it is judged by ", .ref .CRAFT_5, .text ", which fails it."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Delete Listing\" (solid red) + \"Edit\" (solid blue) + \"Publish\" (solid green) on one card, three equally bold buttons competing; \"Apply Promo\" and \"Place Order\" twin-orange side by side; five outlined buttons in a row beside the primary, in two heights."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Publish solid; Edit outlined; Delete a quiet link — whose confirm modal then makes \"Delete\" the solid red primary, exactly where it has become the primary act. A record page: the primary at 40px, two secondary actions beside it, the other three behind a \"More\" menu."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-02, DI-03, LU-08."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " solid high-contrast fills of equal weight per view/dialog (split attention, twin-button failure), e.g. solid red beside the solid primary ", .source "*(source: Refactoring UI p.60,62; Designing Interfaces p.399)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "0", .text " solid high-contrast fills present anywhere (no clear CTA) ", .source "*(RU p.60)*", .text "."],
      .rung false 4 "4" [.text " — exactly ", .val .affordPrimaryFills 0 [.num 0], .text " solid primary exists, but destructive actions off the primary path are still toned down only to outline (equal-weight, not tertiary) ", .source "*(RU p.62)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " exactly ", .val .affordPrimaryFills 0 [.num 0], .text " solid high-contrast fill exists per view/dialog/popover ", .source "*(RU p.60)*", .text "."],
      .rung false 6 "6" [.text " — + only ", .num .rung "2", .text " tiers exist (everything non-primary gets one same secondary treatment, no tertiary link tier) ", .source "*(RU p.60)*", .text "."],
      .rung false 7 "7" [.text " — + three distinct tiers present (solid primary, outline secondary, link tertiary), primary shares its accent+size tuple with nothing else ", .source "*(RU p.60)*", .text "; one primary look and one secondary look across the app, heights from one scale ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + destructive actions off the primary path render secondary/tertiary, and solid-red appears only in the confirmation step where deletion IS primary ", .source "*(RU p.62)*", .text "; no view shows more than ", .val .affordSecondaryActions 0 [.num 0], .text " secondary actions outside a menu ", .source "*([derived])*", .text "."],
      .rung false 9 "9" [.text " — + the primary CTA sits at the end of the natural reading path, though it may compete mid-page with unread content ", .source "*(DI p.396,399)*", .text "."],
      .rung false 10 "10" [.text " — + the primary CTA sits after the content that motivates it, at the true end of eye travel through the layout ", .source "*(DI p.396, JetBlue case)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — RU #7 high (error rate + task clarity) and DI #19 high (completion confidence on every committing screen); unanimous."] } ]
  gap := [""]
}

def AFFORD_11 : Rule := {
  id := .AFFORD_11
  title := "No redundant actions; leverage ambient idioms"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Two controls doing overlapping jobs signal an undecided design; when a lighter idiom already provides an action (click-out/Esc dismisses a modeless surface, a selection implies scope), an explicit duplicate button is clutter."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face* (leverage), p.424 — leverage reduces surface area without reducing function, the chapter's definition of visual efficiency. And per modeless-surface convention, p.629 — modeless surfaces close via their own close idiom, never a duplicate button."],
      .bullet [.text "*Designing Interfaces*: duplicate same-weight actions split attention (p.399)"],
      .bullet [.text "*Universal Principles*: \"Excess is noise.\" (p.224) — every unnecessary element steals attention from relevant ones."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Per surface, list actions and their effects: any two with indistinguishable outcomes = one goes. Any explicit button duplicating an ambient dismissal/commit idiom already active on that surface (a light-dismiss popover carrying a \"Close\" button; an instant-apply control paired with an \"Apply\" button) = remove. Candidate merge check per AF p.", .num .source "424", .text ": two single-purpose controls occupying adjacent semantic territory (identity + configuration of the SAME object), mergeable without first-time ambiguity = a leverage opportunity finding."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A light-dismiss popover carrying a full-width \"Close\" button beside its one real action; an instant-apply slider with a dead \"Apply\" button."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The popover holds only the real action; click-out/Esc closes it, as everywhere else in the product."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-02 (pyramid framing)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " pairs of controls with indistinguishable outcomes on the same surface ", .source "*(source: About Face p.424; Universal Principles — Signal-to-Noise p.224)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " duplicate-outcome pair ", .source "*(UP p.224)*", .text "."],
      .rung false 4 "4" [.text " — no duplicate-outcome pairs, but ", .num .rung "≥2", .text " explicit buttons duplicate an ambient dismissal/commit idiom already active on the surface (e.g. a light-dismiss popover with a full \"Close\" button) ", .source "*(About Face p.629)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " per surface, no two controls have indistinguishable outcomes ", .source "*(UP p.224)*", .text "."],
      .rung false 7 "7" [.text " — + at most ", .num .rung "1", .text " explicit button duplicates an ambient idiom (click-out/Esc dismissal, instant-apply control) ", .source "*(About Face p.629)*", .text "."],
      .rung false 8 "8" [.text " — + zero explicit buttons duplicate an ambient idiom already active on the surface ", .source "*(About Face p.629)*", .text "."],
      .rung false 9 "9" [.text " — + at most ", .num .rung "1", .text " un-merged pair of single-purpose controls occupying adjacent semantic territory (identity + configuration of the same object) remains, where merging is possible without first-time ambiguity ", .source "*(About Face p.424, leverage)*", .text "."],
      .rung false 10 "10" [.text " — + no such un-merged leverage opportunity remains anywhere on the surface ", .source "*(About Face p.424)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — genuine cross-book disagreement: About Face rates leverage low-med while Universal Principles' \"Excess is noise\" (Signal-to-Noise) is high; the majority-of-scope resolution weights duplicates as real defects (C1/C2 = 7 pts) and un-taken leverage lighter (C3 = 3 pts), landing the principle at med."] } ]
  gap := [""]
}

def AFFORD_12 : Rule := {
  id := .AFFORD_12
  title := "View and edit are distinct modes with distinct surfaces [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A reading surface shows the clean composed view (identity · description · key values) with zero mutation chrome at rest; editing affordances are earned by an explicit gesture (an Edit action, a context menu, inline click-to-edit per convention). Permanent edit controls on every viewable item are simultaneously excise (", .ref .DENS_7, .text ") and a clarity failure (is this a document or a form?)."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived; each contributing book supplies one pole of the synthesis:"],
      lines := [
      .bullet [.text "*About Face* (frequent edits stay inline, rare chrome is excise): \"Put primary interactions in the primary window.\" (p.625) — the inline-rename case (Omnigraffle, p.339) makes frequent edits one gesture in place, not a dialog; while excise doctrine bans permanent chrome serving rare paths, p.272"],
      .bullet [.text "*Designing Interfaces* (Moo.com, progressive disclosure into edit), p.224 — editing controls materialize only on the explicit gesture into the editable region."],
      .bullet [.text "*Don't Make Me Think* (the mixed state is a comprehension tax): a screen must be \"self-evident. Obvious. Self-explanatory.\" (p.29) — an object permanently wearing mutation chrome makes the viewer ask \"is this a document or a form?\", exactly the thought-balloon question mark Krug bans."],
      .bullet [.text "Convergence: all three arrive at the same shape — the rest state is a clean readable document, the edit state is entered deliberately and exited back to the clean view; neither permanent chrome nor undiscoverable editing survives any of the three doctrines."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Rest render of an object: mutation controls visible = flag (unless editing IS the surface's primary task). An explicit, discoverable route into edit exists (double meaning: no permanent chrome, AND no undiscoverable editing — ", .ref .DENS_8, .text "): click-into-region, Edit action, or context menu per platform convention. Post-edit, the object returns to the clean composed view. Frequency check (AF p.", .num .source "625", .text "): a task performed more than ~once per session must not require a modal round-trip."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Every item on a review canvas permanently wearing remove/update/move buttons; or the inverse — a display page with no route into editing at all, forcing a support ticket to fix a typo."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Items render as clean documents; the context menu (or an Edit affordance on selection, or click-into-the-editable-region) opens mutation; done, the document view returns."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-10, DI-09."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — items permanently wear full edit chrome (remove/update/move on each) AND no route into editing exists anywhere (display-only, a typo needs a support ticket) ", .source "*(source [derived]: About Face p.272 excise; DMMT p.29 self-evidence — convergence of both poles failing)*", .text "."],
      .rung false 2 "2" [.text " — one control class leaks onto rest state (e.g. a delete icon on every row), no discoverable edit route beyond that ", .source "*(About Face p.272, excise)*", .text "."],
      .rung false 4 "4" [.text " — zero mutation controls at rest, but the route into edit is unconventional/hidden (undiscoverable without trial) ", .source "*(DI p.224, progressive disclosure)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every viewable object renders at rest with zero mutation controls visible (unless editing IS the surface's primary task), and every editable object has an explicit conventional route in (Edit action, click-into-region, or context menu) ", .source "*(About Face p.272,625; DI p.224)*", .text "."],
      .rung false 7 "7" [.text " — + tasks performed more than ~once per session require a modal, but it is single-field/prefilled rather than multi-step ", .source "*(About Face p.625, frequency)*", .text "."],
      .rung false 8 "8" [.text " — + tasks performed more than ~once per session are editable in ", .num .rung "≤1", .text " gesture in place, no modal round-trip ", .source "*(About Face p.625)*", .text "."],
      .rung false 9 "9" [.text " — + after committing/cancelling an edit, the object returns to the clean composed view, though minor lingering chrome may briefly persist ", .source "*(DMMT p.29)*", .text "."],
      .rung false 10 "10" [.text " — + the object returns cleanly to the composed view with zero lingering edit chrome, on every edit ", .source "*(DMMT p.29; DI p.224)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — [derived] no direct expert line; adjacent scored entries: AF #28 primary-window high, AF #17 excise high, DMMT #1 self-evidence high; DI progressive disclosure med — majority high."] } ]
  gap := [""]
}

def AFFORD_13 : Rule := {
  id := .AFFORD_13
  title := "Contextual actions live in contextual menus [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Object-scoped actions (move/edit/remove/add-here) belong in an on-demand, object-anchored menu (right-click / long-press / kebab) following the platform's learned convention — not splattered on the object at rest, not buried in a distant toolbar. The menu itself obeys the pyramid and grouping (destructive separated), and touch surfaces get a visible-at-rest equivalent."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived; component quotes:"],
      lines := [
      .bullet [.text "*About Face* (the object is its own action anchor): leverage (p.424) — applied at the file-row example: the row's own icon communicates content AND is the target for right-click/long-press actions, one element, two jobs."],
      .bullet [.text "*Don't Make Me Think* (the touch equivalence bound): \"No cursor = no hover = no clue.\" (p.187) — every hover/right-click behavior needs a visible-at-rest touch replacement (always-visible icons or a persistent \"⋮\" menu), never silently dropped."],
      .bullet [.text "*Designing Interfaces* (rank inside the menu), p.432 — the frequent/important actions stay visible or first, the long tail subordinates into the menu's lower groups."],
      .bullet [.text "Convergence: an object-anchored on-demand menu is the one idiom that satisfies all three at once — zero rest-state chrome (excise-free), actions discoverable exactly where the object is (leverage + trained convention per ", .ref .AFFORD_1, .text "'s desktop right-click expectation), and a touch-visible fallback."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Desktop data-object UIs: right-click on an object yields its action menu (or a kebab is visibly anchored to it); per-object actions rendered at rest = ", .ref .DENS_7, .text "/", .ref .AFFORD_12, .text " flag. The menu groups related actions and separates destructive ones (a divider or terminal position — never \"Delete\" adjacent to \"Rename\" in one undifferentiated dump). On touch viewports, audit every hover/right-click behavior: each has a persistent \"⋮\"/always-visible equivalent, zero hover-only actions."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " No context-menu model anywhere in a desktop record-management app — actions only via inline buttons on every row; or a context menu that is one unordered dump ending in \"Delete\" directly beside \"Rename\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Right-click (or kebab) on any object opens a grouped menu — edit/move first, destructive isolated at the bottom behind a divider; touch gets the always-visible kebab."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (convention synthesis)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — no context-menu model anywhere in a desktop data-object UI (actions only via inline per-row buttons or a distant toolbar) AND hover/right-click-only actions are silently dropped on touch ", .source "*(source [derived]: About Face p.424 leverage; DMMT p.187 \"no cursor = no clue\")*", .text "."],
      .rung false 2 "2" [.text " — the menu exists for some object classes but not their siblings ", .source "*(About Face p.424)*", .text "."],
      .rung false 4 "4" [.text " — a menu exists for every object class, but it is one unordered dump (no grouping, no destructive separation) ", .source "*(DI p.432)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " on a desktop data-object UI, right-click (or a visibly anchored kebab) on any object yields its action menu ", .source "*(About Face p.424)*", .text "."],
      .rung false 7 "7" [.text " — + the menu groups related actions, but \"Delete\" sits directly adjacent to \"Rename\" with no separation ", .source "*(DI p.432)*", .text "."],
      .rung false 8 "8" [.text " — + the menu groups related actions and isolates destructive ones behind a divider or terminal position ", .source "*(DI p.432)*", .text "."],
      .rung false 9 "9" [.text " — + every hover/right-click behavior has a touch equivalent, but it is undiscoverable (bare long-press, no visible cue) ", .source "*(DMMT p.187)*", .text "."],
      .rung false 10 "10" [.text " — + every hover/right-click behavior has a persistent, visible-at-rest touch equivalent (\"⋮\"/always-visible icons) ", .source "*(DMMT p.187)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — [derived] no direct expert line; adjacent scored entries: DMMT #27 hover-compensation med, DI #26 smart-menu med, AF #3 leverage low-med — majority med."] } ]
  gap := [""]
}

def AFFORD_14 : Rule := {
  id := .AFFORD_14
  title := "Recognition over recall"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Let users pick from visible/searchable sets rather than remember values, IDs, or syntax; a free-text field over a bounded value set is a recall trap."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Universal Principles* (Recognition Over Recall), p.200 The canonical case: command lines \"required recall memory for hundreds of commands,\" while the GUI shows commands in menus the user can browse (p.200)."],
      .bullet [.text "*Universal Principles* (Performance Load), p.178 Mechanism, p.178"] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " For every input field, ask: are the valid values a bounded, enumerable set known to the system? If yes and the field renders as free text (forcing exact recall/retype where typos silently fail) = fail; render as searchable list/dropdown/type-ahead. Cognitive-load count: values the user must hold in memory across steps of a task — target: the system remembers/surfaces them (prior addresses, prior selections) instead of the user."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Assign to\" as a free-text username box — the agent must recall a teammate's exact handle; typos silently fail to match."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A type-ahead dropdown of valid teammates — recognize in the list, never recall from memory."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-20."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " free-text recall traps (fields with a bounded, system-known value set rendered as free text; typos silently fail) ", .source "*(source: UP — Recognition Over Recall p.200)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " free-text recall trap ", .source "*(UP p.200)*", .text "."],
      .rung false 4 "4" [.text " — all bounded-set fields render as recognition UIs, but at least one is a long unsearchable dropdown ", .source "*(UP p.200)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every input field whose valid values are a bounded, system-known set renders as a searchable dropdown/autocomplete/type-ahead ", .source "*(UP p.200)*", .text "."],
      .rung false 7 "7" [.text " — + matching is exact-prefix-only or slow/incomplete rather than forgiving ", .source "*(UP p.200)*", .text "."],
      .rung false 8 "8" [.text " — + matching is fuzzy/type-ahead (mid-string, forgiving) with a browsable/complete list ", .source "*(UP p.200)*", .text "."],
      .rung false 9 "9" [.text " — + values needed across steps of a task are partly remembered/surfaced by the system, though some still require blind re-entry of data the system holds ", .source "*(UP — Performance Load p.178)*", .text "."],
      .rung false 10 "10" [.text " — + values needed across steps of a task are fully remembered/surfaced by the system (prefill, prior addresses, prior selections) — no cross-step recall burden anywhere ", .source "*(UP p.178,200)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — UP rates both Recognition Over Recall and Performance Load high."] } ]
  gap := [""]
}

def AFFORD_15 : Rule := {
  id := .AFFORD_15
  title := "Escape hatch: always a visible way out"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Every flow/overlay/wizard step keeps a clearly labeled exit to a known-safe place (cancel/back/home) above the fold; Home/reset stays exactly one click away from anywhere, always visible."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Designing Interfaces* (Escape Hatch / wayfinding, Ch.3), p.194 Mechanism: a deep or deep-linked state must expose a clickable ancestor chain — a nav element that doesn't answer \"where am I / where can I go\" is pure weight."],
      .bullet [.text "*Don't Make Me Think*, p.101 Mechanism: the reset path is a standing safety guarantee, not a navigation feature — its value is the reassurance of its constant visibility."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " From the deepest reachable screen: clicks to a known-good home/reset state = exactly ", .val .affordClicksToHome 0 [.num 0], .text ", via an always-visible control (logo-as-link or explicit Home item) — not scrolled off, not inside an overflow menu. Every multi-step or destructive flow shows a cancel/back control above the fold on every step. Screens at ", .val .affordWayfindingDepth 0 [.sep "≥", .num 0], .text " levels of navigational depth (or reachable via search/deep-link) expose a wayfinding element resolving to a clickable ancestor chain; ", .num .example "0", .text " such elements = fail (DI p.", .num .source "194–195", .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A decorative non-clickable logo and no Home link — browser Back is the only escape; a wizard whose middle steps have no visible Cancel."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The logo links Home on every page, always visible; every wizard step carries a visible Cancel; a deep settings page shows `Home / Settings / Notifications / Email` as clickable links."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-13."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — no functional Home path (decorative logo, browser Back only) AND ", .num .rung "≥2", .text " flow steps have no visible cancel/back control ", .source "*(source: DMMT p.101; Designing Interfaces p.194)*", .text "."],
      .rung false 2 "2" [.text " — a Home path exists but takes ", .num .rung ">1", .text " click or the control is intermittently hidden, or exactly ", .num .rung "1", .text " flow step is missing its exit ", .source "*(DMMT p.101)*", .text "."],
      .rung false 4 "4" [.text " — Home is exactly ", .val .affordClicksToHome 0 [.num 0], .text " click away via an always-visible control, and every flow step has a cancel/back control, but no wayfinding element exists at navigation depth ", .val .affordWayfindingDepth 0 [.sep "≥", .num 0], .text " ", .source "*(DI p.194-195)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " from the deepest reachable screen, a known-good home/reset state is exactly ", .val .affordClicksToHome 0 [.num 0], .text " click away via an always-visible control (logo-as-link or explicit Home), AND every multi-step or destructive flow shows a clearly labeled cancel/back control above the fold on every step ", .source "*(DMMT p.101)*", .text "."],
      .rung false 7 "7" [.text " — + screens at ", .val .affordWayfindingDepth 0 [.sep "≥", .num 0], .text " navigation levels (or reachable via search/deep-link) show a static ancestor-chain text path, but ancestors aren't clickable ", .source "*(DI p.194)*", .text "."],
      .rung false 8 "8" [.text " — + screens at ", .val .affordWayfindingDepth 0 [.sep "≥", .num 0], .text " navigation levels expose a wayfinding element resolving to a fully clickable ancestor chain (or no screen reaches that depth) ", .source "*(DI p.194-195)*", .text "."],
      .rung false 9 "9" [.text " — + exit controls are occasionally scrolled off before a sticky header engages, or buried on some screens, but never fully hidden ", .source "*(DMMT p.101)*", .text "."],
      .rung false 10 "10" [.text " — + exit controls never scroll off-screen and never live inside an overflow menu, anywhere in the product ", .source "*(DMMT p.101)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — genuine cross-book disagreement: DMMT #13 high (\"hard, binary, easily-verified safety net\", universal) vs DI #1 med (breadcrumbs conditional on depth ≥3). Resolved: the depth-conditional criterion self-neutralizes on shallow surfaces (C3); the universal exit guarantee dominates the rule's scope → high, disagreement noted."] } ]
  gap := [""]
}

def AFFORD_16 : Rule := {
  id := .AFFORD_16
  title := "Direct manipulation follows the finger"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A dragged element tracks the pointer one to one and settles by its release speed. It never fights the page or a second finger, and every gesture also works by click and keyboard."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book: Emil Kowalski's interface skills (drag, flick, spring and hold), impeccable, and Vercel's interface guidelines (touch action and cancel paths)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") Drag slowly: the element never trails the pointer. (", .num .marker "2", .text ") A flick faster than ", .val .affordFlickVelocity 0 [.sep "about ", .num 0, .sep ".", .num 1, .sep "px per ms"], .text " dismisses a short drag. (", .num .marker "3", .text ") Past an edge the element follows at about one fifth of the pointer's travel. (", .num .marker "4", .text ") Release settles with a spring seeded by the release speed; two flicks land differently. (", .num .marker "5", .text ") The backdrop of a dragged sheet follows its position. (", .num .marker "6", .text ") A second finger is ignored; cancel, lost capture, release outside and window blur all end the drag cleanly. (", .num .marker "7", .text ") A custom gesture declares its axis (`touch-action`). (", .num .marker "8", .text ") A tap cancels when dragged off; a drag picks its direction after ", .val .affordDragDirectionPx 0 [.sep "about ", .num 0, .sep "px"], .text ". (", .num .marker "9", .text ") A hold-to-confirm fills linearly in ", .val .affordHoldConfirmSeconds 0 [.sep "about ", .num 0, .sep "s"], .text " and snaps back in ", .val .affordHoldSnapBackMs 0 [.sep "about ", .num 0, .sep "ms"], .text ". (", .num .marker "10", .text ") A snap target comes from the projected rest point. (", .num .marker "11", .text ") A drag selects no text, and the content stays selectable at rest. (", .num .marker "12", .text ") Every gesture also works by click and keyboard (", .ref .DENS_8, .text "). (", .num .marker "13", .text ") A gesture handler, and the touch-action that goes with it, applies to the surface that needs it and never to the page. A swipe along the scroll axis across a custom control scrolls the page and does not drive the control. A custom horizontal swipe over main content, which collides with system gestures = flag."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A sheet that lags the finger and jumps when a second finger lands."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The sheet tracks the finger and flicks away on a short fast swipe."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the dragged element trails the pointer, or a gesture is the only way to do its action."],
      .rung false 5 "5 — THRESHOLD:" [.text " the element tracks the pointer one to one. A second finger and every cancel path end the drag cleanly. Every gesture also works by click and keyboard. Its gesture handler stands on its own surface only, and a swipe along the page's scroll axis scrolls the page ", .source "*(source: jakubkrehel/skills, nextlevelbuilder/ui-ux-pro-max-skill, pbakaus/impeccable)*", .text "."],
      .rung false 10 "10 — ✓" [.text " every item of the test holds on every gesture of the product. A flick settles by its release speed, and a snap lands on the projected rest point."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): outside sources only (Emil Kowalski, impeccable, Vercel); no book weight line."] } ]
  gap := [""]
}

def AFFORD_17 : Rule := {
  id := .AFFORD_17
  title := "Shortcuts stay out of the way"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A shortcut of one key does nothing while a person types, and it can be switched off. Each shortcut stands beside its command, in the signs of the keyboard of that person."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "emilkowalski/skills (MIT): a single key is ignored while a field has the cursor or another key is held."],
      .bullet [.text "addyosmani/web-quality-skills (MIT): a shortcut of one key can be switched off or changed."],
      .bullet [.text "vercel-labs/web-interface-guidelines (MIT): shortcuts work on other key layouts and show the signs of the platform."],
      .bullet [.text "Mechanism: a person who writes \"archive\" must not archive anything, and voice control types whole words at once."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Put the cursor into each text field and press every shortcut key: only letters appear. Find the switch that turns them off. Each shortcut is shown in the menu line or in the note of its control. Press each one once: an act that cannot be undone still asks first (", .ref .ERR_5, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The letter \"e\" archives a mail while the person writes the answer."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The same key works on the list, stays silent in the answer, and stands beside \"Archive\" in the menu."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a key typed into a field starts an act `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " no shortcut fires while a person types, and each one is shown beside its command `[derived]`."],
      .rung false 10 "10 — ✓" [.text " one key opens the list of all shortcuts, and a person may change them `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): for tools that people use all day."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "action-model-and-affordances.md"
  blocks := [prose1, .rule AFFORD_1, .rule AFFORD_2, .rule AFFORD_3, .rule AFFORD_4, .rule AFFORD_5, .rule AFFORD_6, .rule AFFORD_7, .rule AFFORD_8, .rule AFFORD_9, .rule AFFORD_10, .rule AFFORD_11, .rule AFFORD_12, .rule AFFORD_13, .rule AFFORD_14, .rule AFFORD_15, .rule AFFORD_16, .rule AFFORD_17] }

end DesignRules.Lib.ActionModelAndAffordances
