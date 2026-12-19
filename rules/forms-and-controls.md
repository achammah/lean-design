# Forms & Controls

Input surfaces: field design, formats, defaults, hints, pickers. Pillars: 2, 3.

---

### FORM-1 — Fewest fields; absorb what the system can infer
**Rule.** Every added field taxes completion and decision quality; never ask for what the system already knows or can infer.
**Grounding.**
- Laws of UX (Postel, pp.55–56): each field spends a finite budget of attention, so surplus fields degrade the answers given to the necessary ones.
- Laws of UX (Tesler, p.107/p.108).; Tesler's own words: if many users each lose a minute a day to complexity an engineer could have removed, the engineer's convenience is paid for by the users — irreducible complexity must land somewhere, and the system is the cheaper place at scale.
- Laws of UX (p.110): Gmail's compose window fills the 'from' line and suggests the 'to' line from past emails
- Universal Principles (Performance Load, p.178): recall-and-retype is the high-load form; recognition and prefill are the low-load form.
**Objective test.** (a) Every field maps to a stated downstream consumer of the data at submission time; a field with no consumer is removed. (b) Data the system already holds from the same session/account (billing address, prior contacts, account email) is never re-asked without prefill/"same as above" — script-auditable: does the shipping form pre-check "same as billing", or leave two blank address blocks? (c) Performance-load count: distinct values the user must recall from memory across the flow — target 0 (the system surfaces them, e.g. a dropdown of previously-used addresses).
**✗ WRONG.** A 9-field signup including a phone number nothing in the product uses; checkout presents billing and shipping as two fully-blank forms back to back with no "same as billing" checkbox.
**✓ RIGHT.** Email + password only; My shipping information is the same as my billing information pre-checked, collapsing the duplicate block; prior addresses offered as a one-click dropdown.
**Crop.** LU-19.
**Score (0–10).**
- **0** — fields with no downstream consumer AND already-held data re-asked as blank fields *(source: Laws of UX — Tesler's Law "inherent complexity"; Postel's Law; Refactoring UI "minimize the number of fields")*.
- **2** — every field arguably has a consumer, but ≥2 held values re-asked blank + several values need memory recall *(Laws of UX — Tesler; Miller/recognition-over-recall)*.
- **4** — ≤1 blank re-ask of held data; prefill exists but inconsistent *(Refactoring UI — good defaults)*.
- **5 — THRESHOLD:** no consumer-less field, no held data shown blank (all prefilled/defaulted) *(Universal Principles — Performance Load; Refactoring UI — good defaults)*.
- **6** — + ≤1 value still requires memory recall; rest via dropdown/autofill *(Laws of UX — recognition over recall)*.
- **7** — + zero recall load *(Designing Interfaces — autocompletion/pickers, Ch.10)*.
- **8** — + all genuinely-optional data marked optional, never required *(Designing Interfaces — Structured Format; required-field marking)*.
- **9** — + optional data deferred past the gating action *(Laws of UX — progressive disclosure; Designing Interfaces — Ch.10)*.
- **10** — + provably minimal set; no field a reviewer could remove/merge *(Refactoring UI — minimize fields; Krug — "omit needless words")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Laws of UX (Postel: high; Tesler: high) and Universal Principles (Performance Load: high) agree.

### FORM-2 — Forgiving vs structured format: pick by real-world variability
**Rule.** Variable-format data (names, dates across locales, places, phones) gets one forgiving field interpreted intelligently and echoed back canonically; genuinely fixed universal shapes (a 4-digit code) get segmented structured entry. Either misapplied creates friction.
**Grounding.**
- Designing Interfaces (Forgiving Format, pp.477–478): the parsing burden belongs to software, not to the person with the goal.
- Designing Interfaces (p.481): Google Calendar accepts "Saturday 7/20", "20/7/2019", "7/20", all correctly parsed and "echoed back... in the appropriate format" — the canonical echo confirms interpretation without forcing canonical entry.
- Designing Interfaces (Structured Format, p.482): use only when the format is familiar and well defined and users will not need to deviate from it; avoid it for data whose preferred format varies by user or country — and structure pays off where it applies, since it is easier to check several short strings than one long one..
**Objective test.** Classify each field's data by real-world format variability: legitimately varies across users/locales (names, regional dates, international phones) → one forgiving field is required; a segmented rigid field here = fail. Genuinely invariant (4-digit SMS code, 16-digit card number) → structured segments with auto-advance; a single free box here forfeits the transcription-error reduction short segments give. Forgiving fields echo the interpreted canonical value back.
**✗ WRONG.** Rigid First/Middle/Last boxes breaking single-name and compound-name cultures; one free box for a 16-digit card number.
**✓ RIGHT.** One "Full name" field the software doesn't segment; the 4-digit SMS code as 4 auto-advancing structured boxes.
**Crop.** DI-20.
**Score (0–10).**
- **0** — a field whose real-world format legitimately varies (name, date, phone) is forced into rigid segmented boxes, OR a genuinely fixed-shape field (4-digit code) is left as one unstructured free box *(source: Designing Interfaces — Forgiving Format p.477–478; Structured Format p.482)*.
- **2** — correct pattern family used for most fields, but ≥2 fields remain misapplied (a rigid split or an unstructured fixed-shape field) *(Designing Interfaces p.477–482)*.
- **4** — ≤1 misapplied field remains; forgiving fields exist but don't echo the parsed value back *(Designing Interfaces p.481, Fig. 10-5 mechanism)*.
- **5 — THRESHOLD:** every field's format matches its real-world variability — forgiving for variable data, structured for truly fixed/universal data — with zero misapplied instances *(Designing Interfaces p.477–478, 482)*.
- **6** — + structured fixed-shape fields use auto-advance segments *(Designing Interfaces Ch.10 structured-format pattern)*.
- **7** — + every forgiving field echoes the interpreted canonical value back to the user *(Designing Interfaces p.481, Google Calendar echo)*.
- **8** — + echo verified correct against ≥3 known real-world format variants (e.g. "Saturday 7/20", "20/7/2019", "7/20") *(Designing Interfaces p.481)*.
- **9** — + both patterns applied side by side with no visual inconsistency between them in the same form *(Designing Interfaces Fig. 10-6)*.
- **10** — + full Fig. 10-6 standard: un-segmented full-name forgiving field and 4-box auto-advancing SMS code both present and behaving correctly, zero misapplied fields anywhere on the surface *(Designing Interfaces p.477–482)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Designing Interfaces: high ("direct international-usability failure" in either direction).

### FORM-3 — Liberal validation; never call valid-but-unusual input "wrong"
**Rule.** Accept and normalize input variance (hyphens, apostrophes, short names, non-US formats, spelled numbers where unambiguous); a blunt "invalid" for reasonable input is the software's rigidity blamed on the user.
**Grounding.**
- Laws of UX (Postel, p.56): the liberal-input half of the robustness rule: send strictly, accept liberally (RFC 793, quoted pp.53–54).
- About Face (p.644). Design principle: "Make errors impossible." — the book's worked example is parsing "nine" typed into a numeric field instead of rejecting it: the error class is eliminated by interpretation, not policed by dialogs.
**Objective test.** Per constrained field, run ≥5 known-valid edge-case strings (O'Brien-Smith, 2-letter surnames, hyphenated phones, non-US postcodes, either name ordering per locale): all accepted or normalized, zero rejections. Error-copy check: no validation message asserts the input is "wrong"/"invalid" without also stating the expected form. Trivially-correctable formatting (spaces, hyphens in a phone) is stripped, never bounced.
**✗ WRONG.** "Invalid name" on O'Brien-Smith; a 2-letter surname rejected outright; a blocking dialog for a phone typed with hyphens.
**✓ RIGHT.** Apostrophes/hyphens/short names accepted; non-digits silently stripped from the phone; "nine" parsed as 9.
**Crop.** none.
**Score (0–10).**
- **0** — over-collects (fields with no stated downstream use) AND bluntly rejects valid-but-unusual input (e.g. "Invalid name" on O'Brien-Smith) with no stated expected format *(source: Laws of UX — Postel p.53–56; About Face p.644)*.
- **2** — field count reasonable, but validation still bluntly rejects 1–2 known-valid edge-case strings (hyphenated name, non-US postcode) without stating the expected format *(Laws of UX — Postel p.56)*.
- **4** — ≤1 rejection remains among ≥5 tested edge strings; error copy occasionally still silent on the expected format *[derived — interpolated between Laws of UX Postel's 3 and 5-6 bands]*.
- **5 — THRESHOLD:** passes the 3-part test — every field maps to a stated necessary use; ≥5 known-valid edge-case strings per constrained field (hyphens/apostrophes, non-US formats, locale name ordering) all accepted or normalized; no error message asserts "wrong"/"invalid" without also stating the expected format *(Laws of UX — Postel p.53–56)*.
- **6** — + trivially-correctable formatting (spaces, hyphens in a phone) is stripped silently in every constrained field, never bounced *(Laws of UX — Postel, liberal-input half of RFC 793)*.
- **7** — + unambiguous non-canonical input (e.g. "nine" typed into a numeric field) is interpreted and accepted with no confirm step *(About Face p.644 — "make errors impossible")*.
- **8** — + genuinely optional data is deferred past the gating action rather than gating the initial submission *(Laws of UX — Postel p.55–56)*.
- **9** — + zero rejections found across an expanded probe of ≥8 known-valid strings per field *(Laws of UX — Postel p.56, own extension)*.
- **10** — + matches the Face-ID standard: the system absorbs the input-format burden almost entirely (biometric auth, autofill, near-zero manual constrained entry) rather than merely tolerating a wide input range *(Laws of UX — Postel p.56)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Laws of UX: high (directly gates task completion; concretely testable with edge strings).

### FORM-4 — Hints and prompts that survive typing
**Rule.** Fields whose content/format isn't obvious get a small hint OUTSIDE the empty control (≥2pt smaller than the label, never 1pt); a placeholder shows an example value where the user types, never an instruction, and never serves as the field's ONLY identity — a floating or static label persists after fill.
**Grounding.**
- Designing Interfaces (Input Hints, p.489).; sizing: make the hint font about two points smaller than the label's, since one point looks like a mistake; and the external hint leaves the control blank, so the user must consider the question and cannot skip a field that looks filled in.
- Designing Interfaces (Input Prompt, p.494): but it vanishes on focus, so identity needs a label; floating labels stay on screen after focus (p.495): the vanishing-identity problem was "formerly a huge drawback of input prompts."
**Objective test.** Hint font ≤ (label − 2pt), positioned outside the control; the field itself renders visibly empty (no simulated pre-fill inside the box). For any field identified by placeholder alone: after filling, can the user still tell what the field was without deleting their entry? No = fail; pass requires a floating label or an adjacent static label. Placeholder wording: read each placeholder; a verb phrase ("Enter your email") = flag; an example value ("name@company.com") passes.
**✗ WRONG.** A hint at label size sitting inside the box (reads pre-filled, gets skipped); "Enter your phone number" as placeholder-only identity, unrecoverable once typed over. Placeholder "Enter your email address".
**✓ RIGHT.** A small grey example two points under the label size, box visibly empty; "Phone number (optional)" floating up to a small persistent position on focus so the user can still refer to it without having to remember it. Label "Email", placeholder "name@company.com".
**Crop.** DI-22.
**Score (0–10).**
- **0** — hint text sits at label size inside the control (reads pre-filled, gets skipped), OR a placeholder is the field's ONLY identity with no label fallback *(source: Designing Interfaces — Input Hints p.489; Input Prompt p.494–495)*.
- **2** — hint is visually distinct but only 1pt smaller than the label (it reads as a mistake rather than a deliberate change, p.489); or a label exists but is visually so subordinate it's easy to miss.
- **4** — hint ≥2pt smaller and outside the control for most fields but ≥1 field still fails; a floating/static label covers most placeholder-identified fields but ≥2 remain placeholder-only *[derived — interpolated between Designing Interfaces Input Hints' 3 and 5-6 bands]*.
- **5 — THRESHOLD:** hint ≥2pt smaller than the label, positioned outside the empty control, field itself renders visibly empty; every placeholder-identified field carries a floating or adjacent static label *(Designing Interfaces p.489, 494–495)*.
- **6** — + zero placeholder-only fields remain — post-fill identity always recoverable without deleting the entry *(Designing Interfaces p.495, floating-label mechanism)*.
- **7** — + hints appear only where the label alone is genuinely insufficient, never a decorative repeat of the label *(Designing Interfaces p.489)*.
- **8** — + the floating-label transition is smooth and the persisted label legible at small size *(Designing Interfaces p.494–495)*.
- **9** — + hints appear conditionally/dynamically only when a rule is actually unmet, not permanently displayed *(Designing Interfaces — Yelp password hint, Fig. 10-17)*.
- **10** — + full Gmail-grade pattern across every field on the surface: the example value guides typing, label persists post-fill, zero information loss at any state *(Designing Interfaces Fig. 10-15)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Designing Interfaces splits the pair: Input Prompt/floating label high, Input Hints med; high carried because the placeholder-only identity loss has direct data-entry-error consequences (noted).

### FORM-5 — Good defaults; never default the consequential
**Rule.** Prefill probable values from context — but never pre-decide sensitive/consent/high-stakes fields, and set every default to the option doing the most good and least harm for the user, not the business.
**Grounding.**
- Designing Interfaces (p.520): prefill from prior session/account/context — and by name, never leave marketing-email checkboxes selected by default; an always-correct default gets mentally skipped, which is exactly why consequential fields must stay explicit.
- Universal Principles (Nudge, p.170). The pension case makes the mechanism concrete: with automatic enrolment as the default, savings rates rise sharply while employees stay free to join, change plans or opt out — defaults steer outcomes at population scale while leaving choice free, so the default guideline is the option that "does the most good and least harm."
**Objective test.** Score every pre-selected option: does it serve the majority user's interest, or the vendor's? Consent/sensitive/financial-terms fields carry NO default — explicit choice required. Trivially inferable values (state from ZIP, same-as-billing) ARE defaulted; leaving them blank is the inverse failure.
**✗ WRONG.** A new-user privacy screen defaulting every data-sharing toggle ON; a pre-checked marketing opt-in; a blank state field beside a filled ZIP.
**✓ RIGHT.** Sharing defaults OFF with active opt-in; marketing unchecked; state auto-filled from ZIP and editable.
**Crop.** none.
**Score (0–10).**
- **0** — a pre-selected default serves the business over the user (e.g. all data-sharing toggles default ON) *(source: Universal Principles — Nudge p.170; Designing Interfaces p.520)*.
- **2** — some defaults favor the user, others favor the business, with no consistent policy *(Universal Principles — Nudge)*.
- **4** — every default favors the user except one consequential field (consent/financial-terms) still pre-decided *(Universal Principles — Nudge; Designing Interfaces p.520)*.
- **5 — THRESHOLD:** every pre-selected default is verifiably the option that does the most good/least harm for the majority AND no consent/sensitive/financial-terms field carries a default *(Universal Principles — Nudge p.170; Designing Interfaces p.520)*.
- **6** — + trivially inferable values (state from ZIP, same-as-billing) are defaulted and editable, never left blank *(own extension of the Nudge test; inverse-failure case)*.
- **7** — + every default remains changeable at the point of encounter, control visible on the same screen rather than buried in settings *(Universal Principles — Nudge, "free to join, change, or not join")*.
- **8** — + audited across ≥2 distinct flows/screens, not just the flagship one, with the same user-serving policy holding throughout *(own extension)*.
- **9** — + reversal requires zero extra navigation anywhere in the product *[derived — Universal Principles Nudge's 7-8 reversal-ease clause, tightened]*.
- **10** — + matches the pension-enrollment standard: defaults measurably improve outcomes at scale while leaving full behavioral freedom intact, with zero exceptions *(Universal Principles — Nudge p.170)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Universal Principles (Nudge): high.

### FORM-6 — Graduated, criterion-specific feedback on constrained input
**Rule.** Constrained inputs (password rules, formats) show incremental real-time feedback naming WHICH rule is met/unmet — graded in steps, per keystroke (the bar in ink, a colour only on the state that asks for an act: DATA-11 `[derived]`) — never a binary verdict at submit. The checklist ticks the met rules as the person types; an unmet rule turns into an error only once the field is left or the form submitted (ERR-2).
**Grounding.**
- Designing Interfaces (p.497).; mechanism: show a weak, medium or strong label, with colour help (red, yellow, green or blue) — and the conditional hint names the exact missing rule ("try adding a symbol... and letter", p.493).
- Laws of UX (negativity bias, p.74): the post-submit rejection is the negative peak users remember; per-keystroke feedback prevents it from ever occurring.
**Objective test.** Keystroke-timing check: feedback updates on every keystroke (or at latest blur) BEFORE any submit — an invalid value triggers a visible state change within one field interaction, no full-page submit required. The feedback names the specific unmet criterion (length, symbol, case), not a generic "invalid". A meter/message revealed only after a failed submit = fail regardless of how granular its criteria list is. The error colour and the error wording wait until the field is left or the form submitted; red at a keystroke while the person still types = fail (ERR-2).
**✗ WRONG.** Silence until "Create Account", then a page reload with a red banner "Password does not meet requirements" — which rule failed is unstated.
**✓ RIGHT.** A live checklist ("One lowercase ✓ / One special character ✗ / 8 characters minimum ✗") updating per keystroke, strength bar filling in steps with its word ("weak", "fair", "strong"), in ink, the alert colour only once the field is left while the password is still too weak to submit.
**Crop.** LU-16, DI-05.
**Score (0–10).**
- **0** — no feedback until Submit; a single generic "invalid" message names no specific unmet rule *(source: Designing Interfaces p.497; Laws of UX — negativity bias p.74)*.
- **2** — feedback appears on blur only (not per-keystroke), or names criteria only partially *(Designing Interfaces p.497; Laws of UX p.74)*.
- **4** — feedback live per-keystroke but only names some rules, the rest collapsed into a generic message; no graduated state *[derived — interpolated between Designing Interfaces/Laws of UX 3 and 5-6 bands]*.
- **5 — THRESHOLD:** feedback updates on every keystroke (or at latest blur), before any submit, and names each specific unmet criterion (length/symbol/case) individually *(Designing Interfaces p.497, 493; Laws of UX p.74)*.
- **6** — + a graduated state (≥3 steps, each with its word; the bar in ink, a colour only on the step that blocks the submit `[derived]`) reinforces the text *(Designing Interfaces p.497)*.
- **7** — + zero post-submit reveal anywhere: no constrained field shows its rules for the first time after a failed submit *[derived — Laws of UX negativity-bias p.74 mechanism, made explicit]*.
- **8** — + the itemized checklist format applies consistently across every constrained field on the surface, not just password *[derived — Designing Interfaces p.497 pattern generalized product-wide]*.
- **9** — + the negative-peak state (post-submit rejection) is structurally impossible to encounter, given the live-feedback design *(Laws of UX — negativity bias p.74)*.
- **10** — + full Mailchimp/Yelp-grade meter: live per-keystroke itemized checklist plus graduated strength bar simultaneously, zero generic messaging anywhere *(Designing Interfaces Fig. 10-21; Laws of UX p.74)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Designing Interfaces: high; Laws of UX (negativity bias): medium-high (noted) — majority high.

### FORM-7 — Control conventions carry semantics
**Rule.** Squares = independent toggles, circles = exclusive choice — never swapped for style; required-vs-optional marked by ONE consistent convention product-wide, marking the SMALLER set; autocompletion defaults to "no", never overrides typing, and drops repeatedly-rejected suggestions.
**Grounding.**
- About Face (pp.594–597). Radios "are almost always round" for the same reason — shape IS the learned semantic signal.
- Designing Interfaces (pp.473–475): three valid conventions, one of them count required against optional fields and label only the smaller group; authority cited, p.475.
- Designing Interfaces (p.505): default to no completion unless the user opts in, and stop offering completions the user has repeatedly rejected. [flagged in the extract as needing re-verification at p.505]
**Objective test.** (a) Classify each selection control by semantics: mutually-exclusive rendered round, independent rendered square; any inversion = fail. (b) Marking-the-smaller-set procedure: per form, count required vs optional fields; exactly one of the three conventions applies product-wide, on the minority set — asterisks on one form and nothing on the next = fail. (c) Autocomplete: typing straight through a suggestion never costs an extra deletion keystroke; a suggestion rejected ~3 times no longer appears.
**✗ WRONG.** Square checkboxes for a pick-one shipping method and round buttons for multi-select add-ons; a red asterisk on one signup form, nothing on the next; an autocomplete that overwrites what's typed.
**✓ RIGHT.** Round radios for pick-one, square checkboxes for add-ons; a uniform "(optional)" on the two minority optional fields; suggestions accepted only by explicit action, default "no".
**Crop.** AF-02.
**Score (0–10).**
- **0** — shape convention inverted (a mutually-exclusive group rendered as square checkboxes, or vice versa), OR no required/optional marking convention exists, or it's inconsistent across forms *(source: About Face p.594–597; Designing Interfaces p.473–475)*.
- **2** — one shape/semantics mismatch found in an otherwise-correct product; OR one convention is used product-wide but marks the LARGER set *(About Face p.594–597; Designing Interfaces p.473–475)*.
- **4** — zero shape mismatches AND one consistent convention marking the smaller set, but autocomplete overrides typed input or has no "default to no" behavior *[derived — interpolated between About Face/Designing Interfaces 3 and 5-6 bands]*.
- **5 — THRESHOLD:** radio-class controls are round, checkbox-class controls are square, with zero inversions; one consistent required/optional convention is applied product-wide, marking the minority set *(About Face p.594–597; Designing Interfaces p.473–475)*.
- **6** — + zero ambiguous/hybrid shapes anywhere (diamond, circular checkbox) *(About Face p.594–597)*.
- **7** — + the convention/legend is explained once clearly near the form top (e.g. "* Required") *(Designing Interfaces p.475)*.
- **8** — + autocomplete defaults to "no," typing straight through a suggestion costs zero extra keystrokes, and never overwrites typed input *(Designing Interfaces p.505)*.
- **9** — + a suggestion rejected roughly 3 times stops appearing *(Designing Interfaces p.505)*.
- **10** — + fully audited across the entire product: every form and every selection control matches shape semantics, the identical minimal-noise required/optional convention, and mannered autocomplete, with zero exceptions *(About Face p.594–597; Designing Interfaces p.473–475, 505)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — About Face (shape convention): med; Designing Interfaces (required marking): med.

### FORM-8 — Pickers: compact trigger, well-designed panel; conventions are a floor
**Rule.** Heavy selection UI collapses behind a compact chooser, but the expanded panel obeys full layout/grouping/hierarchy law; subset-building from a large source shows source AND destination simultaneously; and the textbook rendering of a component (bare radio list, plain link-stack dropdown) is a default to challenge, not a law. An option that changes how a thing looks changes its preview, and a date range picker keeps its shape while it works.
**Grounding.**
- Designing Interfaces (Ch.10, Drop-down Chooser + List Builder): the chooser hides a rich panel behind a compact trigger; the List Builder keeps source and destination visible together — a modal reopened per pick fails the visibility-of-both-sides need.
- Refactoring UI (pp.241–246).; on tables: a column that need not be sortable can merge with a related one to gain hierarchy — the mechanism is that the component's semantic role, not its browser-default rendering, is the constraint.
**Objective test.** Popover/chooser panels pass the same audits as full screens (one primary action, grouped content, no cramped scroll-dump). Multi-select from a catalog: both source and destination lists visible at once — a reopened modal per item = fail. Dropdown for a feature-rich nav: single-column plain-link stack with zero icons/subtext is the default to challenge (sectioned multi-column with icons+descriptions tested against it). Tier/plan pickers of ≤5 mutually-exclusive options: selectable-card treatment considered vs bare circle+label radios. Pickers: (1) click each swatch: the preview changes, and every offered option appears at least once. (2) A date range is one control with grouped presets; "Custom" opens one month of 6 fixed rows, shows the day count, and its Apply waits for both ends; switching months changes no height.
**✗ WRONG.** A 9-link flat text dropdown for a rich feature nav; assigning from a 50-item catalog via a modal reopened per item; four pricing tiers as a vertical stack of radio circles. A colour picker whose swatches leave the product photo unchanged.
**✓ RIGHT.** A two-column icon+description menu with a separated docs section; a source/destination two-pane builder; four horizontally-arranged plan cards, the selected one marked by colored border + checkmark. Each swatch recolours the photo.
**Crop.** RU-11, DI-21.
**Score (0–10).**
- **0** — a feature-rich element defaults to its textbook plainest form with zero richer treatment (flat link-stack dropdown, bare radio circles for a tier picker), OR a large-catalog subset builder requires a modal reopened per item *(source: Refactoring UI p.241–246; Designing Interfaces Ch.10 Drop-down Chooser + List Builder)*.
- **2** — a partial attempt exists (icons added but still single-column; both lists reachable but the destination requires navigation to inspect) *(Refactoring UI p.241–246)*.
- **4** — the richer treatment or two-pane builder is present in at least one instance but applied inconsistently elsewhere on the surface *(Refactoring UI p.241–246, threshold-adjacent band)*.
- **5 — THRESHOLD:** each chooser/popover panel passes the same screen-level audits (one primary action, grouped content, no cramped scroll-dump); subset-building shows source AND destination simultaneously *(Refactoring UI p.241–246; Designing Interfaces Ch.10)*.
- **6** — + heavy selection UI collapses behind a compact trigger whose closed state shows the current selection *(Designing Interfaces Ch.10 Drop-down Chooser)*.
- **7** — + richer, purpose-fit treatment (sectioned multi-column icon+description menu; selectable cards) is applied consistently everywhere the pattern recurs, not just one instance *(Refactoring UI p.241–246)*.
- **8** — + the trigger's collapsed state legibly previews the current selection without requiring an open *[derived — Designing Interfaces Ch.10 Drop-down Chooser mechanism, tightened]*.
- **9** — + panel audits pass with zero violations across every popover on the surface *[derived — Refactoring UI p.241-246 audit generalized product-wide]*.
- **10** — + matches the ✓ examples fully: a two-column icon+description menu with a separated docs section, a source/destination two-pane builder, and horizontally-arranged plan cards with clear selected-state marking, with zero textbook-default instances remaining *(Refactoring UI p.241–246; Designing Interfaces Ch.10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** low (1) — Refactoring UI (question inherited conventions): low (polish opportunity, rarely the primary defect).

### FORM-9 — Progressive enhancement; custom-styled but honest controls
**Rule.** Core input works for every modality and capability level FIRST; richer interaction layers on where supported and never gates the baseline. Style browser defaults into the brand — without breaking learned control shapes. A control is built from the standard components of the platform `[derived]`: a drawn control that those components cannot produce is a drawing, not a control; a control is never re-invented for flavor, and one control looks the same on every screen (CRAFT-3).
**Grounding.**
- Laws of UX (p.58): progressive enhancement starts from access to basic content and function for all users, then adds style and interaction layers — explicitly contrasted with graceful degradation, which starts with the advanced platform and supplies a fallback: floor-up vs ceiling-down.
- Laws of UX (pp.58–59): the baseline search box works for everyone, assistive technology included; voice support adds a layer when detected.
- Refactoring UI (p.222): brand the state, keep the shape semantics (FORM-7).
**Objective test.** Disable JavaScript and advanced APIs (voice, geolocation) in a test pass: the core task (search, submit, read) still completes; only enhancement layers (mic icon, animations) may vanish — a disabled input pending a JS bundle = fail. Custom-styled controls keep square/round semantics and native accessibility (focus, keyboard, screen-reader roles) while carrying brand color. `[derived]` Each control of a designed screen names the standard component it is built from (button, select, tabs, table with sortable heads, stepper); a control with no such base, invented for its look = flag; the same control drawn two ways on two screens = fail. `[derived]` A scrollbar is themed in colour only: its thumb and track may take colours of the palette (CRAFT-5). A scrollbar that the page changes in width, hides or replaces with a drawn thumb = fail; a system scrollbar that hides itself at rest is not this case.
**✗ WRONG.** A search input rendered disabled with "please enable JavaScript" until a bundle attaches; default browser-blue checkboxes in a purple-brand product — or worse, rebuilt divs losing keyboard access; a date range drawn as a curved dial that no component of the platform can produce.
**✓ RIGHT.** A plain submittable HTML form that gains a mic icon on capability detection; brand-purple selected states inside standard square checkboxes; the date range is the platform's two-field picker in the brand's color, the same on every screen.
**Crop.** none.
**Score (0–10).**
- **0** — core functionality (search, submit, read) is entirely gated behind a JS bundle/advanced API — a disabled input showing "please enable JavaScript" *(source: Laws of UX p.58)*.
- **2** — core function works without JS/advanced APIs but degrades to a confusing or broken (unstyled/mislabeled) state rather than a clean baseline *(Laws of UX p.58)*.
- **4** — baseline completes cleanly but ≥1 non-enhancement (baseline) element is also lost when capabilities are disabled.
- **5 — THRESHOLD:** with JS and advanced browser APIs (voice, geolocation) disabled, the core task (search/submit/read) still completes; only enhancement-layer elements (mic icon, animations) disappear *(Laws of UX p.58–59)*.
- **6** — + the baseline is not merely functional but genuinely usable (properly styled, screen-reader accessible) with zero enhancement layer present *(Laws of UX p.58–59)*.
- **7** — + custom-styled controls keep native square/round shape semantics AND native accessibility (focus, keyboard, screen-reader roles) intact *(Refactoring UI p.222; own extension of FORM-7's shape law)*; every control is built from a standard component of the platform and looks the same on every screen *([derived])*.
- **8** — + selected/checked states carry a brand color rather than raw browser defaults, without breaking shape semantics *(Refactoring UI p.222)*.
- **9** — + verified across ≥2 disabled-capability combinations (JS off; JS+geolocation off; JS+voice off) with identical baseline completion each time.
- **10** — + matches the voice-search standard: a plain fully-functional HTML form works with zero JS, richer capability layers on only when detected, no baseline ever gated, brand-styled throughout *(Laws of UX p.58–59)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Laws of UX: medium (high only for public/accessibility-critical surfaces); Refactoring UI (default touches): low — carried med, noted.

### FORM-10 — Repetition deserves a macro
**Rule.** A multi-step sequence repeated across many objects gets record-once/replay-many (nameable, saveable, parameterizable, batch-applicable); identical per-record click-liturgy is kinematic load the system should absorb — and fewer manual repetitions = fewer slips.
**Grounding.**
- Designing Interfaces (pp.425–426).; beyond speed, macros cut the chance of slips and oversights — each manual repetition is another exposure to error.
- Designing Interfaces (pp.426–427): per Photoshop's Batch, the user processes very many files automatically, saving manual effort.
- Universal Principles (Performance Load, p.178): kinematic load counts discrete physical actions; a replay mechanism collapses N×steps to one invocation.
**Objective test.** A sequence performed identically on ≥5 objects in a session with no record/replay/batch route = a macro gap. If a mechanism exists, verify: (a) nameable and saveable for reuse across sessions; (b) parameterizable where the target varies per invocation; (c) batch-applicable to many objects in ONE invocation. Kinematic count: total clicks/keystrokes for the N-object task should approach the 1-object cost, not N× it.
**✗ WRONG.** The same 6-step edit applied manually to 200 records — 1,200 opportunities for a slip.
**✓ RIGHT.** Record once as a named, saved action; apply to all 200 via one batch command.
**Crop.** DI-19.
**Score (0–10).**
- **0** — a task repeated identically on ≥5 objects across a session has no record-once/replay-many or batch mechanism *(source: Designing Interfaces p.425–427; Universal Principles — Performance Load p.178)*.
- **2** — a macro/record feature exists but must be replayed one object at a time, no batch application *(Designing Interfaces p.425–427)*.
- **4** — record/save/replay exists and is nameable, but parameterization or batch application is missing *[derived — interpolated between Designing Interfaces' 3 and 5-6 Macro bands]*.
- **5 — THRESHOLD:** a record-once/replay mechanism exists AND supports naming/saving for reuse across sessions *(Designing Interfaces p.425–427)*.
- **6** — + batch application to many targets in a single invocation *(Designing Interfaces — Photoshop Batch, Fig. 8-30)*.
- **7** — + the macro is parameterizable where the target varies per invocation, not just literal replay *(Designing Interfaces p.426–427)*.
- **8** — + kinematic count for the N-object task is ≤2× the 1-object cost *(Universal Principles — Performance Load p.178)*.
- **9** — + parameterized batch macros apply across folders/collections, not just a single selected set *(Designing Interfaces p.426–427)*.
- **10** — + matches the ✓ Photoshop Batch standard: record once as a named, saved, parameterizable action applied to all objects via one batch command, kinematic count approaching the 1-object cost *(Designing Interfaces p.425–427; Universal Principles — Performance Load p.178)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Designing Interfaces: med (high value in power-user/bulk tools, n/a elsewhere); Universal Principles (Performance Load): high — med carried as the direct owner, noted.

### FORM-11 — Fill-in-the-blanks: self-explanatory, but a localization trap
**Rule.** Embedding controls as blanks in a prose sentence makes rules/conditions self-explanatory — but comprehension then depends on word order, so multilingual products need a per-language layout plan, not string swaps.
**Grounding.**
- Designing Interfaces (p.485): the sentence frame supplies the semantics no label could.
- Designing Interfaces (p.486), the explicitly flagged gotcha: it becomes hard to localise, since comprehension depends on natural word order, a non-starter for some international products — the very mechanism that makes it self-explanatory (natural word order) is what breaks under translation.
**Objective test.** For any sentence-embedded control in a product shipping in ≥2 languages: a documented per-target-language control-reorder plan exists (layout rebuilt per language's word order, translator-reviewed), or the pattern is swapped for conventional labeled fields. Straight string substitution into the English control order = fail.
**✗ WRONG.** English mid-sentence blanks string-swapped into an SOV language — the localized rule-builder reads as broken nonsense.
**✓ RIGHT.** The rule-builder's layout rebuilt per language word order with translator involvement — or, where that cost is a nonstarter, labeled fields instead.
**Crop.** DI-21.
**Score (0–10).**
- **0** — sentence-embedded controls in a multilingual product with NO plan for reordering per target-language word order *(source: Designing Interfaces p.485–486)*.
- **2** — used appropriately for a single-language/non-localized product but reads awkwardly or ambiguously as a sentence *(Designing Interfaces p.485–486)*.
- **4** — reads naturally in the base language; product ships in ≥2 languages but the reorder attempt exists without translator review *[derived — interpolated between Designing Interfaces' 3 and 7-8 Fill-in-the-Blanks bands]*.
- **5 — THRESHOLD:** controls read as a natural, unambiguous prose sentence for rule/condition-building; for products shipping in ≥2 languages, a documented per-target-language control-reorder plan exists, or the pattern is swapped for labeled fields *(Designing Interfaces p.485–486)*.
- **6** — + every blank is visibly an editable control at rest, not mistakable for static text *[derived — Designing Interfaces general affordance principle applied to this pattern]*.
- **7** — + the localization plan is translator-reviewed, not just an internal reorder attempt *(Designing Interfaces p.486)*.
- **8** — + verified across every sentence-embedded control on the surface, not just one instance *[derived — Designing Interfaces p.485-486 pattern generalized product-wide]*.
- **9** — + zero blanks discoverable only on hover — affordance is unambiguous everywhere *[derived — Designing Interfaces general affordance principle applied to this pattern]*.
- **10** — + matches the full Excel-grade rule builder standard: natural reading in the base language, verified localization rebuild (not string-swap) for every target market *(Designing Interfaces Fig. 10-10, p.485–486)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** low (1) — Designing Interfaces: low-med (rule-builder-specific, n/a elsewhere; severity high only when localization is ignored) — low carried, noted.

### FORM-12 — Field mechanics
**Rule.** Each field asks for the right keyboard and autofill, accepts paste, and never makes the phone zoom.
**Grounding.** Outside sources, no book: impeccable, taste-skill, the Emil Kowalski skills and the Vercel agent skills; the field type picks the keyboard and the password manager, and a small font makes the phone zoom.
**Objective test.** (1) Each field has its `type`, `inputmode`, `autocomplete` token and a real `name`; a phone field as plain text = fail. (2) Spellcheck is off on emails, codes and usernames. (3) No field blocks paste, passwords included. (4) Inputs, selects and textareas are 16px or more on a touch screen. (5) Clicking a label focuses or toggles its control; a checkbox and its label are one hit area with no gap. (6) At most one autofocus per page, and none on touch. (7) A form is one column under 640px. (8) `autocomplete="off"` only on search, filter and one-off fields (FORM-1).
**✗ WRONG.** A phone field that opens the full keyboard, blocks paste and zooms the page.
**✓ RIGHT.** A `tel` field, paste allowed, 16px text, its label clickable.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a field blocks paste, or a phone or email field opens the wrong keyboard.
- **5 — THRESHOLD:** every field has its type, input mode, autofill token and name, accepts paste, holds 16px on touch, and the form is one column under 640px.
- **10 — ✓** every label is a hit area, autofocus never fires on touch, and autofill is off only on search, filter and one-off fields.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** high (3): derived from outside sources; a wrong keyboard or a blocked paste stops the task.

### FORM-13 — Submit and failure keep the work of the person
**Rule.** A submit stays live until pressed, shows progress once, keeps everything typed on failure, and confirms only after the server answers.
**Grounding.** Outside sources, no book: impeccable, taste-skill and the Vercel agent skills; a form that loses its fields on a failure turns one error into lost work.
**Objective test.** (1) The submit button is never disabled at rest to hint at invalid input. (2) Pressed, it shows progress and blocks a second request: click 10 times fast, one request. (3) A status line shows after 300ms. (4) Force a server error: every field keeps its value. (5) Block the endpoint: no success text appears. (6) The confirmation repeats the verb and object of the button and says when the reply comes. (7) While it works, the submit button shows a spinner beside its label, or its label turns into the act in progress (Saving); it ignores a repeat click and stays focusable. Success is announced politely (A11Y-5); a failure moves focus to the first invalid field.
**✗ WRONG.** A greyed-out "Submit" that wipes the form on a timeout.
**✓ RIGHT.** "Send request" stays live; on a timeout the form keeps every field and says what failed.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a failed submit empties the form, or a success shows before the server answers.
- **5 — THRESHOLD:** the submit stays live at rest, sends one request under fast clicks, and every field keeps its value on a forced error.
- **10 — ✓** the confirmation repeats the verb and object of the button and says when the reply comes. the working button shows a spinner, keeps or turns its label, stays focusable and announces success politely *(source: jakubkrehel/skills, shadcn-ui/ui, vercel-labs/agent-skills)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** high (3): derived from outside sources; lost work is the costliest form failure.

### FORM-14 — The open keyboard hides nothing that is needed
**Rule.** With the keyboard of a phone open, the field in use, its message and the act that sends it stay in view. The act answers the first tap.
**Grounding.** Outside sources, no book:
- expo/skills (MIT): the field and the act stay above the keyboard, and a bar follows the keyboard frame by frame.
- emilkowalski/skills (MIT): a field at the foot moves up, since the view gets shorter.
- Mechanism: the keyboard takes about half of the glass. A person who cannot see the field or the act closes it, finds it, and opens it again.
**Objective test.** On the smallest phone that counts, open each form and stand in each field. The field, its label and its message are in view. The act is in view or one scroll away, and one tap sends: a first tap that only closes the keyboard = fail. A bar above the keyboard moves with it. Once in landscape too.
**✗ WRONG.** The last field and "Pay" lie under the keyboard.
**✓ RIGHT.** The form moves up; "Pay" stands right above the keyboard and works at the first tap.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a person types into a field that they cannot see `[derived]`.
- **5 — THRESHOLD:** field, message and act are in view with the keyboard open, in every form `[derived]`.
- **10 — ✓** the act, the next field and the fitting kind of keyboard are all within reach of the thumb `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3): on every phone form.

### FORM-15 — Signing in asks for no memory test
**Rule.** Signing in never depends on remembering or retyping alone. A password manager and paste work, the password can be shown, and one other way stands beside it: a key of the device, a link by mail, or an account that the person already has.
**Grounding.** Outside sources, no book:
- nextlevelbuilder/ui-ux-pro-max-skill (MIT): paste and password managers work, a way without a password is offered, and the password can be shown.
- addyosmani/web-quality-skills (MIT): a way that needs no memory test is offered.
- The accessibility standard of the web asks the same under "Accessible Authentication".
- Mechanism: a person who must copy a word letter by letter makes errors, and some cannot do it at all.
**Objective test.** Let a password manager fill the form: both fields take it. Paste into every field, the code field too: a code of six signs lands at one paste. The control that shows the password has a name and a state. There is a way in with no password. No puzzle and no "type the letters of this picture".
**✗ WRONG.** Six boxes for the code, each takes one typed digit, and paste is off.
**✓ RIGHT.** One field takes the whole code; "Send me a link" stands under it.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** paste is blocked, or a puzzle stands in the way `[derived]`.
- **5 — THRESHOLD:** managers and paste work, the password can be shown, and one other way is offered `[derived]`.
- **10 — ✓** a person who comes back is in with one touch `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3): the door of the product.

### FORM-16 — Enter does what the field expects
**Rule.** In a field of one line, Enter sends the form. In a field of several lines, Enter makes a new line, and the command key with Enter sends. While signs are being composed, Enter only confirms them.
**Grounding.** Outside sources, no book:
- vercel-labs/web-interface-guidelines (MIT): Enter sends from a field of one line; a field of several lines keeps Enter for itself.
- nextlevelbuilder/ui-ux-pro-max-skill (MIT): Enter that confirms a composed sign never sends.
- Mechanism: people press Enter without a look. One wrong meaning sends half a message, or does nothing.
**Objective test.** Press Enter in each field of one line: the form is sent. Press it in each field of several lines: a new line. A message field may send with Enter when it says so beside it and Shift with Enter makes a new line. Type a word with a Japanese or Chinese input and confirm it with Enter: nothing is sent.
**✗ WRONG.** Enter does nothing in the search field, and sends the half-written note.
**✓ RIGHT.** Enter starts the search; in the note it makes a new line, and the keys that send stand beside the button.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** Enter sends unfinished text, or does nothing in a form of one field `[derived]`.
- **5 — THRESHOLD:** Enter has its usual meaning in each field, and composed signs are never sent by accident `[derived]`.
- **10 — ✓** the meaning of Enter is shown wherever it differs from the usual one `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): small, and met many times a day.

### FORM-17 — The message field stands at the foot of a conversation
**Rule.** In a conversation, the field where a person writes stands at the foot of the screen, and its send act and tools stand at its right end.
**Grounding.** Measured, not derived from a book: the field stands at the foot on 32 of 35 (91%) of the conversation screens read, and its icon buttons stand at the right on 33 of 35 (94%). *(source: the real screens read for this library, counted by kind of part and by job of the screen)*
**Objective test.** Find the writing field. It touches the bottom edge. Its send act is the last piece. Count the screens where it stands elsewhere: there should be none.
**✗ WRONG.** A writing field at the top of a conversation.
**✓ RIGHT.** The field at the foot with the send act at its right end.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the field stands at the top or in the middle.
- **5 — THRESHOLD:** the field stands at the foot.
- **10 — ✓** + it stays in view when the keyboard opens.
**Weight.** low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit.
