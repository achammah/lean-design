# Feedback, Status & Motion

The system tells you it heard you, what it's doing, and where things went. Pillars: 3.

---

### FEED-1 — Feedback scales to measured duration
**Rule.** Match feedback intensity to latency: <0.1s feels live, nothing extra; up to ~1s a subtle cue; 1–10s a visible animated progress indicator (real proportion when computable, not a stateless spinner); >10s explicit status + time estimate + background option + cancel.
**Grounding.**
- *About Face*, Ch17, p.422. Its Ch11 companion gives the same buckets with the escalation, Ch11, pp.265–266. Mechanism: the feedback tier is set by the MEASURED latency bucket, not by taste — under-feedback reads as a hang, over-feedback as noise.
- *Designing Interfaces*, pp.409–410, citing Nielsen/Norman. Mechanism: a stateless spinner "does not communicate a changing state," so where progress is computable the book requires the meter form (pp.409–410).
- *Laws of UX*, p.120, p.126. Mechanism: <400ms keeps the human-computer pace matched so "neither has to wait on the other" (p.119) — flow breaks are a productivity cost, not just annoyance.
**Objective test.** Measure actual operation latency; bucket it against the four thresholds (≤0.1s / ≤1s / ≤10s / >10s) and check the implemented feedback matches the tier: nothing extra / one subtle cue / visible animated progress indicator / explicit status + time-remaining + cancel + background option. Interactive feedback (press → visible response) within 400ms at p95 (RUM or synthetic timing). Fails: >1s with no indicator; a stateless spinner where byte/step counts exist (known-progress operation); >10s with no time estimate, no cancel, or no background path.
**✗ WRONG.** A 25s report generation behind a static spinner, no estimate, no cancel; a 45s upload with known byte counts showing a generic circle.
**✓ RIGHT.** "Generating, about 20s left" with a filling bar, Cancel, and dismiss-and-notify; the upload showing percent and bytes processed vs. total.
**Crop.** AF-15, LU-21; also Fig. 21-27 (Chrome tab-embedded progress, About Face p.634), Fig. 10-5 (Apple "About a minute remaining", Laws of UX p.126), Fig. 8-24 (Google Play install with prominent cancel X, Designing Interfaces p.416).
**Score (0–10).**
- **0** — any operation >1s runs with no indicator at all (UI reads as frozen) *(source: About Face #38 "0"; Designing Interfaces #21 "0"; Laws of UX #27 "0")*.
- **1** — an indicator appears but is mismatched by ≥2 tiers from what the measured latency requires (e.g. only shown past 10s, nothing below) *[derived — interpolates the AF 4-tier table's missing middle]*.
- **2** — a determinate operation (known byte/step count) hides its computable progress behind a stateless spinner *(source: Designing Interfaces #21 "3")*.
- **3** — the feedback tier is exactly one step short of what the measured latency requires (e.g. a progress bar but no cancel button on a 15s operation) *(source: About Face #38 "3", p.343)*.
- **4** — interactive acknowledgment (press→first visible response) lands >400ms but ≤1s at p95 *(source: Laws of UX p.119–120)*.
- **5 — THRESHOLD:** every operation's implemented feedback matches its measured latency bucket per the 4-tier table (nothing extra / one subtle cue / visible animated progress / full explicit status), AND interactive acknowledgment ≤400ms at p95 *(source: About Face #38 "5-6", Ch17 p.422 + Ch11 pp.265–266; Designing Interfaces #21 "5-6"; Laws of UX p.119–120, p.126)*.
- **6** — + every determinate operation shows real proportion (percent, bytes-of-total, step x/y) instead of a stateless spinner. NOT APPLICABLE to an INDETERMINATE operation (a token stream does not know its own length): score it on first-token latency, visible progressive arrival, and a working Stop — never mark it down for a proportion it cannot honestly compute *(source: Designing Interfaces #21 "5-6"/"7-8", pp.409–410)*.
- **7** — + every >1s tier shows an accurate, updating time estimate (not a static guess) *(source: About Face #38 "7-8")*.
- **8** — + every operation measured >10s shows a time estimate AND a cancel control AND a background/dismiss path, all three together *(source: About Face Ch11 pp.265–266; Laws of UX p.126)*.
- **9** — + the match holds consistently across every operation of that latency class on the surface, not just one instance *[derived — convergence of AF/DI/LU across surfaces]*.
- **10** — full top-tier match everywhere: progress bar, live time-remaining, cancel, and background-continue, as in Fig. 21-27 (Chrome's tab-embedded progress) *(source: About Face #38 "9-10", p.634)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — LU #27 high, AF #38 high, DI #21 high; unanimous.

### FEED-2 — Waits: engaged, transparent, progressing
**Rule.** An unavoidable wait shows all three at once: something moving (idleness aversion), what stage is happening (operational transparency), and advancement toward the goal (goal gradient) — never a silent ambiguous pause.
**Grounding.** *Laws of UX*, on Uber's Express POOL redesign addressing three wait-time ideas, idleness aversion, operational transparency and the goal gradient, each met by a design choice (p.69). Mechanism, p.69 — the triad manages perceived time when actual time can't shrink, and the measured payoff is fewer abandonments.
**Objective test.** Any wait state exceeding ~2s shows simultaneously (a) an animated/moving element (not a static frozen frame), (b) a text description of the current stage ("Finding your driver" / "Confirming payment"), and (c) an indication of advancement (step indicator, percentage, or sequential status change). Any of the three missing = fail.
**✗ WRONG.** A ride-booking screen shows only a static "Please wait…" label with no animation, no ETA, and no step description for the full duration of the search.
**✓ RIGHT.** A pulsing map pin + "Finding nearby drivers, usually under 2 min" + a status update to "Driver found, 4 min away" once matched.
**Crop.** LU-15; Fig. 6-2 (Uber ride-request sequence, Laws of UX p.69).
**Score (0–10).**
- **0** — a wait state >2s shows only a static "Please wait…" with no animation, no ETA, no step description *(source: Laws of UX #16 "0", p.69)*.
- **2** — exactly one of the three elements (motion / stage text / advancement) is present *(source: Laws of UX #16 "3", lower half)*.
- **3** — two of the three elements are present *(source: Laws of UX #16 "3", upper half)*.
- **4** — all three elements exist on the surface but never appear on the same screen state at once (sequential/separate screens rather than simultaneous) *[derived — the rule's own simultaneity requirement, consistent with the Uber example's single-screen composition]*.
- **5 — THRESHOLD:** all three — (a) an animated/moving element, (b) stage-description text, (c) an incremental-progress signal — are simultaneously present for any wait >2s *(source: Laws of UX #16 "5-6", p.69)*.
- **6** — + the progress/advancement signal updates meaningfully at least once during a longer wait, not a single static message the whole time *(source: Laws of UX #16 "7-8")*.
- **8** — + the stage text names the SPECIFIC current operation ("Finding your driver" / "Confirming payment"), not a generic "Loading…" *(source: Laws of UX #16, p.69)*.
- **10** — matches the ✓ Uber case: animated pin + explicit ETA/how-it's-calculated + sequential status updates ("Finding drivers" → "Driver found, 4 min away"), all three woven together and updating as the wait progresses *(source: Laws of UX #16 "9-10", p.69, Fig. 6-2)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — sole expert line (LU #16) is medium-high, rounded up on its own rationale (tied to a measured business outcome, cleanly observable in any wait state); noted as a between-band call.

### FEED-3 — Optimistic UI for near-certain actions
**Rule.** High-success low-risk actions (like, comment, toggle) show the success state within one frame of the gesture, before the server responds, with a defined rollback on rare failure.
**Grounding.** *Laws of UX*, p.126. Mechanism: because such actions almost always succeed, paying the round-trip latency on every action to guard against a rare failure inverts the odds — the app "seems faster than it actually is" while the error path still covers the exception.
**Objective test.** For a near-always-successful, low-risk action: client-side state updates synchronously with the user gesture — within one animation frame, before the network response resolves (no spinner for the round-trip) — AND a defined rollback + error path exists that visibly reverts the optimistic state on failure. Either half missing = fail.
**✗ WRONG.** Tapping "like" shows a loading spinner on the heart icon for the full 200–800ms network round-trip before filling in.
**✓ RIGHT.** The heart fills instantly on tap; if the background request later fails, the icon reverts and a small error toast appears.
**Crop.** LU-21; Fig. 10-6 (Instagram comment shown as "Posting…" pre-confirmation, Laws of UX p.127).
**Score (0–10).**
- **0** — a high-stakes/irreversible action fires optimistically before confirmation, OR a near-always-successful low-risk action blocks visual feedback for the full network round-trip *(source: Laws of UX #28 "0", p.126; scoping guard `[derived]` — convergence with LU #29 "deliberate friction can build trust")*.
- **2** — no high-stakes misapplication, but optimistic treatment is inconsistent across low-risk actions of similar risk profile *(source: Laws of UX #28 "3", p.126)*.
- **3** — consistently optimistic across qualifying actions, but no rollback/error path is defined for failure *(source: Laws of UX #28 "3", p.126)*.
- **5 — THRESHOLD:** client-side state updates to the success state within one animation frame of the gesture, before the network response resolves, AND a defined rollback/error path exists if the request later fails *(source: Laws of UX #28 "5-6", p.126)*.
- **7** — + the rollback is graceful and clearly communicated (a toast, a visible revert animation) rather than a silent or jarring state flip *(source: Laws of UX #28 "7-8", p.126)*.
- **9** — + applied to every qualifying near-certain action on the surface — none left blocking on the round-trip path *[derived — convergence of the "9-10" "applied consistently" clause with the scoping requirement]*.
- **10** — matches the ✓ Instagram comment-posting case: apparent success is instant, rollback/error handling is present and unobtrusive, applied consistently to every appropriate low-risk action, with zero high-stakes leakage *(source: Laws of UX #28 "9-10", p.126–127, Fig. 10-6)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — LU #28 medium (real perceived-speed win, narrowly scoped; misapplication is a defect).

### FEED-4 — Skeletons preserve layout; loading never jumps
**Rule.** Loading states reserve the final layout's geometry (skeleton placeholders), replaced progressively — never a blank screen, never a content pop that shifts what was visible.
**Grounding.** *Laws of UX:* where true speed isn't achievable, engineer perceived speed — "skeleton screens, blur-up image loading, animated loaders" (pp.119–126, Doherty Threshold chapter); past 1,000ms "people begin thinking about other things" (p.120), so the loading interval must look like the destination, not like absence. Mechanism: a skeleton that holds the loaded content's bounding boxes gives the eye a stable frame to parse early and prevents the re-orientation cost of content shifting under an already-reading user (Instagram skeleton screen, Fig. 10-2, p.123).
**Objective test.** The loading DOM reserves the same bounding-box dimensions as the loaded content — cumulative layout shift ≈ 0 as placeholders are replaced. Blank-white intervals >~1s = fail; a content pop that displaces anything already visible = fail.
**✗ WRONG.** A feed shows a completely blank white screen for 2.5s, then all content pops in at once, shifting everything that was already visible.
**✓ RIGHT.** Grey placeholder blocks matching each item's final geometry (avatar circle, two text lines, image rectangle), progressively replaced as data arrives — zero layout shift.
**Crop.** LU-10; Fig. 10-2 (Instagram skeleton screen, Laws of UX p.123).
**Score (0–10).**
- **0** — a completely blank white screen persists for the loading interval, then all content pops in at once, shifting anything already visible *(source: Laws of UX #27 "0", pp.119–126)*.
- **2** — a loading indicator (spinner) exists but doesn't match the final layout's geometry; visible layout shift (CLS >0.25) once content arrives *(source: Laws of UX #27 "3")*.
- **4** — interactive response is fast for typical requests OR a skeleton is shown, but a blank-white interval of 1–2.5s still occurs on at least one surface, or the shift reduction is only partial (CLS 0.1–0.25) *[derived — splits LU #27's "5-6" band against its own CLS/blank-interval measure]*.
- **5 — THRESHOLD:** interactive response completes within ~400ms typical OR a skeleton/placeholder matching the final layout's bounding-box dimensions is shown (no blank white screen, CLS ≈ 0/<0.1) *(source: Laws of UX #27 "5-6", pp.119–126)*.
- **6** — + placeholders are replaced progressively per-item/region as data arrives, rather than a single all-at-once swap *(source: Laws of UX #27, Instagram skeleton mechanism, p.123, Fig. 10-2)*.
- **8** — + the fast-or-skeleton, zero-CLS pattern is applied consistently across every async/loading surface in the product, including the >10s dual indicator (time estimate + progress) where relevant *(source: Laws of UX #27 "7-8")*.
- **10** — matches the ✓ Instagram/Apple cases: skeleton precisely mirrors the content's structure (avatar circle, text lines, image rectangle at final positions) with zero CLS, applied everywhere relevant in the product *(source: Laws of UX #27 "9-10", p.123–126)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — LU #27 high (measurable, business-outcome-linked perceived-speed engineering).

### FEED-5 — Motion communicates spatial continuity, never decorates
**Rule.** Transitions show where things came from and where they went, preserving the mental map; ~300ms-class, visually continuous; rapid repeated inputs coalesce into ONE animation; emphasis-motion is rationed and respects reduced-motion, with nothing essential conveyed by motion alone.
**Grounding.**
- *About Face*, Ch11, p.266; per Saffer, transitions should keep context between views and states and give a virtual space that guides the user from state to state (p.267). Mechanism: motion's job is expressing relationships between objects across states — decoration that shows no before→after relationship does none of that work.
- *Designing Interfaces*, p.203; about 300 milliseconds suits smooth scrolling, and for rapid repeats merge repeats into one animation so the user is not left waiting through seconds of motion (p.204). Mechanism: the animation serves orientation only up to the point it delays input — hence the fixed duration class and the coalescing rule.
- *Laws of UX:* motion "can trigger dizziness, nausea, headaches, or worse" for users with BPPV, labyrinthitis, epilepsy, and migraine sensitivities (p.102). Mechanism: emphasis-motion is an accessibility hazard class, so it needs a dampened `prefers-reduced-motion` branch and can never be the sole carrier of a state.
**Objective test.** (a) Spatial state changes (delete, collapse, view switch) render a continuous path from before-position to after-position, ≤~300ms; an instant cut with no positional relationship = fail. (b) 10 rapid repeated inputs coalesce into ONE animation to the final state; duration stacking linearly per input (10× down-arrow = 10 sequential animations) = fail. (c) Every emphasis animation has a `@media (prefers-reduced-motion: reduce)` branch that disables or substantially dampens it (no parallax, no large-amplitude motion); no state is communicated by motion only.
**✗ WRONG.** A deleted row vanishing with the list snapping up; 10 down-arrows queuing 3 seconds of back-to-back scroll animation; a parallax hero ignoring the OS motion setting.
**✓ RIGHT.** The row collapses ~250ms while neighbors slide up to fill the space; rapid repeats coalesce into one scroll to the final position; reduced-motion swaps parallax for a static or minimal-fade treatment.
**Crop.** DI-14.
**Score (0–10).**
- **0** — a spatial state change (delete, collapse, view switch) cuts instantly with the surrounding layout snapping, no transition *(source: About Face #15 "0", p.266; Designing Interfaces #3 "0", p.203)*.
- **2** — a transition exists but is a generic fade with no positional before→after relationship *(source: About Face #15 "3"; Designing Interfaces #3 "3")*.
- **3** — a continuous positional transition exists but exceeds ~300ms (delays input), or repeated rapid input stacks linearly (10 presses = 10× duration, "punishment") *(source: Designing Interfaces #3 "3", p.204)*.
- **5 — THRESHOLD:** a continuous visual path from before-position to after-position renders ≤~300ms on every spatial state change *(source: About Face #15 "5-6"; Designing Interfaces #3 "5-6", p.204)*.
- **6** — + rapid repeated input coalesces into ONE animation to the final state rather than queuing serially *(source: Designing Interfaces #3 "7-8", p.204)*.
- **7** — + every emphasis-only animation has a `prefers-reduced-motion: reduce` branch that disables or substantially dampens it (no parallax, no large-amplitude motion) *(source: Laws of UX #22 "5-6", p.102)*.
- **8** — + applied consistently across every similar state change and every animated element on the surface, not just one case *(source: About Face #15 "7-8"; Laws of UX #22 "7-8")*.
- **9** — + no state is communicated by motion alone — every motion-conveyed state also has a static cue (color/label/position) *(source: Laws of UX #22, p.102 mechanism)*.
- **10** — matches the ✓ macOS-dock/iOS-flick class: motion itself communicates where things came from/went, zero decorative excess, reduced-motion fully handled everywhere *(source: About Face #15 "9-10", Fig. 11-10; Designing Interfaces #3 "9-10", Fig. 3-62; Laws of UX #22 "9-10")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — AF #15 med, DI #3 med, LU #22 low-med; majority med (LU's low-med noted — its lens is the reduced-motion accessibility slice only).

### FEED-6 — Peaks and endings carry the verdict
**Rule.** Users judge a whole flow by its most intense moment and its ending, not the average; the completion/confirmation/recovery screens deserve craft at least equal to the middle, and negative peaks weigh heavier than positive ones — prevent them first.
**Grounding.** *Laws of UX*, p.65. Evidence: Kahneman's cold-water experiment — participants preferred repeating a LONGER, objectively-more-painful trial because it ended less painfully — and the colonoscopy studies, where patients with the objectively longer procedure that ended gently "rated their overall experience as less unpleasant" and "were more likely to return for subsequent procedures" (p.66). On the negative side, p.74, same memory-bias family as peak-end, p.67. Mechanism: memory samples the peak and the end, not the integral — so a review that only averages severity mis-weights a single rage moment or a dead ending, and preventing negative peaks (e.g., inline validation) beats polishing the average.
**Objective test.** Audit two moments in isolation from the rest of the flow: (1) the single most emotionally intense step (error / wait / celebration) shows deliberate design investment — not a bare default browser/OS state; (2) the final screen contains more than a bare system-default "Success" toast — matching the flow's polish, summarizing what happened, offering the next action. Both yes = pass; and no severity-averaged review may outvote a failing peak or ending.
**✗ WRONG.** Five illustrated onboarding steps ending on a grey browser alert "Setup complete."
**✓ RIGHT.** A final screen at step-1-level polish with a personalized summary of what was set up and a clear next action.
**Crop.** none (studies are data-only); Fig. 6-1 (Spotify Wrapped, Laws of UX p.68) is the adjacent visual for a designed peak moment.
**Score (0–10).**
- **0** — the flow's most intense moment AND its ending are both bare system defaults (e.g. a polished flow ending on a plain gray browser alert "Setup complete") *(source: Laws of UX #14 "0", pp.65–66)*.
- **2** — of the two moments, the one with investment is only above-default and generic (styled but no summary/next action for the ending, or partially-designed custom styling around a default control for the peak) *[derived — splits LU #14's "3" band by which moment carries the partial credit]*.
- **3** — one of the two moments (peak or ending) received deliberate design investment, but the other remains a bare default *(source: Laws of UX #14 "3", pp.65–66)*.
- **5 — THRESHOLD:** BOTH the single most emotionally intense step (error/wait/celebration) AND the final screen show deliberate design investment beyond a bare default state *(source: Laws of UX #14 "5-6", pp.65–66)*.
- **7** — + the ending includes a personalized summary of what happened and a clear next action, not a generic success state *(source: Laws of UX #14 "7-8", pp.65–66)*.
- **8** — + foreseeable negative peaks are pre-empted before they occur (inline validation instead of submit-and-reject; a warned wait instead of a hang) rather than merely handled gracefully after the fact *(source: Laws of UX #15 "negativity bias", p.74; [derived] convergence with #14's peak framing)*.
- **9** — + the audit treats a failing peak or ending as failing the whole flow, regardless of the average of the other steps *(source: Laws of UX #14, p.65 mechanism)*.
- **10** — matches the ✓ redesigned-ending case: final screen matches the rest of the flow's polish, with a personalized summary and next action, negative peaks pre-empted, and the peak-weighted verdict applied throughout *(source: Laws of UX #14 "9-10", pp.65–68, Fig. 6-1)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — LU #14 high, LU #15 medium-high; majority high (a single moment can override the whole recalled verdict).

### FEED-7 — Interaction pliancy (micro-feedback)
**Rule.** Hover/pressed/active/selected states on every interactive element confirm "the system heard you" before any network response. Every interactive component is drawn in all its states `[derived]`: default, hover, focus, active, disabled, loading and error; the focus state is a ring of 2px set 2px off the control in the action color (a focused field shows the same ring and may keep its action-colored border; never a soft 3px ring in its place).
**Grounding.** *About Face*, Ch21, p.591; (Ch13, p.315). Mechanism: the state change is a local, zero-latency acknowledgment that closes the gesture loop before any round-trip — without it every click ends in doubt (and often a second, duplicate click). Mechanics and the screenshot-diff test live in AFFORD-5.
**Objective test.** AFFORD-5's pseudo-state screenshot diff: capture each interactive element at idle / hover / active (pressed) / selected; zero pixel change across the states = fail. The acknowledgment must be local and immediate — rendered before (and independent of) any network response. `[derived]` State sheet: each interactive component of the design shows its seven states (default, hover, focus, active, disabled, loading, error) or names the ones that cannot occur; a state that can occur and is not drawn = flag. Focus: a ring of ≥2px with a 2px offset in the action color (a field too, which may keep its action-colored border), visible on every ground of the screen; a focus shown by a color change alone = fail; the ring shows on keyboard focus only (a text field shows its focus on a click too, as the browser's own keyboard-focus state does) and never animates `[derived]`. Hover and press `[derived]`: a hover changes ONE property by one step: the ground or the border of a control, the underline or the colour of a text link (TYPE-6); no lift, tilt, scale or glow, and nothing moves a neighbour; a press goes one step further on the same property; an item with no link does nothing on hover.
**✗ WRONG.** A styled div-button identical across all states; the only sign a click registered is the page changing 600ms later. A select with no drawn disabled or error state, whose focus only tints the border by one shade.
**✓ RIGHT.** Darken one step on hover, one step further on press, distinct selected state — instant local confirmation before the server replies. The select's seven states on one sheet, its focus a 2px ring set 2px off the control.
**Crop.** AF-03.
**Score (0–10).**
- **0** — a custom control has identical CSS across idle/hover/active states — zero pixel difference on click *(source: About Face #22 "0", p.591)*.
- **2** — one state (hover XOR pressed) is implemented across elements; the other gives no feedback *(source: About Face #22 "3")*.
- **3** — pliancy exists but is tied to/delayed by the network response rather than rendering instantly and independently of it (the only sign a click registered is the page changing later) *(source: About Face #22, p.591 mechanism)*.
- **5 — THRESHOLD:** idle, hover/focus, and pressed/active states are all visually distinguishable, rendering before any network round-trip *(source: About Face #22 "5-6", p.591)*.
- **6** — + a visible `:focus-visible` treatment exists on interactive elements for keyboard navigation *[derived — keyboard focus is the accessibility twin of the same "did that register" mechanism, About Face p.591]*; the focus ring is ≥2px, set 2px off the control, in the action color, on a field too *([derived])*.
- **7** — + selectable elements (tabs, rows, options) carry a persistent selected state clearly distinct at a glance from unselected siblings (not just detectable side-by-side) *(source: About Face #22 "7-8", mechanism extension)*.
- **9** — + the feedback is near-instant and plain to see: one clear step on hover, one step further on press, on the same property *(source: About Face #22 "7-8"/"9-10", p.591; the one-step reading [derived])*; each component is drawn in every state that can occur, disabled, loading and error included *([derived])*.
- **10** — matches the ✓ case: unambiguous pliancy on every imperative control; automated hover/active screenshot diffs show zero controls with no visual delta *(source: About Face #22 "9-10", p.591)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — AF #22 high ("did that do something?" is a universal failure mode; base-level trust signal).

---

### FEED-8 — Motion follows the library canon (2026-08-11)
**Rule.** On any app built on a component library that ships its own motion set, motion and micro-interaction are implemented through that library's closed vocabulary and components, per its motion guide: entrance families with per-item stagger, acknowledgment on every interactive element, grid-rows expansion on the settle ease, shimmer + elapsed timer for working states, word-by-word streaming, one automatic reduced-motion guard.
**Grounding.** A shared motion guide (its rules and anti-patterns) replaces per-feature motion: in one measured component library, before such a guide, 15 or more per-feature keyframe copies stood beside 7 uses of the shared motion utilities across about 100 components.
**Objective test.** Grep the app for `@keyframes`: every hit is either the library vocabulary or a documented component-specific keyframe with a reduced-motion guard. Every interactive element shows a visible hover and press delta (AF #22 test above). Working states >1s show the shimmer-label + elapsed grammar, streamed text lands word-by-word with a frontier caret that unmounts when settled.
**✗ WRONG.** A surface hand-rolls `fadeInUp` per feature; a caret rendered at the end of fully-painted text while "streaming"; a working label with no elapsed indication past 5s.
**✓ RIGHT.** List entrances via `nx-rise-in` + `--i`; the agent trace via `blocks/ai` `ThinkingTrace`; streaming via `StreamText` **in host-paced mode** — its DEFAULT mode replays an already-finished string on a timer, which is not streaming and must never ship as if it were.
**Weight.** medium (2) — consistency + AI-native feel signal; composes with FEED-1 tiers.

### FEED-9 — A state reads as itself [derived]
**Rule.** Each state has its own look, and a look promises a real state: a pending item never looks active; a sign of life (a pulse, a moving dot) shows an activity that runs now, never decoration; a chip marks a state that asks for an act, with its word and its mark `[derived]`: the normal state of a row is ink text with a small mark (COLOR-6), a row whose state asks for an act may carry ONE soft chip, in its state column, and a row never carries chips in several columns.
**Grounding.** Derived — no book states it; owner feedback named it, and two lines of this file entail it. *About Face*, quoted under FEED-7, Ch13, p.315 — feedback is rich when each state has its own look; a pending row drawn like an active one answers the question the state exists for with the wrong answer. *About Face*, quoted under FEED-7, Ch21, p.591 — a visual signal promises a fact; a pulsing dot or a row of green dots promises an activity or a health that nothing measures. Convergence: a signal that carries no state teaches the reader to ignore signals, and the next real one is missed (the chip on every value is the same failure in color).
**Objective test.** (a) Lay the states of one object side by side (pending, active, done, failed, paused): each pair differs on ≥2 channels (DATA-9); pending drawn like active = fail. (b) Each moving or colored sign of life maps to a live fact (a job that runs, a connection that is open); a pulsing dot or a row of green dots that maps to none = fail; a sign of a real wait is feedback (FEED-2). (c) `[derived]` Count the chips of one row: one soft chip in the state column is allowed where the state asks for an act; a soft chip on a normal state, or on every row of a list = fail (COLOR-3); chips in two or more columns of the same row = flag.
**✗ WRONG.** A list where "Pending" and "Active" share one green pill, a dot pulses beside the logo, and every cell of the status, type and owner columns is a colored chip.
**✓ RIGHT.** The state column in ink text with a small mark: a clock for "Pending", a dot for "Active"; the one soft chip is red with its icon for "Failed", the state that asks for an act; the only thing that moves is the bar of the import that is running.
**Crop.** none.
**Score (0–10).**
- **0** — a pending or failed item is drawn like an active one, OR a sign of life (a pulse, a row of green dots) maps to no live fact *([derived])*.
- **2** — the states differ on one weak channel only (a shade), or a decorative sign of life remains beside real ones *([derived])*.
- **4** — the states are distinct, but a row carries chips in two or more columns *([derived])*.
- **5 — THRESHOLD:** every state of an object has its own look on ≥2 channels; every sign of life maps to a live fact; no pending item is drawn as active *([derived])*.
- **6** — + a soft chip only on the rows whose state asks for an act, at most one per row, in the state column; every other state and value is plain text *([derived])*.
- **7** — + each state carries its word with its mark, never color alone (DATA-9) *([derived])*.
- **8** — + one state looks the same on every screen of the product *([derived])*.
- **10** — a fresh screenshot at rest suffices to say the state of every object in view, and nothing moves that is not running *([derived])*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no object with a state). On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** med (2) — derived principle with no direct expert weight line; seeded by FEED-7 (high).
