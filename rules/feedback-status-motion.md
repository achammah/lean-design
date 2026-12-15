# Feedback, Status & Motion

The system tells you it heard you, what it's doing, and where things went. Pillars: 3.

---

### FEED-1 — Feedback scales to measured duration
**Rule.** Match feedback intensity to latency: <0.1s feels live, nothing extra; up to ~1s a subtle cue; 1–10s a visible animated progress indicator (real proportion when computable, not a stateless spinner); >10s explicit status + time estimate + background option + cancel. A wait under 300ms shows no spinner and no shimmer; a longer wait shows its status line from 300ms.
**Grounding.**
- *About Face*, Ch17, p.422. Its Ch11 companion gives the same buckets with the escalation, Ch11, pp.265–266. Mechanism: the feedback tier is set by the MEASURED latency bucket, not by taste — under-feedback reads as a hang, over-feedback as noise.
- *Designing Interfaces*, pp.409–410, citing Nielsen/Norman. Mechanism: a stateless spinner "does not communicate a changing state," so where progress is computable the book requires the meter form (pp.409–410).
- *Laws of UX*, p.120, p.126. Mechanism: <400ms keeps the human-computer pace matched so "neither has to wait on the other" (p.119) — flow breaks are a productivity cost, not just annoyance.
**Objective test.** Measure actual operation latency; bucket it against the four thresholds (≤0.1s / ≤1s / ≤10s / >10s) and check the implemented feedback matches the tier: nothing extra / one subtle cue / visible animated progress indicator / explicit status + time-remaining + cancel + background option. Interactive feedback (press → visible response) within 400ms at p95 (RUM or synthetic timing). Fails: >1s with no indicator; a stateless spinner where byte/step counts exist (known-progress operation); >10s with no time estimate, no cancel, or no background path. Spinner floor: throttle an operation to 200ms: a loading indicator appears = fail; at 600ms a status shows, else fail (under 300ms).
**✗ WRONG.** A 25s report generation behind a static spinner, no estimate, no cancel; a 45s upload with known byte counts showing a generic circle. A spinner that flashes for 120ms on every save.
**✓ RIGHT.** "Generating, about 20s left" with a filling bar, Cancel, and dismiss-and-notify; the upload showing percent and bytes processed vs. total. A save shows nothing under 300ms and "Saving…" from then on.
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
**Rule.** Loading states reserve the final layout's geometry (skeleton placeholders), replaced progressively — never a blank screen, never a content pop that shifts what was visible. Every late arrival lands in space already held: a shift is fixed by holding the final size before the content arrives, never by fading or delaying it. A skeleton is the real component in its loading state, and the page frame renders at once.
**Grounding.** *Laws of UX:* where true speed isn't achievable, engineer perceived speed — "skeleton screens, blur-up image loading, animated loaders" (pp.119–126, Doherty Threshold chapter); past 1,000ms "people begin thinking about other things" (p.120), so the loading interval must look like the destination, not like absence. Mechanism: a skeleton that holds the loaded content's bounding boxes gives the eye a stable frame to parse early and prevents the re-orientation cost of content shifting under an already-reading user (Instagram skeleton screen, Fig. 10-2, p.123).
**Objective test.** The loading DOM reserves the same bounding-box dimensions as the loaded content — cumulative layout shift ≈ 0 as placeholders are replaced. Blank-white intervals >~1s = fail; a content pop that displaces anything already visible = fail. Reservations: (1) every image, video, embed and inline icon has its size or ratio set. (2) A web font ships a fallback with generated metrics and `font-display: swap` or `optional`. (3) A line is reserved under each field for its message. (4) Toasts, banners and cookie notes are fixed overlays or in the first paint. (5) The page reserves its scrollbar gutter. (6) A third-party slot holds a min-height. (7) A header that shrinks keeps its in-flow height. (8) Full-height layout uses `svh`, and `dvh` only for app shells and overlays. (9) Client-only state (sign-in, theme, a collapsed side bar) is resolved before first paint or held at final size. (10) A list of fixed capacity keeps its height. Test throttled (Slow 4G, cache off) at 390 and 1440 wide, after interaction too. Skeletons: (1) swap skeleton for content: no row changes height, bars fill the full line height, and the row count comes from the page size. (2) An element present in both states (title, search, tabs) renders once, outside the loading region, and never dips. (3) Header and navigation show at first paint while only the data region waits. (4) An image shows a placeholder, then fades in over about 200ms.
**✗ WRONG.** A feed shows a completely blank white screen for 2.5s, then all content pops in at once, shifting everything that was already visible. Content jumps 40px when the web font and the cookie bar arrive; the search box blinks out and back when results load.
**✓ RIGHT.** Grey placeholder blocks matching each item's final geometry (avatar circle, two text lines, image rectangle), progressively replaced as data arrives — zero layout shift. A metric fallback font and the cookie bar as an overlay: nothing moves; the search box stays while only the list region fills.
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
**Rule.** Transitions show where things came from and where they went, preserving the mental map; visually continuous, with a duration set by its role (a spatial move ≤300ms) and an exit shorter than its entrance; rapid repeated inputs coalesce into ONE animation; emphasis-motion is rationed and respects reduced-motion, with nothing essential conveyed by motion alone. Each animation names one purpose, and motion shrinks with how often a person sees it. Things leave the way they came, and every transition keeps its origin, timing family and chrome. Under reduced motion, movement goes and meaning stays: fades, colour changes and drag tracking remain, and decorative loops show a still. Style setting, motion amount: Standard by default (the durations of this rule and one page entrance); the design record may pick Minimal (state changes only) or Expressive. Expressive is for showcase pages only: one authored entrance of 500 to 800ms in steps of 100 to 150ms; scroll scenes follow the scrollbar and rest finished at both ends; playful elements may bounce a little. A working screen never takes Expressive.
**Grounding.**
- *About Face*, Ch11, p.266; per Saffer, transitions should keep context between views and states and give a virtual space that guides the user from state to state (p.267). Mechanism: motion's job is expressing relationships between objects across states — decoration that shows no before→after relationship does none of that work.
- *Designing Interfaces*, p.203; about 300 milliseconds suits smooth scrolling, and for rapid repeats merge repeats into one animation so the user is not left waiting through seconds of motion (p.204). Mechanism: the animation serves orientation only up to the point it delays input — hence the fixed duration class and the coalescing rule.
- *Laws of UX:* motion "can trigger dizziness, nausea, headaches, or worse" for users with BPPV, labyrinthitis, epilepsy, and migraine sensitivities (p.102). Mechanism: emphasis-motion is an accessibility hazard class, so it needs a dampened `prefers-reduced-motion` branch and can never be the sole carrier of a state.
**Objective test.** (a) Spatial state changes (delete, collapse, view switch) render a continuous path from before-position to after-position, ≤~300ms; an instant cut with no positional relationship = fail. (b) 10 rapid repeated inputs coalesce into ONE animation to the final state; duration stacking linearly per input (10× down-arrow = 10 sequential animations) = fail. (c) Every emphasis animation has a `@media (prefers-reduced-motion: reduce)` branch that removes its movement and keeps its meaning: no translation, scale, overshoot or parallax plays; success and error states still show; menus fade; a press is a deeper tone; loops rest on their finished frame; a global 0.01ms kill that removes feedback = fail; no state is communicated by motion only. (d) Purpose and frequency: (1) the motion list gives each animation one purpose (feedback, spatial continuity, state, bridging a jarring change, explanation, or delight on rare moments); an unlisted one is cut. (2) Seen 100 times a day or more: no travel and no entrance, only a colour step for press and hover; seen tens of times: 150ms or less. (3) An action started from the keyboard plays no motion. (4) On a data screen motion shows what you point at, that a value changed, or where something went. (e) Durations by role: press and hover 100 to 160ms; tooltip 125 to 200ms; menu or popover 150 to 250ms; spatial move 300ms or less; modal, drawer, sheet or morph 200 to 500ms; data transition 300 to 450ms, a rolling number up to 500ms; an authored showcase entrance 500 to 800ms. An exit runs about 20% shorter than its entrance. Outside its band, or an exit as long as its entrance, = flag. (f) Spatial grammar: (1) an element leaves along its entry path, and a swipe dismisses along that axis. (2) Forward moves content left, back moves it right, and sibling tabs fade or cut, never slide. (3) A popover, menu or tooltip grows from its trigger, and only a modal grows from the centre. (4) No entrance starts at scale zero: it starts at 85% or more. (5) A resize scales its duration with the distance (150 to 270ms). (6) The parts of one component share one duration and curve family. (7) A page slide travels about 60px, not the whole width. (8) Header, side bar and player stay still during a route change. (9) In a cross-fade, old plus new opacity stays between 95% and 105%. (10) Blur appears only during a change, 2 to 5px, never at rest. (11) A morph keeps rounded corners, shows the new text sharp, and cuts when its target is not ready. (12) A removed item leaves the layout at once, so neighbours close the gap while it fades. (13) The active tab indicator slides as one element. (g) Motion amount setting: each motion fits the value the design record picks (Standard by default, Minimal or Expressive); Expressive on a working screen = fail.
**✗ WRONG.** A deleted row vanishing with the list snapping up; 10 down-arrows queuing 3 seconds of back-to-back scroll animation; a parallax hero ignoring the OS motion setting. A command palette that slides in 300ms on every keystroke; a tooltip that takes 400ms; a drawer closing slower than it opened; a toast that enters from the bottom and leaves to the right; a dropdown scaling from its centre; reduced motion killing every transition, so a saved state never shows.
**✓ RIGHT.** The row collapses ~250ms while neighbors slide up to fill the space; rapid repeats coalesce into one scroll to the final position; reduced-motion swaps parallax for a static or minimal-fade treatment. The palette appears at once and a rare first-run moment keeps its flourish; tooltip 150ms; drawer 300ms in, 240ms out; the toast leaves through the bottom; the dropdown grows from its button; under reduced motion the saved state fades in.
**Crop.** DI-14.
**Score (0–10).**
- **0** — a spatial state change (delete, collapse, view switch) cuts instantly with the surrounding layout snapping, no transition *(source: About Face #15 "0", p.266; Designing Interfaces #3 "0", p.203)*.
- **2** — a transition exists but is a generic fade with no positional before→after relationship *(source: About Face #15 "3"; Designing Interfaces #3 "3")*.
- **3** — a continuous positional transition exists but runs outside the duration band of its role, the ~300ms class of a spatial move included (delays input), or repeated rapid input stacks linearly (10 presses = 10× duration, "punishment") *(source: Designing Interfaces #3 "3", p.204)*.
- **5 — THRESHOLD:** a continuous visual path from before-position to after-position renders ≤~300ms on every spatial state change; a modal, drawer, sheet or shared-element morph follows its band in test (e), 200 to 500ms, and the cap of about 300ms covers the other spatial changes *(source: About Face #15 "5-6"; Designing Interfaces #3 "5-6", p.204)*.
- **6** — + rapid repeated input coalesces into ONE animation to the final state rather than queuing serially *(source: Designing Interfaces #3 "7-8", p.204)*.
- **7** — + every emphasis-only animation has a `prefers-reduced-motion: reduce` branch that removes its movement and keeps its meaning (no parallax, no large-amplitude motion; fades and colour changes still show) *(source: Laws of UX #22 "5-6", p.102)*.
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
**Rule.** Hover/pressed/active/selected states on every interactive element confirm "the system heard you" before any network response. Every interactive component is drawn in all its states `[derived]`: default, hover, focus, active, disabled, loading and error; the focus state is a ring of 2px set 2px off the control in the action color (a focused field shows the same ring and may keep its action-colored border; never a soft 3px ring in its place). Hover lives only where a fine pointer exists, press shows on pointer-down, and no state changes the size of a box. Style setting, press and hover feel: Quiet by default (one property, one step); the design record may pick Tactile, where a press scales to 95 to 98% on pointer-down.
**Grounding.** *About Face*, Ch21, p.591; (Ch13, p.315). Mechanism: the state change is a local, zero-latency acknowledgment that closes the gesture loop before any round-trip — without it every click ends in doubt (and often a second, duplicate click). Mechanics and the screenshot-diff test live in AFFORD-5.
**Objective test.** AFFORD-5's pseudo-state screenshot diff: capture each interactive element at idle / hover / active (pressed) / selected; zero pixel change across the states = fail. The acknowledgment must be local and immediate — rendered before (and independent of) any network response. `[derived]` State sheet: each interactive component of the design shows its seven states (default, hover, focus, active, disabled, loading, error) or names the ones that cannot occur; a state that can occur and is not drawn = flag. Focus: a ring of ≥2px with a 2px offset in the action color (a field too, which may keep its action-colored border), visible on every ground of the screen; a focus shown by a color change alone = fail; the ring shows on keyboard focus only (a text field shows its focus on a click too, as the browser's own keyboard-focus state does) and never animates `[derived]`. Hover and press `[derived]`: a hover changes ONE property by one step: the ground or the border of a control, the underline or the colour of a text link (TYPE-6); no lift, tilt, scale or glow (the Tactile setting apart), and nothing moves a neighbour; a press goes one step further on the same property; an item with no link does nothing on hover. Precision: (1) hover styles sit inside `(hover: hover) and (pointer: fine)`, and keyboard focus shows the same state everywhere. (2) The pressed state shows in the first frame after contact. (3) The browser tap flash is off, every tappable element has its own pressed state, and there is no tap delay (`touch-action: manipulation`). (4) Measure boxes at rest, hover, focus and selected: any change in size, or a neighbour moving, = fail; a border exists in every state, and bold text reserves its width. (5) A button whose label changes (Save, Saving, Saved) keeps the width of its longest label. Press and hover feel setting: with Quiet (the default), hover and press change one property by one step. With Tactile picked, a press scales to 95 to 98%, never under it; on a showcase page a linked card lifts 2px and a linked photo zooms to 102 to 103%; hover never moves a neighbour.
**✗ WRONG.** A styled div-button identical across all states; the only sign a click registered is the page changing 600ms later. A select with no drawn disabled or error state, whose focus only tints the border by one shade. A tab that grows 2px when bold; a grey flash on tap; a hover stuck after a tap.
**✓ RIGHT.** Darken one step on hover, one step further on press, distinct selected state — instant local confirmation before the server replies. The select's seven states on one sheet, its focus a 2px ring set 2px off the control. A colour step on pointer-down; the tab reserves its bold width.
**Crop.** AF-03.
**Score (0–10).**
- **0** — a custom control has identical CSS across idle/hover/active states — zero pixel difference on click *(source: About Face #22 "0", p.591)*.
- **2** — one state (hover XOR pressed) is implemented across elements; the other gives no feedback *(source: About Face #22 "3")*.
- **3** — pliancy exists but is tied to/delayed by the network response rather than rendering instantly and independently of it (the only sign a click registered is the page changing later) *(source: About Face #22, p.591 mechanism)*.
- **5 — THRESHOLD:** idle, hover/focus, and pressed/active states are all visually distinguishable, rendering before any network round-trip *(source: About Face #22 "5-6", p.591)*.
- **6** — + a visible `:focus-visible` treatment exists on interactive elements for keyboard navigation *[derived — keyboard focus is the accessibility twin of the same "did that register" mechanism, About Face p.591]*; the focus ring is ≥2px, set 2px off the control, in the action color, on a field too *([derived])*.
- **7** — + selectable elements (tabs, rows, options) carry a persistent selected state clearly distinct at a glance from unselected siblings (not just detectable side-by-side) *(source: About Face #22 "7-8", mechanism extension)*.
- **9** — + the feedback is near-instant and plain to see: one clear step on hover, one step further on press, on the same property *(source: About Face #22 "7-8"/"9-10", p.591; the one-step reading [derived])*; each component is drawn in every state that can occur, disabled, loading and error included *([derived])*. With Tactile picked, the press scale is that further step.
- **10** — matches the ✓ case: unambiguous pliancy on every imperative control; automated hover/active screenshot diffs show zero controls with no visual delta *(source: About Face #22 "9-10", p.591)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — AF #22 high ("did that do something?" is a universal failure mode; base-level trust signal).

---

### FEED-8 — Motion follows the library canon
**Rule.** On any app built on a component library that ships its own motion set, motion and micro-interaction are implemented through that library's closed vocabulary and components, per its motion guide: entrance families with per-item stagger (never on menus, rows or tabs opened many times a day; its timing follows FEED-12), acknowledgment on every interactive element, grid-rows expansion on the settle ease, shimmer + elapsed timer for working states, word-by-word streaming, one automatic reduced-motion guard.
**Grounding.** A shared motion guide (its rules and anti-patterns) replaces per-feature motion: in one measured component library, before such a guide, 15 or more per-feature keyframe copies stood beside 7 uses of the shared motion utilities across about 100 components.
**Objective test.** Grep the app for `@keyframes`: every hit is either the library vocabulary or a documented component-specific keyframe with a reduced-motion guard. Every interactive element shows a visible hover and press delta (AF #22 test above). Working states >1s show the shimmer-label + elapsed grammar, streamed text lands word-by-word with a frontier caret that unmounts when settled.
**✗ WRONG.** A surface hand-rolls `fadeInUp` per feature; a caret rendered at the end of fully-painted text while "streaming"; a working label with no elapsed indication past 5s.
**✓ RIGHT.** List entrances via `nx-rise-in` + `--i`; the agent trace via `blocks/ai` `ThinkingTrace`; streaming via `StreamText` **in host-paced mode** — its DEFAULT mode replays an already-finished string on a timer, which is not streaming and must never ship as if it were.
**Weight.** medium (2) — consistency + AI-native feel signal; composes with FEED-1 tiers.

### FEED-9 — A state reads as itself [derived]
**Rule.** Each state has its own look, and a look promises a real state: a pending item never looks active; a sign of life (a pulse, a moving dot) shows an activity that runs now, never decoration; a chip marks a state that asks for an act, with its word and its mark `[derived]`: the normal state of a row is ink text with a small mark (COLOR-6), a row whose state asks for an act may carry ONE soft chip, in its state column, and a row never carries chips in several columns.
**Grounding.** Derived — no book states it; feedback from the person who picked the look named it, and two lines of this file entail it. *About Face*, quoted under FEED-7, Ch13, p.315 — feedback is rich when each state has its own look; a pending row drawn like an active one answers the question the state exists for with the wrong answer. *About Face*, quoted under FEED-7, Ch21, p.591 — a visual signal promises a fact; a pulsing dot or a row of green dots promises an activity or a health that nothing measures. Convergence: a signal that carries no state teaches the reader to ignore signals, and the next real one is missed (the chip on every value is the same failure in color).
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

### FEED-10 — Arrivals decelerate; nothing overshoots by default
**Rule.** Motion uses named ease-out curves for arrivals, never ease-in on interface elements, and overshoots only after a gesture with momentum.
**Grounding.** Outside sources, no book: the Emil Kowalski motion skills, impeccable, unslop, taste-skill and the dashboard design skill agree that interface arrivals decelerate. Credit: Damir Sokolovsky (unslop, CC BY 4.0).
**Objective test.** (1) Every timing function is a named token: enter or exit ease-out (for example `cubic-bezier(0.23, 1, 0.32, 1)`), a move on screen ease-in-out, a colour change ease, an elapsed-time fill linear. (2) An ease-in curve on an interface element = fail. (3) A bounce or overshoot outside a released drag = fail, unless the design record picks the Expressive value of the motion amount setting of FEED-5, on a showcase page. (4) A data mark never passes its final value.
**✗ WRONG.** A modal that eases in slowly and bounces to rest.
**✓ RIGHT.** The modal decelerates into place; a flung sheet may settle with a small bounce.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** an ease-in curve on an interface element, or a bounce with no gesture behind it.
- **5 — THRESHOLD:** every timing function is a named token, arrivals ease out, and nothing overshoots outside a released drag or a picked Expressive motion value on a showcase page.
- **10 — ✓** one curve family per kind of motion across the product, and no data mark passes its final value.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived from outside sources; one feel for all motion.

### FEED-11 — Only transform, opacity and colour move
**Rule.** Motion animates transform, opacity and colour only, names the properties it moves, and moves nothing on hover by more than 2px.
**Grounding.** Outside sources, no book: unslop, impeccable, taste-skill, the Emil Kowalski motion skills and the Vercel agent skills; animating layout properties makes motion stutter on weak devices. Credit: Damir Sokolovsky (unslop, CC BY 4.0).
**Objective test.** (1) A transition or keyframe on width, height, top, left, margin or padding = flag; an accordion height and a clip-path are the exceptions. (2) `transition: all` = fail. (3) `will-change` at rest, or on a large container, without a measured cause = flag. (4) A hover that moves an element by more than 2px = flag.
**✗ WRONG.** `transition: all .3s` on cards that grow on hover.
**✓ RIGHT.** `transition: background-color 150ms` and no movement.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** `transition: all`, or layout properties animated across the screen.
- **5 — THRESHOLD:** every motion names its properties, moves only transform, opacity and colour (accordion height and clip-path apart), and no hover moves an element by more than 2px.
- **10 — ✓** no `will-change` without a measured cause, on every surface of the product.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived from outside sources; smooth motion in every style.

### FEED-12 — Entrances are few, short and never hide content
**Rule.** A page has 1 load entrance at most, data appears final, and a working screen never reveals content on scroll.
**Grounding.** Outside sources, no book: unslop, impeccable, the Emil Kowalski motion skills, taste-skill and the dashboard design skill; a reveal costs a daily user time, and a showcase page may choose more by the motion amount setting. Credit: Damir Sokolovsky (unslop, CC BY 4.0).
**Objective test.** (1) At most 1 entrance on load: a fade and a rise of 6 to 20px on the main content. (2) On a working screen nothing fades, rises or staggers in as the page scrolls, and there is no parallax; a showcase page follows the motion amount setting of FEED-5. (3) Figures, charts and tables appear at their final values: no count-up, no bars growing from zero. (4) A panel and its content never both enter. (5) A stagger runs 30 to 80ms per item, uneven, and the group ends within about 300ms; it never runs on menus, rows or tabs opened many times a day. (6) Content is visible with scripts blocked; no readable text is blank after 700ms.
**✗ WRONG.** Dashboard cards that rise one by one on every load while the numbers count up.
**✓ RIGHT.** The dashboard paints final; one short fade on the first visit.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** figures count up or bars grow from zero, or readable text stays blank with scripts blocked.
- **5 — THRESHOLD:** 1 load entrance at most, no scroll reveal or parallax on a working screen, data final at first paint, no stagger on frequent menus, rows or tabs.
- **10 — ✓** every surface holds the same, and the one entrance plays on the first visit only.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** high (3): derived from outside sources; entrances on every load cost daily users time.

### FEED-13 — Motion never makes a person wait
**Rule.** No control is disabled, ignored or queued while an animation plays, and the state changes on the click.
**Grounding.** Outside sources, no book: the Emil Kowalski motion skills and the Vercel agent skills; an animation that blocks input turns motion into a delay.
**Objective test.** (1) Click an item at 50% of the open animation of a menu: the click lands. (2) A closing overlay stops catching clicks as soon as it starts to close, and focus returns to its trigger. (3) Anything triggered several times a second (toast, toggle, menu) uses a transition or spring, never a restarting keyframe, and ends in the last state. (4) The own state of a control (active tab, sort label) changes in the same frame while the content loads. (5) The page can scroll during a transition; a freeze over 400ms = fail.
**✗ WRONG.** A tab bar that ignores clicks until its slide finishes.
**✓ RIGHT.** The second click retargets the slide at once.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a control ignores or queues input while it animates.
- **5 — THRESHOLD:** every click during an animation lands, a closing overlay lets clicks through, and the state of the control changes in the same frame.
- **10 — ✓** repeated triggers retarget at once everywhere, and no transition freezes scrolling over 400ms.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** high (3): derived from outside sources; a blocked click reads as a broken control.

### FEED-14 — Content that moves by itself can be paused
**Rule.** Content that advances or moves by itself can be paused, stops while a person points at it, and never holds the primary content.
**Grounding.** WCAG 2.2.2 (Pause, Stop, Hide), as the taste-skill and Vercel reports cite it; moving content that cannot be stopped takes attention from the task.
**Objective test.** (1) A carousel, timed tab, rotating notice or marquee has a visible pause, stops on hover and focus, and holds no primary content (DENS-1). (2) A loop on a persistent element (pulse, glow, shimmer) runs only while a job runs; otherwise it plays once. (3) Anything moving for 5s or more beside other content has its pause in one place and size on every panel. (4) A loop out of view pauses. (5) No sound without the opt-in of a person. (6) No full-viewport moving background, and no slow oscillation near one cycle per 5s. (7) A demo loop starts on its finished picture.
**✗ WRONG.** A testimonial carousel with no pause that holds the pricing.
**✓ RIGHT.** A logo marquee with a pause that stops on hover; the pricing in the page.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** primary content sits in a carousel or loop that cannot be paused.
- **5 — THRESHOLD:** everything that moves by itself for 5s or more has a visible pause, stops on hover and focus, and holds no primary content.
- **10 — ✓** loops run only while a job runs, pause out of view, and no sound plays without an opt-in.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** high (3): WCAG level A, cited by outside sources.

### FEED-15 — Data that updates in place stays readable
**Rule.** Data that updates keeps the old values visible, moves each mark from old to new, and never shifts what a person is reading.
**Grounding.** Outside sources, no book: the dashboard design skill, the Vercel agent skills and the Emil Kowalski motion skills; a value that blanks or jumps loses the reader.
**Objective test.** (1) While new data loads, old figures stay visible and dimmed; nothing flashes to zero; an older response never overwrites a newer one. (2) A filter or range change morphs each mark from its old value, keyed by date. (3) A changing figure rolls in place at its own width. (4) A row that arrives after load takes a soft tint that fades in about 1200 to 1500ms. (5) A list never reorders under the pointer; new items wait behind a count pill and never insert above the reader. (6) A background refresh with unchanged data moves nothing. (7) Typing in a filter does not cross-fade the rows that stay.
**✗ WRONG.** A table that blanks and reshuffles while the user hovers a row.
**✓ RIGHT.** Old rows stay dimmed; "3 new" waits above the list.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** an update blanks the data, or rows reorder under the pointer.
- **5 — THRESHOLD:** old values stay visible while new ones load, no row moves under the pointer, and an older response never overwrites a newer one.
- **10 — ✓** each mark morphs from its old value, arrivals take a fading tint, and an unchanged refresh moves nothing.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived from outside sources; matters on every live data screen.
