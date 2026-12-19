import DesignRules.Basic

/-! The rule file `forms-and-controls.md` as source. -/

namespace DesignRules.Lib.FormsAndControls
open DesignRules

def prose1 : Block := .prose [
  [.text "# Forms & Controls"],
  [],
  [.text "Input surfaces: field design, formats, defaults, hints, pickers. Pillars: 2, 3."],
  [],
  [.text "---"],
  []
]

def FORM_1 : Rule := {
  id := .FORM_1
  title := "Fewest fields; absorb what the system can infer"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Every added field taxes completion and decision quality; never ask for what the system already knows or can infer."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Laws of UX (Postel, pp.55–56): each field spends a finite budget of attention, so surplus fields degrade the answers given to the necessary ones."],
      .bullet [.text "Laws of UX (Tesler, p.107/p.108).; Tesler's own words: if many users each lose a minute a day to complexity an engineer could have removed, the engineer's convenience is paid for by the users — irreducible complexity must land somewhere, and the system is the cheaper place at scale."],
      .bullet [.text "Laws of UX (p.110): Gmail's compose window fills the 'from' line and suggests the 'to' line from past emails"],
      .bullet [.text "Universal Principles (Performance Load, p.178): recall-and-retype is the high-load form; recognition and prefill are the low-load form."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Every field maps to a stated downstream consumer of the data at submission time; a field with no consumer is removed. (b) Data the system already holds from the same session/account (billing address, prior contacts, account email) is never re-asked without prefill/\"same as above\" — script-auditable: does the shipping form pre-check \"same as billing\", or leave two blank address blocks? (c) Performance-load count: distinct values the user must recall from memory across the flow — target ", .val .formRecallValuesTarget 0 [.num 0], .text " (the system surfaces them, e.g. a dropdown of previously-used addresses)."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 9-field signup including a phone number nothing in the product uses; checkout presents billing and shipping as two fully-blank forms back to back with no \"same as billing\" checkbox."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Email + password only; My shipping information is the same as my billing information pre-checked, collapsing the duplicate block; prior addresses offered as a one-click dropdown."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-19."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — fields with no downstream consumer AND already-held data re-asked as blank fields ", .source "*(source: Laws of UX — Tesler's Law \"inherent complexity\"; Postel's Law; Refactoring UI \"minimize the number of fields\")*", .text "."],
      .rung false 2 "2" [.text " — every field arguably has a consumer, but ", .num .rung "≥2", .text " held values re-asked blank + several values need memory recall ", .source "*(Laws of UX — Tesler; Miller/recognition-over-recall)*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "≤1", .text " blank re-ask of held data; prefill exists but inconsistent ", .source "*(Refactoring UI — good defaults)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " no consumer-less field, no held data shown blank (all prefilled/defaulted) ", .source "*(Universal Principles — Performance Load; Refactoring UI — good defaults)*", .text "."],
      .rung false 6 "6" [.text " — + ", .num .rung "≤1", .text " value still requires memory recall; rest via dropdown/autofill ", .source "*(Laws of UX — recognition over recall)*", .text "."],
      .rung false 7 "7" [.text " — + zero recall load ", .source "*(Designing Interfaces — autocompletion/pickers, Ch.10)*", .text "."],
      .rung false 8 "8" [.text " — + all genuinely-optional data marked optional, never required ", .source "*(Designing Interfaces — Structured Format; required-field marking)*", .text "."],
      .rung false 9 "9" [.text " — + optional data deferred past the gating action ", .source "*(Laws of UX — progressive disclosure; Designing Interfaces — Ch.10)*", .text "."],
      .rung false 10 "10" [.text " — + provably minimal set; no field a reviewer could remove/merge ", .source "*(Refactoring UI — minimize fields; Krug — \"omit needless words\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Laws of UX (Postel: high; Tesler: high) and Universal Principles (Performance Load: high) agree."] } ]
  gap := [""]
}

def FORM_2 : Rule := {
  id := .FORM_2
  title := "Forgiving vs structured format: pick by real-world variability"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Variable-format data (names, dates across locales, places, phones) gets one forgiving field interpreted intelligently and echoed back canonically; genuinely fixed universal shapes (a ", .num .example "4", .text "-digit code) get segmented structured entry. Either misapplied creates friction."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces (Forgiving Format, pp.477–478): the parsing burden belongs to software, not to the person with the goal."],
      .bullet [.text "Designing Interfaces (p.481): Google Calendar accepts \"Saturday 7/20\", \"20/7/2019\", \"7/20\", all correctly parsed and \"echoed back... in the appropriate format\" — the canonical echo confirms interpretation without forcing canonical entry."],
      .bullet [.text "Designing Interfaces (Structured Format, p.482): use only when the format is familiar and well defined and users will not need to deviate from it; avoid it for data whose preferred format varies by user or country — and structure pays off where it applies, since it is easier to check several short strings than one long one.."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Classify each field's data by real-world format variability: legitimately varies across users/locales (names, regional dates, international phones) → one forgiving field is required; a segmented rigid field here = fail. Genuinely invariant (", .num .example "4", .text "-digit SMS code, ", .num .example "16", .text "-digit card number) → structured segments with auto-advance; a single free box here forfeits the transcription-error reduction short segments give. Forgiving fields echo the interpreted canonical value back."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Rigid First/Middle/Last boxes breaking single-name and compound-name cultures; one free box for a 16-digit card number."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One \"Full name\" field the software doesn't segment; the 4-digit SMS code as 4 auto-advancing structured boxes."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-20."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a field whose real-world format legitimately varies (name, date, phone) is forced into rigid segmented boxes, OR a genuinely fixed-shape field (", .num .example "4", .text "-digit code) is left as one unstructured free box ", .source "*(source: Designing Interfaces — Forgiving Format p.477–478; Structured Format p.482)*", .text "."],
      .rung false 2 "2" [.text " — correct pattern family used for most fields, but ", .num .rung "≥2", .text " fields remain misapplied (a rigid split or an unstructured fixed-shape field) ", .source "*(Designing Interfaces p.477–482)*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "≤1", .text " misapplied field remains; forgiving fields exist but don't echo the parsed value back ", .source "*(Designing Interfaces p.481, Fig. 10-5 mechanism)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every field's format matches its real-world variability — forgiving for variable data, structured for truly fixed/universal data — with zero misapplied instances ", .source "*(Designing Interfaces p.477–478, 482)*", .text "."],
      .rung false 6 "6" [.text " — + structured fixed-shape fields use auto-advance segments ", .source "*(Designing Interfaces Ch.10 structured-format pattern)*", .text "."],
      .rung false 7 "7" [.text " — + every forgiving field echoes the interpreted canonical value back to the user ", .source "*(Designing Interfaces p.481, Google Calendar echo)*", .text "."],
      .rung false 8 "8" [.text " — + echo verified correct against ", .num .rung "≥3", .text " known real-world format variants (e.g. \"Saturday ", .num .example "7/20", .text "\", \"", .num .example "20/7/2019", .text "\", \"", .num .example "7/20", .text "\") ", .source "*(Designing Interfaces p.481)*", .text "."],
      .rung false 9 "9" [.text " — + both patterns applied side by side with no visual inconsistency between them in the same form ", .source "*(Designing Interfaces Fig. 10-6)*", .text "."],
      .rung false 10 "10" [.text " — + full Fig. ", .num .source "10-6", .text " standard: un-segmented full-name forgiving field and ", .num .example "4", .text "-box auto-advancing SMS code both present and behaving correctly, zero misapplied fields anywhere on the surface ", .source "*(Designing Interfaces p.477–482)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Designing Interfaces: high (\"direct international-usability failure\" in either direction)."] } ]
  gap := [""]
}

def FORM_3 : Rule := {
  id := .FORM_3
  title := "Liberal validation; never call valid-but-unusual input \"wrong\""
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Accept and normalize input variance (hyphens, apostrophes, short names, non-US formats, spelled numbers where unambiguous); a blunt \"invalid\" for reasonable input is the software's rigidity blamed on the user."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Laws of UX (Postel, p.56): the liberal-input half of the robustness rule: send strictly, accept liberally (RFC 793, quoted pp.53–54)."],
      .bullet [.text "About Face (p.644). Design principle: \"Make errors impossible.\" — the book's worked example is parsing \"nine\" typed into a numeric field instead of rejecting it: the error class is eliminated by interpretation, not policed by dialogs."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Per constrained field, run ", .val .formEdgeStringsMin 0 [.sep "≥", .num 0], .text " known-valid edge-case strings (O'Brien-Smith, ", .num .example "2", .text "-letter surnames, hyphenated phones, non-US postcodes, either name ordering per locale): all accepted or normalized, zero rejections. Error-copy check: no validation message asserts the input is \"wrong\"/\"invalid\" without also stating the expected form. Trivially-correctable formatting (spaces, hyphens in a phone) is stripped, never bounced."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Invalid name\" on O'Brien-Smith; a 2-letter surname rejected outright; a blocking dialog for a phone typed with hyphens."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Apostrophes/hyphens/short names accepted; non-digits silently stripped from the phone; \"nine\" parsed as 9."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — over-collects (fields with no stated downstream use) AND bluntly rejects valid-but-unusual input (e.g. \"Invalid name\" on O'Brien-Smith) with no stated expected format ", .source "*(source: Laws of UX — Postel p.53–56; About Face p.644)*", .text "."],
      .rung false 2 "2" [.text " — field count reasonable, but validation still bluntly rejects ", .num .rung "1–2", .text " known-valid edge-case strings (hyphenated name, non-US postcode) without stating the expected format ", .source "*(Laws of UX — Postel p.56)*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "≤1", .text " rejection remains among ", .val .formEdgeStringsMin 0 [.sep "≥", .num 0], .text " tested edge strings; error copy occasionally still silent on the expected format *[derived — interpolated between Laws of UX Postel's ", .num .marker "3", .text " and ", .num .marker "5-6", .text " bands]*."],
      .rung false 5 "5 — THRESHOLD:" [.text " passes the ", .num .marker "3", .text "-part test — every field maps to a stated necessary use; ", .val .formEdgeStringsMin 0 [.sep "≥", .num 0], .text " known-valid edge-case strings per constrained field (hyphens/apostrophes, non-US formats, locale name ordering) all accepted or normalized; no error message asserts \"wrong\"/\"invalid\" without also stating the expected format ", .source "*(Laws of UX — Postel p.53–56)*", .text "."],
      .rung false 6 "6" [.text " — + trivially-correctable formatting (spaces, hyphens in a phone) is stripped silently in every constrained field, never bounced ", .source "*(Laws of UX — Postel, liberal-input half of RFC 793)*", .text "."],
      .rung false 7 "7" [.text " — + unambiguous non-canonical input (e.g. \"nine\" typed into a numeric field) is interpreted and accepted with no confirm step ", .source "*(About Face p.644 — \"make errors impossible\")*", .text "."],
      .rung false 8 "8" [.text " — + genuinely optional data is deferred past the gating action rather than gating the initial submission ", .source "*(Laws of UX — Postel p.55–56)*", .text "."],
      .rung false 9 "9" [.text " — + zero rejections found across an expanded probe of ", .num .rung "≥8", .text " known-valid strings per field ", .source "*(Laws of UX — Postel p.56, own extension)*", .text "."],
      .rung false 10 "10" [.text " — + matches the Face-ID standard: the system absorbs the input-format burden almost entirely (biometric auth, autofill, near-zero manual constrained entry) rather than merely tolerating a wide input range ", .source "*(Laws of UX — Postel p.56)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Laws of UX: high (directly gates task completion; concretely testable with edge strings)."] } ]
  gap := [""]
}

def FORM_4 : Rule := {
  id := .FORM_4
  title := "Hints and prompts that survive typing"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Fields whose content/format isn't obvious get a small hint OUTSIDE the empty control (", .val .formHintSizeGap 0 [.sep "≥", .num 0, .sep "pt"], .text " smaller than the label, never ", .val .formHintSizeGapNever 0 [.num 0, .sep "pt"], .text "); a placeholder shows an example value where the user types, never an instruction, and never serves as the field's ONLY identity — a floating or static label persists after fill."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces (Input Hints, p.489).; sizing: make the hint font about two points smaller than the label's, since one point looks like a mistake; and the external hint leaves the control blank, so the user must consider the question and cannot skip a field that looks filled in."],
      .bullet [.text "Designing Interfaces (Input Prompt, p.494): but it vanishes on focus, so identity needs a label; floating labels stay on screen after focus (p.495): the vanishing-identity problem was \"formerly a huge drawback of input prompts.\""] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Hint font ≤ (label − ", .val .formHintSizeGap 0 [.num 0, .sep "pt"], .text "), positioned outside the control; the field itself renders visibly empty (no simulated pre-fill inside the box). For any field identified by placeholder alone: after filling, can the user still tell what the field was without deleting their entry? No = fail; pass requires a floating label or an adjacent static label. Placeholder wording: read each placeholder; a verb phrase (\"Enter your email\") = flag; an example value (\"name@company.com\") passes."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A hint at label size sitting inside the box (reads pre-filled, gets skipped); \"Enter your phone number\" as placeholder-only identity, unrecoverable once typed over. Placeholder \"Enter your email address\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A small grey example two points under the label size, box visibly empty; \"Phone number (optional)\" floating up to a small persistent position on focus so the user can still refer to it without having to remember it. Label \"Email\", placeholder \"name@company.com\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-22."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — hint text sits at label size inside the control (reads pre-filled, gets skipped), OR a placeholder is the field's ONLY identity with no label fallback ", .source "*(source: Designing Interfaces — Input Hints p.489; Input Prompt p.494–495)*", .text "."],
      .rung false 2 "2" [.text " — hint is visually distinct but only ", .num .rung "1pt", .text " smaller than the label (it reads as a mistake rather than a deliberate change, p.", .num .source "489", .text "); or a label exists but is visually so subordinate it's easy to miss."],
      .rung false 4 "4" [.text " — hint ", .val .formHintSizeGap 0 [.sep "≥", .num 0, .sep "pt"], .text " smaller and outside the control for most fields but ", .num .rung "≥1", .text " field still fails; a floating/static label covers most placeholder-identified fields but ", .num .rung "≥2", .text " remain placeholder-only *[derived — interpolated between Designing Interfaces Input Hints' ", .num .marker "3", .text " and ", .num .marker "5-6", .text " bands]*."],
      .rung false 5 "5 — THRESHOLD:" [.text " hint ", .val .formHintSizeGap 0 [.sep "≥", .num 0, .sep "pt"], .text " smaller than the label, positioned outside the empty control, field itself renders visibly empty; every placeholder-identified field carries a floating or adjacent static label ", .source "*(Designing Interfaces p.489, 494–495)*", .text "."],
      .rung false 6 "6" [.text " — + zero placeholder-only fields remain — post-fill identity always recoverable without deleting the entry ", .source "*(Designing Interfaces p.495, floating-label mechanism)*", .text "."],
      .rung false 7 "7" [.text " — + hints appear only where the label alone is genuinely insufficient, never a decorative repeat of the label ", .source "*(Designing Interfaces p.489)*", .text "."],
      .rung false 8 "8" [.text " — + the floating-label transition is smooth and the persisted label legible at small size ", .source "*(Designing Interfaces p.494–495)*", .text "."],
      .rung false 9 "9" [.text " — + hints appear conditionally/dynamically only when a rule is actually unmet, not permanently displayed ", .source "*(Designing Interfaces — Yelp password hint, Fig. 10-17)*", .text "."],
      .rung false 10 "10" [.text " — + full Gmail-grade pattern across every field on the surface: the example value guides typing, label persists post-fill, zero information loss at any state ", .source "*(Designing Interfaces Fig. 10-15)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Designing Interfaces splits the pair: Input Prompt/floating label high, Input Hints med; high carried because the placeholder-only identity loss has direct data-entry-error consequences (noted)."] } ]
  gap := [""]
}

def FORM_5 : Rule := {
  id := .FORM_5
  title := "Good defaults; never default the consequential"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Prefill probable values from context — but never pre-decide sensitive/consent/high-stakes fields, and set every default to the option doing the most good and least harm for the user, not the business."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces (p.520): prefill from prior session/account/context — and by name, never leave marketing-email checkboxes selected by default; an always-correct default gets mentally skipped, which is exactly why consequential fields must stay explicit."],
      .bullet [.text "Universal Principles (Nudge, p.170). The pension case makes the mechanism concrete: with automatic enrolment as the default, savings rates rise sharply while employees stay free to join, change plans or opt out — defaults steer outcomes at population scale while leaving choice free, so the default guideline is the option that \"does the most good and least harm.\""] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Score every pre-selected option: does it serve the majority user's interest, or the vendor's? Consent/sensitive/financial-terms fields carry NO default — explicit choice required. Trivially inferable values (state from ZIP, same-as-billing) ARE defaulted; leaving them blank is the inverse failure."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A new-user privacy screen defaulting every data-sharing toggle ON; a pre-checked marketing opt-in; a blank state field beside a filled ZIP."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Sharing defaults OFF with active opt-in; marketing unchecked; state auto-filled from ZIP and editable."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a pre-selected default serves the business over the user (e.g. all data-sharing toggles default ON) ", .source "*(source: Universal Principles — Nudge p.170; Designing Interfaces p.520)*", .text "."],
      .rung false 2 "2" [.text " — some defaults favor the user, others favor the business, with no consistent policy ", .source "*(Universal Principles — Nudge)*", .text "."],
      .rung false 4 "4" [.text " — every default favors the user except one consequential field (consent/financial-terms) still pre-decided ", .source "*(Universal Principles — Nudge; Designing Interfaces p.520)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every pre-selected default is verifiably the option that does the most good/least harm for the majority AND no consent/sensitive/financial-terms field carries a default ", .source "*(Universal Principles — Nudge p.170; Designing Interfaces p.520)*", .text "."],
      .rung false 6 "6" [.text " — + trivially inferable values (state from ZIP, same-as-billing) are defaulted and editable, never left blank ", .source "*(own extension of the Nudge test; inverse-failure case)*", .text "."],
      .rung false 7 "7" [.text " — + every default remains changeable at the point of encounter, control visible on the same screen rather than buried in settings ", .source "*(Universal Principles — Nudge, \"free to join, change, or not join\")*", .text "."],
      .rung false 8 "8" [.text " — + audited across ", .num .rung "≥2", .text " distinct flows/screens, not just the flagship one, with the same user-serving policy holding throughout ", .source "*(own extension)*", .text "."],
      .rung false 9 "9" [.text " — + reversal requires zero extra navigation anywhere in the product *[derived — Universal Principles Nudge's ", .num .marker "7-8", .text " reversal-ease clause, tightened]*."],
      .rung false 10 "10" [.text " — + matches the pension-enrollment standard: defaults measurably improve outcomes at scale while leaving full behavioral freedom intact, with zero exceptions ", .source "*(Universal Principles — Nudge p.170)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Universal Principles (Nudge): high."] } ]
  gap := [""]
}

def FORM_6 : Rule := {
  id := .FORM_6
  title := "Graduated, criterion-specific feedback on constrained input"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Constrained inputs (password rules, formats) show incremental real-time feedback naming WHICH rule is met/unmet — graded in steps, per keystroke (the bar in ink, a colour only on the state that asks for an act: ", .ref .DATA_11, .text " `[derived]`) — never a binary verdict at submit. The checklist ticks the met rules as the person types; an unmet rule turns into an error only once the field is left or the form submitted (", .ref .ERR_2, .text ")."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces (p.497).; mechanism: show a weak, medium or strong label, with colour help (red, yellow, green or blue) — and the conditional hint names the exact missing rule (\"try adding a symbol... and letter\", p.493)."],
      .bullet [.text "Laws of UX (negativity bias, p.74): the post-submit rejection is the negative peak users remember; per-keystroke feedback prevents it from ever occurring."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Keystroke-timing check: feedback updates on every keystroke (or at latest blur) BEFORE any submit — an invalid value triggers a visible state change within one field interaction, no full-page submit required. The feedback names the specific unmet criterion (length, symbol, case), not a generic \"invalid\". A meter/message revealed only after a failed submit = fail regardless of how granular its criteria list is. The error colour and the error wording wait until the field is left or the form submitted; red at a keystroke while the person still types = fail (", .ref .ERR_2, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Silence until \"Create Account\", then a page reload with a red banner \"Password does not meet requirements\" — which rule failed is unstated."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A live checklist (\"One lowercase ✓ / One special character ✗ / 8 characters minimum ✗\") updating per keystroke, strength bar filling in steps with its word (\"weak\", \"fair\", \"strong\"), in ink, the alert colour only once the field is left while the password is still too weak to submit."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-16, DI-05."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — no feedback until Submit; a single generic \"invalid\" message names no specific unmet rule ", .source "*(source: Designing Interfaces p.497; Laws of UX — negativity bias p.74)*", .text "."],
      .rung false 2 "2" [.text " — feedback appears on blur only (not per-keystroke), or names criteria only partially ", .source "*(Designing Interfaces p.497; Laws of UX p.74)*", .text "."],
      .rung false 4 "4" [.text " — feedback live per-keystroke but only names some rules, the rest collapsed into a generic message; no graduated state *[derived — interpolated between Designing Interfaces/Laws of UX ", .num .marker "3", .text " and ", .num .marker "5-6", .text " bands]*."],
      .rung false 5 "5 — THRESHOLD:" [.text " feedback updates on every keystroke (or at latest blur), before any submit, and names each specific unmet criterion (length/symbol/case) individually ", .source "*(Designing Interfaces p.497, 493; Laws of UX p.74)*", .text "."],
      .rung false 6 "6" [.text " — + a graduated state (", .num .rung "≥3", .text " steps, each with its word; the bar in ink, a colour only on the step that blocks the submit `[derived]`) reinforces the text ", .source "*(Designing Interfaces p.497)*", .text "."],
      .rung false 7 "7" [.text " — + zero post-submit reveal anywhere: no constrained field shows its rules for the first time after a failed submit *[derived — Laws of UX negativity-bias p.", .num .source "74", .text " mechanism, made explicit]*."],
      .rung false 8 "8" [.text " — + the itemized checklist format applies consistently across every constrained field on the surface, not just password *[derived — Designing Interfaces p.", .num .source "497", .text " pattern generalized product-wide]*."],
      .rung false 9 "9" [.text " — + the negative-peak state (post-submit rejection) is structurally impossible to encounter, given the live-feedback design ", .source "*(Laws of UX — negativity bias p.74)*", .text "."],
      .rung false 10 "10" [.text " — + full Mailchimp/Yelp-grade meter: live per-keystroke itemized checklist plus graduated strength bar simultaneously, zero generic messaging anywhere ", .source "*(Designing Interfaces Fig. 10-21; Laws of UX p.74)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Designing Interfaces: high; Laws of UX (negativity bias): medium-high (noted) — majority high."] } ]
  gap := [""]
}

def FORM_7 : Rule := {
  id := .FORM_7
  title := "Control conventions carry semantics"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Squares = independent toggles, circles = exclusive choice — never swapped for style; required-vs-optional marked by ONE consistent convention product-wide, marking the SMALLER set; autocompletion defaults to \"no\", never overrides typing, and drops repeatedly-rejected suggestions."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "About Face (pp.594–597). Radios \"are almost always round\" for the same reason — shape IS the learned semantic signal."],
      .bullet [.text "Designing Interfaces (pp.473–475): three valid conventions, one of them count required against optional fields and label only the smaller group; authority cited, p.475."],
      .bullet [.text "Designing Interfaces (p.505): default to no completion unless the user opts in, and stop offering completions the user has repeatedly rejected. [flagged in the extract as needing re-verification at p.505]"] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Classify each selection control by semantics: mutually-exclusive rendered round, independent rendered square; any inversion = fail. (b) Marking-the-smaller-set procedure: per form, count required vs optional fields; exactly one of the three conventions applies product-wide, on the minority set — asterisks on one form and nothing on the next = fail. (c) Autocomplete: typing straight through a suggestion never costs an extra deletion keystroke; a suggestion rejected ", .val .formRejectedSuggestions 0 [.sep "~", .num 0], .text " times no longer appears."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Square checkboxes for a pick-one shipping method and round buttons for multi-select add-ons; a red asterisk on one signup form, nothing on the next; an autocomplete that overwrites what's typed."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Round radios for pick-one, square checkboxes for add-ons; a uniform \"(optional)\" on the two minority optional fields; suggestions accepted only by explicit action, default \"no\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-02."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — shape convention inverted (a mutually-exclusive group rendered as square checkboxes, or vice versa), OR no required/optional marking convention exists, or it's inconsistent across forms ", .source "*(source: About Face p.594–597; Designing Interfaces p.473–475)*", .text "."],
      .rung false 2 "2" [.text " — one shape/semantics mismatch found in an otherwise-correct product; OR one convention is used product-wide but marks the LARGER set ", .source "*(About Face p.594–597; Designing Interfaces p.473–475)*", .text "."],
      .rung false 4 "4" [.text " — zero shape mismatches AND one consistent convention marking the smaller set, but autocomplete overrides typed input or has no \"default to no\" behavior *[derived — interpolated between About Face/Designing Interfaces ", .num .marker "3", .text " and ", .num .marker "5-6", .text " bands]*."],
      .rung false 5 "5 — THRESHOLD:" [.text " radio-class controls are round, checkbox-class controls are square, with zero inversions; one consistent required/optional convention is applied product-wide, marking the minority set ", .source "*(About Face p.594–597; Designing Interfaces p.473–475)*", .text "."],
      .rung false 6 "6" [.text " — + zero ambiguous/hybrid shapes anywhere (diamond, circular checkbox) ", .source "*(About Face p.594–597)*", .text "."],
      .rung false 7 "7" [.text " — + the convention/legend is explained once clearly near the form top (e.g. \"* Required\") ", .source "*(Designing Interfaces p.475)*", .text "."],
      .rung false 8 "8" [.text " — + autocomplete defaults to \"no,\" typing straight through a suggestion costs zero extra keystrokes, and never overwrites typed input ", .source "*(Designing Interfaces p.505)*", .text "."],
      .rung false 9 "9" [.text " — + a suggestion rejected roughly ", .val .formRejectedSuggestions 0 [.num 0], .text " times stops appearing ", .source "*(Designing Interfaces p.505)*", .text "."],
      .rung false 10 "10" [.text " — + fully audited across the entire product: every form and every selection control matches shape semantics, the identical minimal-noise required/optional convention, and mannered autocomplete, with zero exceptions ", .source "*(About Face p.594–597; Designing Interfaces p.473–475, 505)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — About Face (shape convention): med; Designing Interfaces (required marking): med."] } ]
  gap := [""]
}

def FORM_8 : Rule := {
  id := .FORM_8
  title := "Pickers: compact trigger, well-designed panel; conventions are a floor"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Heavy selection UI collapses behind a compact chooser, but the expanded panel obeys full layout/grouping/hierarchy law; subset-building from a large source shows source AND destination simultaneously; and the textbook rendering of a component (bare radio list, plain link-stack dropdown) is a default to challenge, not a law. An option that changes how a thing looks changes its preview, and a date range picker keeps its shape while it works."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces (Ch.10, Drop-down Chooser + List Builder): the chooser hides a rich panel behind a compact trigger; the List Builder keeps source and destination visible together — a modal reopened per pick fails the visibility-of-both-sides need."],
      .bullet [.text "Refactoring UI (pp.241–246).; on tables: a column that need not be sortable can merge with a related one to gain hierarchy — the mechanism is that the component's semantic role, not its browser-default rendering, is the constraint."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Popover/chooser panels pass the same audits as full screens (one primary action, grouped content, no cramped scroll-dump). Multi-select from a catalog: both source and destination lists visible at once — a reopened modal per item = fail. Dropdown for a feature-rich nav: single-column plain-link stack with zero icons/subtext is the default to challenge (sectioned multi-column with icons+descriptions tested against it). Tier/plan pickers of ", .val .formTierPickerOptionsMax 0 [.sep "≤", .num 0], .text " mutually-exclusive options: selectable-card treatment considered vs bare circle+label radios. Pickers: (", .num .marker "1", .text ") click each swatch: the preview changes, and every offered option appears at least once. (", .num .marker "2", .text ") A date range is one control with grouped presets; \"Custom\" opens one month of ", .val .formRangeMonthRows 0 [.num 0], .text " fixed rows, shows the day count, and its Apply waits for both ends; switching months changes no height."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 9-link flat text dropdown for a rich feature nav; assigning from a 50-item catalog via a modal reopened per item; four pricing tiers as a vertical stack of radio circles. A colour picker whose swatches leave the product photo unchanged."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A two-column icon+description menu with a separated docs section; a source/destination two-pane builder; four horizontally-arranged plan cards, the selected one marked by colored border + checkmark. Each swatch recolours the photo."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-11, DI-21."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a feature-rich element defaults to its textbook plainest form with zero richer treatment (flat link-stack dropdown, bare radio circles for a tier picker), OR a large-catalog subset builder requires a modal reopened per item ", .source "*(source: Refactoring UI p.241–246; Designing Interfaces Ch.10 Drop-down Chooser + List Builder)*", .text "."],
      .rung false 2 "2" [.text " — a partial attempt exists (icons added but still single-column; both lists reachable but the destination requires navigation to inspect) ", .source "*(Refactoring UI p.241–246)*", .text "."],
      .rung false 4 "4" [.text " — the richer treatment or two-pane builder is present in at least one instance but applied inconsistently elsewhere on the surface ", .source "*(Refactoring UI p.241–246, threshold-adjacent band)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " each chooser/popover panel passes the same screen-level audits (one primary action, grouped content, no cramped scroll-dump); subset-building shows source AND destination simultaneously ", .source "*(Refactoring UI p.241–246; Designing Interfaces Ch.10)*", .text "."],
      .rung false 6 "6" [.text " — + heavy selection UI collapses behind a compact trigger whose closed state shows the current selection ", .source "*(Designing Interfaces Ch.10 Drop-down Chooser)*", .text "."],
      .rung false 7 "7" [.text " — + richer, purpose-fit treatment (sectioned multi-column icon+description menu; selectable cards) is applied consistently everywhere the pattern recurs, not just one instance ", .source "*(Refactoring UI p.241–246)*", .text "."],
      .rung false 8 "8" [.text " — + the trigger's collapsed state legibly previews the current selection without requiring an open *[derived — Designing Interfaces Ch.", .num .source "10", .text " Drop-down Chooser mechanism, tightened]*."],
      .rung false 9 "9" [.text " — + panel audits pass with zero violations across every popover on the surface *[derived — Refactoring UI p.", .num .source "241-246", .text " audit generalized product-wide]*."],
      .rung false 10 "10" [.text " — + matches the ✓ examples fully: a two-column icon+description menu with a separated docs section, a source/destination two-pane builder, and horizontally-arranged plan cards with clear selected-state marking, with zero textbook-default instances remaining ", .source "*(Refactoring UI p.241–246; Designing Interfaces Ch.10)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1) — Refactoring UI (question inherited conventions): low (polish opportunity, rarely the primary defect)."] } ]
  gap := [""]
}

def FORM_9 : Rule := {
  id := .FORM_9
  title := "Progressive enhancement; custom-styled but honest controls"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Core input works for every modality and capability level FIRST; richer interaction layers on where supported and never gates the baseline. Style browser defaults into the brand — without breaking learned control shapes. A control is built from the standard components of the platform `[derived]`: a drawn control that those components cannot produce is a drawing, not a control; a control is never re-invented for flavor, and one control looks the same on every screen (", .ref .CRAFT_3, .text ")."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Laws of UX (p.58): progressive enhancement starts from access to basic content and function for all users, then adds style and interaction layers — explicitly contrasted with graceful degradation, which starts with the advanced platform and supplies a fallback: floor-up vs ceiling-down."],
      .bullet [.text "Laws of UX (pp.58–59): the baseline search box works for everyone, assistive technology included; voice support adds a layer when detected."],
      .bullet [.text "Refactoring UI (p.222): brand the state, keep the shape semantics (", .ref .FORM_7, .text ")."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Disable JavaScript and advanced APIs (voice, geolocation) in a test pass: the core task (search, submit, read) still completes; only enhancement layers (mic icon, animations) may vanish — a disabled input pending a JS bundle = fail. Custom-styled controls keep square/round semantics and native accessibility (focus, keyboard, screen-reader roles) while carrying brand color. `[derived]` Each control of a designed screen names the standard component it is built from (button, select, tabs, table with sortable heads, stepper); a control with no such base, invented for its look = flag; the same control drawn two ways on two screens = fail. `[derived]` A scrollbar is themed in colour only: its thumb and track may take colours of the palette (", .ref .CRAFT_5, .text "). A scrollbar that the page changes in width, hides or replaces with a drawn thumb = fail; a system scrollbar that hides itself at rest is not this case."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A search input rendered disabled with \"please enable JavaScript\" until a bundle attaches; default browser-blue checkboxes in a purple-brand product — or worse, rebuilt divs losing keyboard access; a date range drawn as a curved dial that no component of the platform can produce."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A plain submittable HTML form that gains a mic icon on capability detection; brand-purple selected states inside standard square checkboxes; the date range is the platform's two-field picker in the brand's color, the same on every screen."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — core functionality (search, submit, read) is entirely gated behind a JS bundle/advanced API — a disabled input showing \"please enable JavaScript\" ", .source "*(source: Laws of UX p.58)*", .text "."],
      .rung false 2 "2" [.text " — core function works without JS/advanced APIs but degrades to a confusing or broken (unstyled/mislabeled) state rather than a clean baseline ", .source "*(Laws of UX p.58)*", .text "."],
      .rung false 4 "4" [.text " — baseline completes cleanly but ", .num .rung "≥1", .text " non-enhancement (baseline) element is also lost when capabilities are disabled."],
      .rung false 5 "5 — THRESHOLD:" [.text " with JS and advanced browser APIs (voice, geolocation) disabled, the core task (search/submit/read) still completes; only enhancement-layer elements (mic icon, animations) disappear ", .source "*(Laws of UX p.58–59)*", .text "."],
      .rung false 6 "6" [.text " — + the baseline is not merely functional but genuinely usable (properly styled, screen-reader accessible) with zero enhancement layer present ", .source "*(Laws of UX p.58–59)*", .text "."],
      .rung false 7 "7" [.text " — + custom-styled controls keep native square/round shape semantics AND native accessibility (focus, keyboard, screen-reader roles) intact *(Refactoring UI p.", .num .source "222", .text "; own extension of ", .ref .FORM_7, .text "'s shape law)*; every control is built from a standard component of the platform and looks the same on every screen ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + selected/checked states carry a brand color rather than raw browser defaults, without breaking shape semantics ", .source "*(Refactoring UI p.222)*", .text "."],
      .rung false 9 "9" [.text " — + verified across ", .num .rung "≥2", .text " disabled-capability combinations (JS off; JS+geolocation off; JS+voice off) with identical baseline completion each time."],
      .rung false 10 "10" [.text " — + matches the voice-search standard: a plain fully-functional HTML form works with zero JS, richer capability layers on only when detected, no baseline ever gated, brand-styled throughout ", .source "*(Laws of UX p.58–59)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Laws of UX: medium (high only for public/accessibility-critical surfaces); Refactoring UI (default touches): low — carried med, noted."] } ]
  gap := [""]
}

def FORM_10 : Rule := {
  id := .FORM_10
  title := "Repetition deserves a macro"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A multi-step sequence repeated across many objects gets record-once/replay-many (nameable, saveable, parameterizable, batch-applicable); identical per-record click-liturgy is kinematic load the system should absorb — and fewer manual repetitions = fewer slips."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces (pp.425–426).; beyond speed, macros cut the chance of slips and oversights — each manual repetition is another exposure to error."],
      .bullet [.text "Designing Interfaces (pp.426–427): per Photoshop's Batch, the user processes very many files automatically, saving manual effort."],
      .bullet [.text "Universal Principles (Performance Load, p.178): kinematic load counts discrete physical actions; a replay mechanism collapses N×steps to one invocation."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " A sequence performed identically on ", .val .formRepeatedObjectsMin 0 [.sep "≥", .num 0], .text " objects in a session with no record/replay/batch route = a macro gap. If a mechanism exists, verify: (a) nameable and saveable for reuse across sessions; (b) parameterizable where the target varies per invocation; (c) batch-applicable to many objects in ONE invocation. Kinematic count: total clicks/keystrokes for the N-object task should approach the ", .num .marker "1", .text "-object cost, not N× it."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The same 6-step edit applied manually to 200 records — 1,200 opportunities for a slip."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Record once as a named, saved action; apply to all 200 via one batch command."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-19."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a task repeated identically on ", .val .formRepeatedObjectsMin 0 [.sep "≥", .num 0], .text " objects across a session has no record-once/replay-many or batch mechanism ", .source "*(source: Designing Interfaces p.425–427; Universal Principles — Performance Load p.178)*", .text "."],
      .rung false 2 "2" [.text " — a macro/record feature exists but must be replayed one object at a time, no batch application ", .source "*(Designing Interfaces p.425–427)*", .text "."],
      .rung false 4 "4" [.text " — record/save/replay exists and is nameable, but parameterization or batch application is missing *[derived — interpolated between Designing Interfaces' ", .num .marker "3", .text " and ", .num .marker "5-6", .text " Macro bands]*."],
      .rung false 5 "5 — THRESHOLD:" [.text " a record-once/replay mechanism exists AND supports naming/saving for reuse across sessions ", .source "*(Designing Interfaces p.425–427)*", .text "."],
      .rung false 6 "6" [.text " — + batch application to many targets in a single invocation ", .source "*(Designing Interfaces — Photoshop Batch, Fig. 8-30)*", .text "."],
      .rung false 7 "7" [.text " — + the macro is parameterizable where the target varies per invocation, not just literal replay ", .source "*(Designing Interfaces p.426–427)*", .text "."],
      .rung false 8 "8" [.text " — + kinematic count for the N-object task is ", .num .rung "≤2×", .text " the ", .num .marker "1", .text "-object cost ", .source "*(Universal Principles — Performance Load p.178)*", .text "."],
      .rung false 9 "9" [.text " — + parameterized batch macros apply across folders/collections, not just a single selected set ", .source "*(Designing Interfaces p.426–427)*", .text "."],
      .rung false 10 "10" [.text " — + matches the ✓ Photoshop Batch standard: record once as a named, saved, parameterizable action applied to all objects via one batch command, kinematic count approaching the ", .num .marker "1", .text "-object cost ", .source "*(Designing Interfaces p.425–427; Universal Principles — Performance Load p.178)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Designing Interfaces: med (high value in power-user/bulk tools, n/a elsewhere); Universal Principles (Performance Load): high — med carried as the direct owner, noted."] } ]
  gap := [""]
}

def FORM_11 : Rule := {
  id := .FORM_11
  title := "Fill-in-the-blanks: self-explanatory, but a localization trap"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Embedding controls as blanks in a prose sentence makes rules/conditions self-explanatory — but comprehension then depends on word order, so multilingual products need a per-language layout plan, not string swaps."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces (p.485): the sentence frame supplies the semantics no label could."],
      .bullet [.text "Designing Interfaces (p.486), the explicitly flagged gotcha: it becomes hard to localise, since comprehension depends on natural word order, a non-starter for some international products — the very mechanism that makes it self-explanatory (natural word order) is what breaks under translation."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " For any sentence-embedded control in a product shipping in ", .val .formLanguagesMin 0 [.sep "≥", .num 0], .text " languages: a documented per-target-language control-reorder plan exists (layout rebuilt per language's word order, translator-reviewed), or the pattern is swapped for conventional labeled fields. Straight string substitution into the English control order = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " English mid-sentence blanks string-swapped into an SOV language — the localized rule-builder reads as broken nonsense."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The rule-builder's layout rebuilt per language word order with translator involvement — or, where that cost is a nonstarter, labeled fields instead."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-21."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — sentence-embedded controls in a multilingual product with NO plan for reordering per target-language word order ", .source "*(source: Designing Interfaces p.485–486)*", .text "."],
      .rung false 2 "2" [.text " — used appropriately for a single-language/non-localized product but reads awkwardly or ambiguously as a sentence ", .source "*(Designing Interfaces p.485–486)*", .text "."],
      .rung false 4 "4" [.text " — reads naturally in the base language; product ships in ", .val .formLanguagesMin 0 [.sep "≥", .num 0], .text " languages but the reorder attempt exists without translator review *[derived — interpolated between Designing Interfaces' ", .num .marker "3", .text " and ", .num .marker "7-8", .text " Fill-in-the-Blanks bands]*."],
      .rung false 5 "5 — THRESHOLD:" [.text " controls read as a natural, unambiguous prose sentence for rule/condition-building; for products shipping in ", .val .formLanguagesMin 0 [.sep "≥", .num 0], .text " languages, a documented per-target-language control-reorder plan exists, or the pattern is swapped for labeled fields ", .source "*(Designing Interfaces p.485–486)*", .text "."],
      .rung false 6 "6" [.text " — + every blank is visibly an editable control at rest, not mistakable for static text *[derived — Designing Interfaces general affordance principle applied to this pattern]*."],
      .rung false 7 "7" [.text " — + the localization plan is translator-reviewed, not just an internal reorder attempt ", .source "*(Designing Interfaces p.486)*", .text "."],
      .rung false 8 "8" [.text " — + verified across every sentence-embedded control on the surface, not just one instance *[derived — Designing Interfaces p.", .num .source "485-486", .text " pattern generalized product-wide]*."],
      .rung false 9 "9" [.text " — + zero blanks discoverable only on hover — affordance is unambiguous everywhere *[derived — Designing Interfaces general affordance principle applied to this pattern]*."],
      .rung false 10 "10" [.text " — + matches the full Excel-grade rule builder standard: natural reading in the base language, verified localization rebuild (not string-swap) for every target market ", .source "*(Designing Interfaces Fig. 10-10, p.485–486)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1) — Designing Interfaces: low-med (rule-builder-specific, n/a elsewhere; severity high only when localization is ignored) — low carried, noted."] } ]
  gap := [""]
}

def FORM_12 : Rule := {
  id := .FORM_12
  title := "Field mechanics"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Each field asks for the right keyboard and autofill, accepts paste, and never makes the phone zoom."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book: impeccable, taste-skill, the Emil Kowalski skills and the Vercel agent skills; the field type picks the keyboard and the password manager, and a small font makes the phone zoom."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") Each field has its `type`, `inputmode`, `autocomplete` token and a real `name`; a phone field as plain text = fail. (", .num .marker "2", .text ") Spellcheck is off on emails, codes and usernames. (", .num .marker "3", .text ") No field blocks paste, passwords included. (", .num .marker "4", .text ") Inputs, selects and textareas are ", .val .formTouchFieldText 0 [.num 0, .sep "px or more"], .text " on a touch screen. (", .num .marker "5", .text ") Clicking a label focuses or toggles its control; a checkbox and its label are one hit area with no gap. (", .num .marker "6", .text ") At most one autofocus per page, and none on touch. (", .num .marker "7", .text ") A form is one column under ", .val .formOneColumnBelow 0 [.num 0, .sep "px"], .text ". (", .num .marker "8", .text ") `autocomplete=\"off\"` only on search, filter and one-off fields (", .ref .FORM_1, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A phone field that opens the full keyboard, blocks paste and zooms the page."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A `tel` field, paste allowed, 16px text, its label clickable."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a field blocks paste, or a phone or email field opens the wrong keyboard."],
      .rung false 5 "5 — THRESHOLD:" [.text " every field has its type, input mode, autofill token and name, accepts paste, holds ", .val .formTouchFieldText 0 [.num 0, .sep "px"], .text " on touch, and the form is one column under ", .val .formOneColumnBelow 0 [.num 0, .sep "px"], .text "."],
      .rung false 10 "10 — ✓" [.text " every label is a hit area, autofocus never fires on touch, and autofill is off only on search, filter and one-off fields."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): derived from outside sources; a wrong keyboard or a blocked paste stops the task."] } ]
  gap := [""]
}

def FORM_13 : Rule := {
  id := .FORM_13
  title := "Submit and failure keep the work of the person"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A submit stays live until pressed, shows progress once, keeps everything typed on failure, and confirms only after the server answers."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book: impeccable, taste-skill and the Vercel agent skills; a form that loses its fields on a failure turns one error into lost work."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") The submit button is never disabled at rest to hint at invalid input. (", .num .marker "2", .text ") Pressed, it shows progress and blocks a second request: click ", .val .formRapidSubmitClicks 0 [.num 0], .text " times fast, one request. (", .num .marker "3", .text ") A status line shows after ", .val .feedNoSpinnerUnder 0 [.num 0, .sep "ms"], .text ". (", .num .marker "4", .text ") Force a server error: every field keeps its value. (", .num .marker "5", .text ") Block the endpoint: no success text appears. (", .num .marker "6", .text ") The confirmation repeats the verb and object of the button and says when the reply comes. (", .num .marker "7", .text ") While it works, the submit button shows a spinner beside its label, or its label turns into the act in progress (Saving); it ignores a repeat click and stays focusable. Success is announced politely (", .ref .A11Y_5, .text "); a failure moves focus to the first invalid field."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A greyed-out \"Submit\" that wipes the form on a timeout."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Send request\" stays live; on a timeout the form keeps every field and says what failed."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a failed submit empties the form, or a success shows before the server answers."],
      .rung false 5 "5 — THRESHOLD:" [.text " the submit stays live at rest, sends one request under fast clicks, and every field keeps its value on a forced error."],
      .rung false 10 "10 — ✓" [.text " the confirmation repeats the verb and object of the button and says when the reply comes. the working button shows a spinner, keeps or turns its label, stays focusable and announces success politely ", .source "*(source: jakubkrehel/skills, shadcn-ui/ui, vercel-labs/agent-skills)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): derived from outside sources; lost work is the costliest form failure."] } ]
  gap := [""]
}

def FORM_14 : Rule := {
  id := .FORM_14
  title := "The open keyboard hides nothing that is needed"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " With the keyboard of a phone open, the field in use, its message and the act that sends it stay in view. The act answers the first tap."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "expo/skills (MIT): the field and the act stay above the keyboard, and a bar follows the keyboard frame by frame."],
      .bullet [.text "emilkowalski/skills (MIT): a field at the foot moves up, since the view gets shorter."],
      .bullet [.text "Mechanism: the keyboard takes about half of the glass. A person who cannot see the field or the act closes it, finds it, and opens it again."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " On the smallest phone that counts, open each form and stand in each field. The field, its label and its message are in view. The act is in view or one scroll away, and one tap sends: a first tap that only closes the keyboard = fail. A bar above the keyboard moves with it. Once in landscape too."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The last field and \"Pay\" lie under the keyboard."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The form moves up; \"Pay\" stands right above the keyboard and works at the first tap."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a person types into a field that they cannot see `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " field, message and act are in view with the keyboard open, in every form `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the act, the next field and the fitting kind of keyboard are all within reach of the thumb `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): on every phone form."] } ]
  gap := [""]
}

def FORM_15 : Rule := {
  id := .FORM_15
  title := "Signing in asks for no memory test"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Signing in never depends on remembering or retyping alone. A password manager and paste work, the password can be shown, and one other way stands beside it: a key of the device, a link by mail, or an account that the person already has."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "nextlevelbuilder/ui-ux-pro-max-skill (MIT): paste and password managers work, a way without a password is offered, and the password can be shown."],
      .bullet [.text "addyosmani/web-quality-skills (MIT): a way that needs no memory test is offered."],
      .bullet [.text "The accessibility standard of the web asks the same under \"Accessible Authentication\"."],
      .bullet [.text "Mechanism: a person who must copy a word letter by letter makes errors, and some cannot do it at all."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Let a password manager fill the form: both fields take it. Paste into every field, the code field too: a code of six signs lands at one paste. The control that shows the password has a name and a state. There is a way in with no password. No puzzle and no \"type the letters of this picture\"."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Six boxes for the code, each takes one typed digit, and paste is off."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One field takes the whole code; \"Send me a link\" stands under it."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " paste is blocked, or a puzzle stands in the way `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " managers and paste work, the password can be shown, and one other way is offered `[derived]`."],
      .rung false 10 "10 — ✓" [.text " a person who comes back is in with one touch `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): the door of the product."] } ]
  gap := [""]
}

def FORM_16 : Rule := {
  id := .FORM_16
  title := "Enter does what the field expects"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " In a field of one line, Enter sends the form. In a field of several lines, Enter makes a new line, and the command key with Enter sends. While signs are being composed, Enter only confirms them."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "vercel-labs/web-interface-guidelines (MIT): Enter sends from a field of one line; a field of several lines keeps Enter for itself."],
      .bullet [.text "nextlevelbuilder/ui-ux-pro-max-skill (MIT): Enter that confirms a composed sign never sends."],
      .bullet [.text "Mechanism: people press Enter without a look. One wrong meaning sends half a message, or does nothing."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Press Enter in each field of one line: the form is sent. Press it in each field of several lines: a new line. A message field may send with Enter when it says so beside it and Shift with Enter makes a new line. Type a word with a Japanese or Chinese input and confirm it with Enter: nothing is sent."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Enter does nothing in the search field, and sends the half-written note."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Enter starts the search; in the note it makes a new line, and the keys that send stand beside the button."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " Enter sends unfinished text, or does nothing in a form of one field `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " Enter has its usual meaning in each field, and composed signs are never sent by accident `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the meaning of Enter is shown wherever it differs from the usual one `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): small, and met many times a day."] } ]
  gap := [""]
}

def FORM_17 : Rule := {
  id := .FORM_17
  title := "The message field stands at the foot of a conversation"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " In a conversation, the field where a person writes stands at the foot of the screen, and its send act and tools stand at its right end."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: the field stands at the foot on ", .num .source "32", .text " of ", .num .source "35", .text " (", .num .source "91%", .text ") of the conversation screens read, and its icon buttons stand at the right on ", .num .source "33", .text " of ", .num .source "35", .text " (", .num .source "94%", .text "). ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*"] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the writing field. It touches the bottom edge. Its send act is the last piece. Count the screens where it stands elsewhere: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A writing field at the top of a conversation."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The field at the foot with the send act at its right end."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the field stands at the top or in the middle."],
      .rung false 5 "5 — THRESHOLD:" [.text " the field stands at the foot."],
      .rung false 10 "10 — ✓" [.text " + it stays in view when the keyboard opens."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "forms-and-controls.md"
  blocks := [prose1, .rule FORM_1, .rule FORM_2, .rule FORM_3, .rule FORM_4, .rule FORM_5, .rule FORM_6, .rule FORM_7, .rule FORM_8, .rule FORM_9, .rule FORM_10, .rule FORM_11, .rule FORM_12, .rule FORM_13, .rule FORM_14, .rule FORM_15, .rule FORM_16, .rule FORM_17] }

end DesignRules.Lib.FormsAndControls
