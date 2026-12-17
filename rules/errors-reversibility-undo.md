# Errors, Reversibility & Undo

Prevention beats handling; reversibility beats confirmation. Pillars: 3.

---

### ERR-1 — Make errors impossible before making them polite
**Rule.** Most "errors" are the software's own rigidity (rejecting reasonable, out-of-sequence, or trivially-correctable input); the first-order fix is a design where the error can't happen — the error dialog is a last resort, never a normal pattern.
**Grounding.**
- *About Face*, p.641 "Most error dialogs stop the proceedings with idiocy." (p.643, p.644) Design principle: "Make errors impossible." (p.644) Mechanism: the error is a symptom of the app's brittleness, not the user's failure — the worked case is rejecting "nine" typed into a numeric field instead of parsing it (p.644, ref p.327); redesign the input handling and the whole error class disappears.
- *Designing Interfaces*, pp.477–478, Forgiving Format. Mechanism: the preventive input patterns (Forgiving Format, Good Defaults, structured entry, Ch.10) exist precisely to design the error away rather than announce it.
**Objective test.** Classify each shipped error dialog's trigger: (a) input the system could reasonably auto-correct or infer (number-words, typo'd formats, out-of-sequence-but-recoverable entry) → must be eliminated via smarter input handling — count category-(a) dialogs remaining, target 0; (b) genuinely invalid/dangerous/unrecoverable → may remain, held to ERR-3's copy checklist.
**✗ WRONG.** A form rejects a phone number typed as "555-123-4567" with a blocking dialog demanding digits only — the hyphens are trivially strippable, so the dialog exists only because the parser is lazy.
**✓ RIGHT.** The field silently strips non-digit formatting characters and accepts the input; no error dialog exists for that class of format variant.
**Crop.** AF-06.
**Score (0–10).**
- **0** — ≥3 shipped error dialogs fire on category-(a) triggers (input the system could auto-correct/infer: number-words, strippable formatting, out-of-sequence-but-recoverable) *(source: About Face p.644 "make errors impossible"; scoring #34 band-0)*.
- **2** — 1–2 category-(a) dialogs remain *(source: About Face p.644, scoring #34 band-3)*.
- **3** — 0 category-(a) dialogs remain among currently-shipped ones, but ≥1 sampled canonical-format field (phone/date/amount) rejects a common format variant *(source: Designing Interfaces pp.477–478, Forgiving Format)*.
- **5 — THRESHOLD:** 0 category-(a) dialogs remain AND every sampled canonical-format field accepts ≥2 common variants (hyphens/spaces/leading words/casing) without an error surface *(source: About Face p.644, scoring #34 band-5/6; Designing Interfaces pp.477–478)*.
- **6** — + no remaining dialog fires on arguably-recoverable input (all genuinely category-(b): invalid/dangerous/unrecoverable) *(source: About Face p.644)*.
- **7** — + remaining unavoidable errors are rare/deep in the flow, none within the first field interaction of a fresh session's primary flow *(source: About Face p.644, scoring #34 band-7/8)*.
- **9** — + input handling actively reconciles ambiguity (auto-strips/infers) rather than merely avoiding rejection — no dialog fires for that class at all *(source: About Face p.644, ✓ hyphens-silently-stripped case; scoring #34 band-9/10)*.
- **10** — provably zero avoidable-error surface product-wide, verified by testing every canonical-format field with ≥3 variants each, all accepted *[derived — About Face p.644 + Designing Interfaces pp.477–478 convergence]*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — About Face weights this high (top-line frustration signal, design-maturity measure).

### ERR-2 — Validate inline, co-located, as-you-go — modeless feedback over interruption
**Rule.** Validation appears next to the offending field, on the same screen, once the person leaves the field or submits, never while they are still typing in it — never a dismissed-to-fix modal, never a separate error page, never submit-only. More broadly: state the user needs (validity, unsaved changes, an impending consequence) surfaces as a persistent glanceable inline cue BEFORE commitment. A failed submit takes focus to the first invalid field, and one status line gives the count of fields to fix.
**Grounding.**
- *About Face:* "Provide modeless feedback to help users avoid mistakes." (p.653) The spell-check squiggle is the canon, p.331 The print-clipping dialog is the counter-case, p.653 Mechanism: continuous non-blocking cues let the user correct on their own schedule, before commitment, instead of being stopped after it.
- *Laws of UX (negativity bias)*, p.74. Mechanism: the post-submit rejection is the negative peak that dominates memory of the whole experience; inline validation before submit prevents the peak from ever occurring.
- *Designing Interfaces:* co-located error messages let the user read the message and make the form corrections easily (Ch.10 Error Messages). Mechanism: message-to-field distance is correction cost.
**Objective test.** (a) An invalid value triggers a visible state change once the field is left (blur), pre-submit, never at a keystroke while the person still types in it, and clears once the value is valid — no submit-and-reject cycle required. (b) No error is shown in a modal that must be dismissed to see the field, nor on a separate page requiring Back. (c) Each state-info class (validity, unsaved changes, out-of-range consequence) has a persistent inline cue — flag any class delivered exclusively via an interrupting dialog. (d) Type an invalid first character: no error shows until the field is left or the form submitted. (e) Submit with two errors: focus sits on the first invalid field, and one status line gives the count. (f) Leave a form with unsaved edits by a link, Back or a tab close: a prompt offers Stay and Leave. (g) Each hint and each error text is tied to its field by reference in the code, so a reader speaks it together with the control. The field is marked invalid while it fails and unmarked once fixed. A required field is exposed as required to assistive technology, by the native attribute plus one visible marker. An invalid or disabled field shows its state on two levels: the wrapper restyles the label and the helper text, while the control also exposes the state itself. An errored field draws its edge and ring in the danger colour and shows its message right under it. (h) A failed submit also yields one summary of all errors at the top, which states their count and links each item to its field; the summary may take focus, and the message at each field stays.
**✗ WRONG.** A password field silent until "Create Account" is clicked, then a full-page reload with a top banner listing errors far from their fields; clipping announced only after Print is pressed; an email field that turns red at the first keystroke.
**✓ RIGHT.** A live checklist ("One special character ✗ / 8 characters minimum ✗") ticking the met rules on every keystroke at the field, with no error colour until the field is left; red on the email field only after it is left, and on submit focus jumps to it with "2 fields need a fix"; a dotted printable-area guide always visible in the preview canvas.
**Crop.** LU-16, AF-09, AF-17.
**Score (0–10).**
- **0** — feedback only after a full submit-and-reject cycle (page reload, top banner far from field) *(source: Laws of UX p.74, #15 band-0; About Face p.653, print-clipping "too little too late")*.
- **2** — inline feedback exists but turns red mid-typing (at the first keystroke), or covers only some of the field's constraints *(source: Laws of UX p.74, #15 band-3)*.
- **3** — a persistent inline cue exists but is subtle/easy to miss, and an interrupting dialog still also fires redundantly *(source: About Face p.653, scoring #37 band-3)*.
- **5 — THRESHOLD:** an invalid value triggers a visible state change once the field is left or the form submitted, never mid-typing; a failed submit takes focus to the first invalid field; no modal-dismiss or separate page required to see the field; message co-located with it *(source: Laws of UX p.74, #15 band-5/6; About Face p.653, scoring #37 band-5/6; Designing Interfaces Ch.10, co-located error messages)*. each hint and error is tied to its field by reference, and the field is marked invalid and exposes whether it is required *(source: addyosmani/web-quality-skills, ibelick/skills, jakubkrehel/skills, nextlevelbuilder/ui-ux-pro-max-skill, shadcn-ui/ui, wshobson/agents)*.
- **6** — + itemized per-requirement pass/fail checklist, not a single binary valid/invalid toggle *(source: Laws of UX p.74, #15 band-7/8)*.
- **7** — + the cue is actionable in place (click/right-click fix, no navigation) *(source: About Face p.653, scoring #37 band-7/8)*.
- **8** — + every state-info class present (validity, unsaved changes, out-of-range/impending consequence) has a persistent glanceable inline cue; none delivered exclusively via an interrupting dialog *[derived — About Face p.653 mechanism generalized across state-info classes]*. a failed submit also yields a summary with the count, each item a link to its field *(source: addyosmani/agent-skills, addyosmani/web-quality-skills, nextlevelbuilder/ui-ux-pro-max-skill)*.
- **10** — continuous audit-as-you-go feedback across all classes — a live checklist of met rules, its errors held until the field is left, + always-visible preview guide — zero interrupting dialogs anywhere for this class of info *(source: About Face pp.331,653, scoring #37 band-9/10; Laws of UX p.74, #15 band-9/10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — About Face: high; Laws of UX: medium-high (majority high; LU's med-high noted).

### ERR-3 — Error copy: polite, illuminating, forward-moving
**Rule.** A necessary error never implies the user failed, states the real scope/impact, and offers at least one concrete way forward — never a bare OK that dumps the problem back. The message names the cause and the fix in the user's words `[derived]`: no "Oops", no "Something went wrong", no exclamation mark, and no error code before the sentence a person can act on. Each failure class has its own state and message, and a failed fetch is said once for the screen.
**Grounding.**
- *About Face*, p.647, p.648, p.330 Mechanism: the dialog is the application reporting on ITS failure to do its job — the copy must carry the application's accountability, not deflect it.
- *Universal Principles ("Readability")*, p.198 Mechanism: error copy must match the audience's reading level — plain but precise.
**Objective test.** Per remaining dialog, ALL three parts of the checklist: (1) zero fault-attributing language ("you entered", "invalid", "you must"); (2) explicit what-happened + consequence/scope statement; (3) ≥1 actionable option beyond a bare OK (retry, alternative, auto-fix applied). Any part missing = fail. `[derived]` Wording: the message leads with the cause and the fix; "Oops", "Something went wrong", an exclamation mark, or a code that leads the message = flag. Failure classes: force validation, signed out, no permission, not found, rate limited and server error; two classes sharing one generic message = flag. Block the network: one note for the screen, even with old data shown, never one per card.
**✗ WRONG.** "Invalid input. User must type xyz." + a single OK button — blames the user, illuminates nothing, offers no path forward. "Oops! Something went wrong (E-4012)." "Something went wrong" on every card for a 403.
**✓ RIGHT.** A message names the real cause, the consequence and a concrete way out: the save failed over the network, a copy is kept and syncs back when the connection returns with Save-as… and OK — real cause, consequence, and a concrete implemented solution. One note for the screen: "You lost access to this project." "Ask an admin."
**Crop.** AF-06.
**Score (0–10).**
- **0** — remaining error dialogs carry 0 of the 3 required elements (no-fault language, scope/consequence statement, actionable path) — blames the user, illuminates nothing, offers only bare OK *(source: About Face p.647, scoring #35 band-0)*.
- **2** — 1 of the 3 required elements present *(source: About Face p.647, scoring #35 band-3)*.
- **5 — THRESHOLD:** 2 of the 3 required elements present *(source: About Face pp.647–648, scoring #35 band-5/6)*.
- **7** — all 3 present: zero fault-attributing language, explicit what-happened + scope/consequence, ≥1 actionable option beyond bare OK *(source: About Face p.648, scoring #35 band-7/8)*.
- **8** — + sampled error copy's estimated reading level matches the product's stated audience — plain but precise, no meaning lost *(source: Universal Principles p.198, Readability)*; no message opens with "Oops", "Something went wrong", an exclamation mark or a code *([derived])*.
- **9** — + ≥1 dialog offers a default solution implemented inline (auto-retry plan, "Save as…" executed from the dialog itself) *(source: About Face p.648, scoring #35 band-9/10)*.
- **10** — every remaining dialog product-wide meets all 5 criteria with zero exceptions *[derived — About Face pp.647–648 + Universal Principles p.198, full-product extension]*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — About Face: high (fallback-quality gate for ERR-1's remainder); Universal Principles rates Readability med (noted, subordinate criterion only).

### ERR-4 — Do, don't ask: reversibility replaces routine confirmation
**Rule.** Replace routine confirmations and success alerts with confident action + undo. Habitual confirmations train click-through (crying wolf), so the one that matters gets dismissed by rote; success alerts announcing an explicitly-requested action interrupt for nothing.
**Grounding.**
- *About Face:* "Do; don't ask." / "Make all actions reversible." (p.652) On alerts, p.649, p.636 Mechanism: habituation — a dialog answered the same way every time stops being read, so it protects nothing while taxing everything; undo protects without asking.
- *Designing Interfaces*, p.432 Mechanism: safe exploration is the payoff of reversibility — confidence replaces interrogation.
**Objective test.** Per confirmation: measure/estimate the affirmative click-through rate; if ≥~90% of users click Yes/OK (a common + reversible action), remove it in favor of undo. Per success alert: if the action was (a) explicitly user-requested AND (b) already visually confirmed by the resulting state change, the alert is redundant — remove.
**✗ WRONG.** "Move to Recycle Bin?" fires on every delete of a trivially-restorable file; a "Saved successfully" modal requires dismissal after the user pressed Save.
**✓ RIGHT.** Instant delete, item visibly gone from the list (the state change IS the confirmation), plus a dismissible "Deleted report.pdf" toast with an Undo button for a few seconds.
**Crop.** AF-07.
**Score (0–10).**
- **0** — a common, easily-reversible action (delete-to-trash) triggers an "Are you sure?" confirmation every single time *(source: About Face p.652, scoring #36 band-0)*.
- **2** — the confirmation is present but only for a subset of reversible actions (inconsistent) *(source: About Face p.652, scoring #36 band-3)*.
- **5 — THRESHOLD:** no confirmation fires for actions where the historical/estimated affirmative-click rate would be ≥~90% — those actions are reversible via Undo instead *(source: About Face p.652, scoring #36 band-5/6)*.
- **7** — + redundant success alerts (announcing an already-visually-confirmed, explicitly user-requested action) are also removed *(source: About Face pp.649,652, scoring #36 band-7/8)*.
- **8** — + the state change is visible at the action point (item gone from the list, value updated in place) without opening another view *[derived — About Face p.652 mechanism; Designing Interfaces p.432, safe exploration]*.
- **9** — + every reversible destructive action that fires without confirmation has a working undo path (toast/menu/shortcut) verified to actually restore state *(source: About Face p.652; Designing Interfaces p.432)*.
- **10** — confident, immediate action + a lightweight dismissible Undo toast applied product-wide — zero cry-wolf confirmations, zero redundant success alerts anywhere *(source: About Face p.652, scoring #36 band-9/10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — About Face: high (top interruption-fatigue source).

### ERR-5 — Deliberate friction ONLY for the genuinely irreversible/high-stakes — with preview
**Rule.** Truly irreversible/external/high-stakes acts (submit a final decision, permanent delete, send, pay) get a perceptible commitment step: a realistic preview of the outcome BEFORE the commit, a non-routine confirmation, visible acknowledgment. Zero-ceremony completion of a grave act reads careless; too-instant completion even undermines trust. The confirmation names the object and the count, in its question and on its commit button ("Delete 12 files?" · "Delete 12 files") `[derived]`; "Are you sure?" names neither.
**Grounding.**
- *Designing Interfaces ("Preview")*, p.404, p.405 Mechanism: previews prevent errors at the only moment prevention is free — before commitment.
- *Laws of UX*, pp.127–128 A confirmation modal can add enough friction to trigger careful thinking and fewer mistakes (p.128) Mechanism: friction here is functional — it switches the user from automatic to evaluative processing exactly where a mistake is unrecoverable.
**Objective test.** Every irreversible action: (a) an outcome preview (what/scope/N-affected) visible before the commit control is pressed — a text-only restatement with no visual/data preview fails the bar for visually-unpredictable actions; (b) ≥1 explicit confirmation step (modal, re-type-to-confirm, paced review) between trigger and effect — the action must NOT complete on a single tap with zero intervening confirmation UI; (c) a visible completion acknowledgment after. `[derived]` (d) The title of the confirmation and its commit button both name the object and the count; "Are you sure?" with "Yes" or "OK" = fail (AFFORD-9). What the system can check by itself before such an act stands as a short list of named checks, and the act opens when the last one has passed `[derived]`.
**✗ WRONG.** "Delete account" firing silently and permanently on one tap; a bulk send with a bare "Are you sure?" and no recipient count or content preview.
**✓ RIGHT.** "This will notify 412 recipients. Preview below" with the rendered message → type-to-confirm → a visible sent state. A delete confirmation reads "Delete 12 files?" with the button "Delete 12 files".
**Crop.** DI-16, LU-21.
**Score (0–10).**
- **0** — no outcome preview exists AND the irreversible action completes on a single tap with zero confirmation UI *(source: Designing Interfaces p.404, scoring #20 band-0; Laws of UX p.127, #29 band-0)*.
- **2** — a "confirm" dialog exists but only restates the request in text, with no visual/data rendering of the outcome; or the confirmation is trivially dismissible (single "OK", no re-type/pause) *(source: Designing Interfaces p.404, scoring #20 band-3; Laws of UX p.128, #29 band-3)*.
- **5 — THRESHOLD:** a realistic rendering of the outcome (thumbnail/sample/summary reflecting real data, incl. scope such as N-affected/recipient count) is visible before the commit control fires, AND every irreversible/high-stakes action requires ≥1 explicit confirmation step (modal, re-type-to-confirm, paced review) between trigger and effect *(source: Designing Interfaces pp.404–405, scoring #20 band-5/6; Laws of UX p.128, #29 band-5/6)*.
- **7** — + the confirmation step specifically engages evaluation (educates/informs what will happen) rather than a bare "are you sure?" *(source: Laws of UX p.128, #29 band-7/8)*; its title and its commit button name the object and the count *([derived])*.
- **8** — + the preview updates live as inputs change, not a one-shot static render *(source: Designing Interfaces p.405, scoring #20 band-7/8)*.
- **9** — + a visible completion acknowledgment (sent/deleted/paid indicator) confirms the act completed *[derived — Designing Interfaces p.404 mechanism, post-commit extension]*.
- **10** — full live-configurator-grade preview + paced, educational confirmation + completion acknowledgment, matching both books' top cases *(source: Designing Interfaces p.405, scoring #20 band-9/10; Laws of UX p.128, #29 band-9/10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Designing Interfaces: high for irreversible/costly actions; Laws of UX: high (unanimous).

### ERR-6 — Multilevel undo at the user's granularity; in-flight cancel
**Rule.** Editing surfaces carry stack-based undo (≥10–12 levels) over every state-changing operation, recorded at the grain the USER thinks in (one bulk gesture = one undo step); a browsable, reapplicable history compounds the trust; and any operation >~2s (or modal-blocking) has a cancel that takes effect within ~2s, per-operation, with no lingering side effects.
**Grounding.**
- *Designing Interfaces (Multilevel Undo)*, p.418, p.420 — users seldom make good use of more than a dozen undo levels (Constantine & Lockwood, quoted p.420) Granularity, p.422 Undoable set = text entry, transactions, canvas edits, layout, file ops, creation/deletion, cut/copy/paste; navigation, selection, cursor and scroll position stay OFF the stack (p.419). Mechanism: undo granularity must mirror the user's mental unit of work, or reversal itself becomes an error-prone chore.
- *Designing Interfaces (Command History)*, p.423; Photoshop's History lets the user switch actions on or off or reorder them (p.424) — a browsable, reapplicable record, distinct from the stack.
- *Designing Interfaces (Cancelability):* cancel ties to user control and freedom, one of the ten top usability heuristics (Nielsen, p.415). (p.416) Concurrent operations each expose their own cancel (its label or tool tip states what is being canceled, p.416). Mechanism: a cancel that lags destroys the very trust it exists to provide.
**Objective test.** (a) One-undo-reverts-N check: perform a bulk edit on N objects in one gesture, press Undo ONCE — all N revert, not 1. (b) Stack depth ≥10–12 distinct actions retrievable; no navigation/selection/scroll noise in the stack. (c) Every >2s or modal-blocking operation shows a per-operation cancel adjacent to its progress indicator; pressing it halts within ≤2s with a visible confirming status change and no lingering side effects. (d) History (where present) lists oldest→newest and records en-masse operations as one entry.
**✗ WRONG.** Undo reverting 1 of 17 tagged records, forcing 17 presses to reverse one gesture; a 10s report spinner with no cancel at all.
**✓ RIGHT.** One Undo reverts the whole batch; an X sits beside the progress bar and stops the operation instantly with a "Canceled" status.
**Crop.** DI-17, DI-18.
**Score (0–10).**
- **0** — no undo stack, or a bulk edit on N objects only reverts 1 on Undo (N presses required); AND/OR an operation >2s or modal-blocking has no Cancel/Stop control at all *(source: Designing Interfaces pp.418–420, scoring #23 band-0; pp.415–416, scoring #22 band-0)*.
- **2** — undo exists but granularity is wrong (navigation/selection/scroll pollute the stack, or depth <5); Cancel exists but takes noticeably >2s to take effect or leaves ambiguous side effects *(source: Designing Interfaces pp.419–420, scoring #23 band-3; p.416, scoring #22 band-3)*.
- **5 — THRESHOLD:** undo stack ≥10–12 levels deep, a bulk gesture on N objects reverts as exactly 1 entry, navigation/selection excluded from the stack; a Cancel control is present adjacent to the loading indicator and halts the operation within ≤2s with a visible confirming status change *(source: Designing Interfaces p.420, scoring #23 band-5/6; p.416, scoring #22 band-5/6)*.
- **7** — + every book-listed reversible-operation class (text entry, DB transactions, canvas edits, layout, file ops, create/delete, cut/copy/paste) is actually covered *(source: Designing Interfaces p.419, scoring #23 band-7/8)*.
- **8** — + multiple concurrent operations each expose an unambiguous, specifically-labeled per-operation cancel *(source: Designing Interfaces p.416, scoring #22 band-7/8)*.
- **9** — + a history/log (where present) lists actions oldest→newest and records bulk operations as one entry *(source: Designing Interfaces pp.423–424, scoring #24 band-5/6)*.
- **10** — instant, zero-side-effect cancellation across all concurrent operations with clear per-item labeling + dynamically-labeled undo entries + fully manipulable/searchable history *(source: Designing Interfaces p.416, scoring #22 band-9/10; p.420, scoring #23 band-9/10; pp.423–424, scoring #24 band-7/10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Designing Interfaces: Multilevel Undo high, Cancelability high, Command History med (majority high; history med noted, carried as a single upper rung).

### ERR-7 — Audit, don't edit: surface what the system changed
**Rule.** Auto-corrections/normalizations leave a visible marker distinguishing system-changed content from user-entered, reachable by a targeted undo; silent modification erodes trust in what the record contains. Corollary: save work automatically and put things where users can find them.
**Grounding.**
- *About Face:* "Audit, don't edit." (p.330) Spell-check marks and lets the user decide (p.331); AutoCorrect is the counter-case, p.332 Mechanism: without an audit trail the user can no longer trust that the record contains what they entered — every silent fix is also a potential silent corruption.
- *About Face (unified file model corollary):* "Save documents and settings automatically." (p.337) "Put files where users can find them." (p.340) The Save/Save As/Close dialogs mirror how the machine stores data rather than how users think (p.325, p.338) Mechanism: manual save is bookkeeping excise — absorb it, and the lost-work error class disappears with it.
**Objective test.** Any auto-modification: a visible marker distinct from user-typed content (underline, highlight, inline badge) + a single-action revert of just that change — flag any silent modification with zero marker and zero targeted undo path. Data-entry surfaces: no manual-save excise; work persists continuously (kill the app mid-edit → reopen → the edit is there).
**✗ WRONG.** Smart-formatting silently "correcting" a correctly-typed technical acronym into a common word, with no trace and no way to see or revert just that change.
**✓ RIGHT.** The changed word briefly highlighted with a one-click revert, spell-check-style; the app auto-saves continuously and has no Save-changes dialog at all.
**Crop.** AF-09.
**Score (0–10).**
- **0** — an auto-correction silently modifies user input with zero visible marker and zero targeted undo path *(source: About Face p.332, scoring #40 band-0)*.
- **2** — a marker exists but is very hard to notice (extremely subtle, momentary) and no dedicated undo path exists *(source: About Face p.332, scoring #40 band-3)*.
- **5 — THRESHOLD:** system-modified content carries a distinct visible marker AND is reachable via an undo/history mechanism that reverts just that correction *(source: About Face p.332, scoring #40 band-5/6)*.
- **7** — + the marker is persistent enough to be noticed even if the user isn't watching at the moment of correction (not just a flash) *(source: About Face p.332, scoring #40 band-7/8)*.
- **8** — + work persists continuously with no manual-save excise (kill the app mid-edit, reopen: the edit is there) *(source: About Face p.337, "save documents and settings automatically")*.
- **9** — + zero manual-save bookkeeping surfaces or internal-storage leaks in user-facing copy (Save-changes dialogs, temp filenames, sync/commit terms) *(source: About Face pp.338,340, unified file model; "put files where users can find them")*.
- **10** — full audit-not-edit discipline mirrored consistently across all auto-correct features, one click/keystroke to revert every system change, plus the save/storage model fully absorbed product-wide *(source: About Face p.332, scoring #40 band-9/10; pp.337–338)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — About Face: audit-don't-edit med-high, absorb-bookkeeping/unified-file high (majority high; the med-high noted).

### ERR-8 — Graceful degradation: the weakest link is designed, and critical signals are redundant
**Rule.** Under space/data/failure stress, the design CHOOSES what fails: a designated low-value element degrades first so the critical content survives (per-row failure boundaries, priority-based truncation); critical information travels on ≥2 independent channels so one channel's loss doesn't lose the fact.
**Grounding.**
- *Universal Principles ("Weakest Link")*, p.262 Two variants, p.262 — the fuse (passive) vs. the sprinkler's fusible link (active). Mechanism: failure is inevitable under stress; designating WHERE it lands converts breakage into protection.
- *Universal Principles ("Redundancy")*, p.204 Mechanism: two independent channels can't be killed by one cause; a color-only or single-route signal can.
- *Laws of UX (content resiliency):* Amazon orders the quick links under the search bar by importance and drops the least important as the font grows (p.62) — priority-based truncation under font growth. Mechanism: degradation by design (lowest-priority element folds first), not breakage wherever the layout happens to snap.
**Objective test.** Simulate the failure/stress condition and verify only the designated weak element absorbs it: one malformed row in an N-row import is skipped + logged, never aborting the batch; at maximum text-size/3× string expansion, lower-priority links fold into overflow while higher-priority content never clips or overlaps. Critical status: strip any one channel (color → grayscale; icon → text-only; primary route removed) — the fact must still be readable via a second independent encoding/route (see COLOR-7/DATA-9).
**✗ WRONG.** One malformed row crashing a 10,000-row import with a single opaque error; text expansion shattering the header layout at whatever element happened to overflow.
**✓ RIGHT.** Per-row boundaries skip and flag the bad row while 9,999 import; the header sheds its lowest-priority links into a "More" menu, in any language, at any text size.
**Crop.** none (mechanism principle).
**Score (0–10).**
- **0** — one malformed unit crashes/aborts the whole batch (no per-unit boundary) AND a critical value relies on a single encoding channel with no backup *(source: Universal Principles p.262, Weakest Link band-0; p.204, Redundancy band-0)*.
- **2** — a failure boundary exists but is too coarse (fails a chunk, not just the offending unit) or trips spuriously under normal conditions; a second encoding exists for some critical values but not all *(source: Universal Principles p.262, Weakest Link band-3; p.204, Redundancy band-3)*.
- **5 — THRESHOLD:** a deliberately-designated weak point fails first and absorbs the failure condition (per-unit skip/log), protecting the rest of the system; every critical value/state has ≥2 independent encodings *(source: Universal Principles p.262, Weakest Link band-5/6; p.204, Redundancy band-5/6)*.
- **7** — + verified that only the designated cheap/easy-to-replace element fails under simulated stress, everything else confirmed unaffected; ≥2 diverse (not homogeneous) encodings cover every critical value *(source: Universal Principles p.262, Weakest Link band-7/8; p.204, Redundancy band-7/8)*.
- **8** — + at 3× string expansion / max text-size, lowest-priority content folds/collapses first (overflow menu, drop) with zero clipping/overlap of higher-priority content *(source: Laws of UX p.62, content resiliency/priority-based truncation)*.
- **10** — crumple-zone standard met (designated element absorbs damage, rest verified unaffected) + diverse "Super Cow" redundancy applied to every critical path, verified by simulating loss of each channel *(source: Universal Principles p.262, Weakest Link band-9/10; p.204, Redundancy band-9/10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — experts disagree: Universal Principles rates Redundancy high but Weakest Link low; Laws of UX rates content resiliency medium. No majority; median med taken, disagreement noted.

### ERR-9 — Work survives leaving and time limits
**Rule.** Progress survives a reload, an interruption or a tab switch, and a timed step warns before it ends and offers more time.
**Grounding.** Outside source, no book: impeccable; a session that expires in silence throws away work the person cannot recover.
**Objective test.** (1) Fill half a form and reload: the fields come back. (2) Any session or form timeout warns before it ends and offers an extension. (3) Switch tabs and come back: nothing typed is lost.
**✗ WRONG.** A 20-minute form lost to a silent session expiry.
**✓ RIGHT.** A warning at 2 minutes left, with "Keep working".
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a reload or a silent timeout loses what was typed.
- **5 — THRESHOLD:** a reload brings the fields back, and every timeout warns before it ends and offers more time.
- **10 — ✓** work survives reload, interruption and tab switch on every form of the product.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** high (3): derived from an outside source; lost work is the costliest failure.

### ERR-10 — Leaving never drops typed work
**Rule.** Leaving a screen with changes that are not saved asks first, and names both ways: drop the changes, or go on editing. Where nothing changed, nothing is asked. A screen that saves by itself asks nothing and says that it saved.
**Grounding.** Outside sources, no book:
- jakubkrehel/skills (MIT): leaving a form with open changes asks first, and a redraw never resets a typed value.
- vercel-labs/web-interface-guidelines (MIT): a stray press on a link or the back key never drops what was typed.
- nextlevelbuilder/ui-ux-pro-max-skill (MIT): both answers are named, and the question stays away when nothing changed.
- Mechanism: the way out is one press and the work was many. ERR-9 covers a reload; this rule covers the door.
**Objective test.** Change one field, then leave by each way out: the menu, the back key, the cross, Escape, a press beside the dialog, the closing of the tab. Each one asks, or the draft is there on return. Put the old value back and leave: no question. Let fresh data arrive while a field is open: the typed value and the cursor stay.
**✗ WRONG.** A press beside the box closes it, and twenty typed lines are gone.
**✓ RIGHT.** "Drop the changes" and "Go on editing"; or a draft that saves by itself, with "Saved" beside its title.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** one way out drops typed work with no question `[derived]`.
- **5 — THRESHOLD:** every way out asks or keeps a draft, and an untouched form closes at once `[derived]`.
- **10 — ✓** the draft is kept by itself on every way out, so no question is needed at all `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3): the loss is the work of the person.
