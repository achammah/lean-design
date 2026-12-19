import DesignRules.Basic

/-! The rule file `feedback-status-motion.md` as source. -/

namespace DesignRules.Lib.FeedbackStatusMotion
open DesignRules

def prose1 : Block := .prose [
  [.text "# Feedback, Status & Motion"],
  [],
  [.text "The system tells you it heard you, what it's doing, and where things went. Pillars: 3."],
  [],
  [.text "---"],
  []
]

def FEED_1 : Rule := {
  id := .FEED_1
  title := "Feedback scales to measured duration"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Match feedback intensity to latency: ", .val .feedInstantUnder 0 [.sep "<", .num 0, .sep ".", .num 1, .sep "s"], .text " feels live, nothing extra; up to ", .val .feedSubtleCueAbout 0 [.sep "~", .num 0, .sep "s"], .text " a subtle cue; ", .val .feedProgressRange 0 [.num 0, .sep "–", .num 1, .sep "s"], .text " a visible animated progress indicator (real proportion when computable, not a stateless spinner); ", .val .feedLongWaitAbove 0 [.sep ">", .num 0, .sep "s"], .text " explicit status + time estimate + background option + cancel. A wait under ", .val .feedNoSpinnerUnder 0 [.num 0, .sep "ms"], .text " shows no spinner and no shimmer; a longer wait shows its status line from ", .val .feedNoSpinnerUnder 0 [.num 0, .sep "ms"], .text ". A sign of waiting that has appeared stays at least ", .val .feedLoaderMinimum 0 [.num 0, .sep "ms"], .text ", so that a quick answer never flickers (vercel-labs/web-interface-guidelines, MIT)."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face*, Ch17, p.422. Its Ch11 companion gives the same buckets with the escalation, Ch11, pp.265–266. Mechanism: the feedback tier is set by the MEASURED latency bucket, not by taste — under-feedback reads as a hang, over-feedback as noise."],
      .bullet [.text "*Designing Interfaces*, pp.409–410, citing Nielsen/Norman. Mechanism: a stateless spinner \"does not communicate a changing state,\" so where progress is computable the book requires the meter form (pp.409–410)."],
      .bullet [.text "*Laws of UX*, p.120, p.126. Mechanism: <400ms keeps the human-computer pace matched so \"neither has to wait on the other\" (p.119) — flow breaks are a productivity cost, not just annoyance."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Measure actual operation latency; bucket it against the four thresholds (", .val .feedInstantAtMost 0 [.sep "≤", .num 0, .sep ".", .num 1, .sep "s"], .text " / ", .val .feedSubtleCueAtMost 0 [.sep "≤", .num 0, .sep "s"], .text " / ", .val .feedProgressAtMost 0 [.sep "≤", .num 0, .sep "s"], .text " / ", .val .feedLongWaitAbove 0 [.sep ">", .num 0, .sep "s"], .text ") and check the implemented feedback matches the tier: nothing extra / one subtle cue / visible animated progress indicator / explicit status + time-remaining + cancel + background option. Interactive feedback (press → visible response) within ", .val .feedAckLatencyMax 0 [.num 0, .sep "ms"], .text " at p", .val .feedAckPercentile 0 [.num 0], .text " (RUM or synthetic timing). Fails: ", .val .feedIndicatorAbove 0 [.sep ">", .num 0, .sep "s"], .text " with no indicator; a stateless spinner where byte/step counts exist (known-progress operation); ", .val .feedLongWaitAbove 0 [.sep ">", .num 0, .sep "s"], .text " with no time estimate, no cancel, or no background path. Spinner floor: throttle an operation to ", .num .example "200ms", .text ": a loading indicator appears = fail; at ", .num .example "600ms", .text " a status shows, else fail (", .val .feedNoSpinnerUnder 0 [.sep "under ", .num 0, .sep "ms"], .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 25s report generation behind a static spinner, no estimate, no cancel; a 45s upload with known byte counts showing a generic circle. A spinner that flashes for 120ms on every save."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Generating, about 20s left\" with a filling bar, Cancel, and dismiss-and-notify; the upload showing percent and bytes processed vs. total. A save shows nothing under 300ms and \"Saving…\" from then on."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-15, LU-21; also Fig. 21-27 (Chrome tab-embedded progress, About Face p.634), Fig. 10-5 (Apple \"About a minute remaining\", Laws of UX p.126), Fig. 8-24 (Google Play install with prominent cancel X, Designing Interfaces p.416)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — any operation ", .num .rung ">1s", .text " runs with no indicator at all (UI reads as frozen) ", .source "*(source: About Face #38 \"0\"; Designing Interfaces #21 \"0\"; Laws of UX #27 \"0\")*", .text "."],
      .rung false 1 "1" [.text " — an indicator appears but is mismatched by ", .num .rung "≥2", .text " tiers from what the measured latency requires (e.g. only shown past ", .num .rung "10s", .text ", nothing below) *[derived — interpolates the AF ", .num .source "4", .text "-tier table's missing middle]*."],
      .rung false 2 "2" [.text " — a determinate operation (known byte/step count) hides its computable progress behind a stateless spinner ", .source "*(source: Designing Interfaces #21 \"3\")*", .text "."],
      .rung false 3 "3" [.text " — the feedback tier is exactly one step short of what the measured latency requires (e.g. a progress bar but no cancel button on a ", .num .example "15s", .text " operation) ", .source "*(source: About Face #38 \"3\", p.343)*", .text "."],
      .rung false 4 "4" [.text " — interactive acknowledgment (press→first visible response) lands ", .num .rung ">400ms", .text " but ", .num .rung "≤1s", .text " at p", .num .rung "95", .text " ", .source "*(source: Laws of UX p.119–120)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every operation's implemented feedback matches its measured latency bucket per the ", .val .feedTierCount 0 [.num 0], .text "-tier table (nothing extra / one subtle cue / visible animated progress / full explicit status), AND interactive acknowledgment ", .val .feedAckLatencyMax 0 [.sep "≤", .num 0, .sep "ms"], .text " at p", .val .feedAckPercentile 0 [.num 0], .text " ", .source "*(source: About Face #38 \"5-6\", Ch17 p.422 + Ch11 pp.265–266; Designing Interfaces #21 \"5-6\"; Laws of UX p.119–120, p.126)*", .text "."],
      .rung false 6 "6" [.text " — + every determinate operation shows real proportion (percent, bytes-of-total, step x/y) instead of a stateless spinner. NOT APPLICABLE to an INDETERMINATE operation (a token stream does not know its own length): score it on first-token latency, visible progressive arrival, and a working Stop — never mark it down for a proportion it cannot honestly compute ", .source "*(source: Designing Interfaces #21 \"5-6\"/\"7-8\", pp.409–410)*", .text "."],
      .rung false 7 "7" [.text " — + every ", .num .rung ">1s", .text " tier shows an accurate, updating time estimate (not a static guess) ", .source "*(source: About Face #38 \"7-8\")*", .text "."],
      .rung false 8 "8" [.text " — + every operation measured ", .val .feedLongWaitAbove 0 [.sep ">", .num 0, .sep "s"], .text " shows a time estimate AND a cancel control AND a background/dismiss path, all three together ", .source "*(source: About Face Ch11 pp.265–266; Laws of UX p.126)*", .text "."],
      .rung false 9 "9" [.text " — + the match holds consistently across every operation of that latency class on the surface, not just one instance *[derived — convergence of AF/DI/LU across surfaces]*."],
      .rung false 10 "10" [.text " — full top-tier match everywhere: progress bar, live time-remaining, cancel, and background-continue, as in Fig. ", .num .source "21-27", .text " (Chrome's tab-embedded progress) ", .source "*(source: About Face #38 \"9-10\", p.634)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — LU #27 high, AF #38 high, DI #21 high; unanimous."] } ]
  gap := [""]
}

def FEED_2 : Rule := {
  id := .FEED_2
  title := "Waits: engaged, transparent, progressing"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " An unavoidable wait shows all three at once: something moving (idleness aversion), what stage is happening (operational transparency), and advancement toward the goal (goal gradient) — never a silent ambiguous pause."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " *Laws of UX*, on Uber's Express POOL redesign addressing three wait-time ideas, idleness aversion, operational transparency and the goal gradient, each met by a design choice (p.69). Mechanism, p.69 — the triad manages perceived time when actual time can't shrink, and the measured payoff is fewer abandonments."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Any wait state exceeding ", .val .feedWaitAbout 0 [.sep "~", .num 0, .sep "s"], .text " shows simultaneously (a) an animated/moving element (not a static frozen frame), (b) a text description of the current stage (\"Finding your driver\" / \"Confirming payment\"), and (c) an indication of advancement (step indicator, percentage, or sequential status change). Any of the three missing = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A ride-booking screen shows only a static \"Please wait…\" label with no animation, no ETA, and no step description for the full duration of the search."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A pulsing map pin + \"Finding nearby drivers, usually under 2 min\" + a status update to \"Driver found, 4 min away\" once matched."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-15; Fig. 6-2 (Uber ride-request sequence, Laws of UX p.69)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a wait state ", .num .rung ">2s", .text " shows only a static \"Please wait…\" with no animation, no ETA, no step description ", .source "*(source: Laws of UX #16 \"0\", p.69)*", .text "."],
      .rung false 2 "2" [.text " — exactly one of the three elements (motion / stage text / advancement) is present ", .source "*(source: Laws of UX #16 \"3\", lower half)*", .text "."],
      .rung false 3 "3" [.text " — two of the three elements are present ", .source "*(source: Laws of UX #16 \"3\", upper half)*", .text "."],
      .rung false 4 "4" [.text " — all three elements exist on the surface but never appear on the same screen state at once (sequential/separate screens rather than simultaneous) *[derived — the rule's own simultaneity requirement, consistent with the Uber example's single-screen composition]*."],
      .rung false 5 "5 — THRESHOLD:" [.text " all three — (a) an animated/moving element, (b) stage-description text, (c) an incremental-progress signal — are simultaneously present for any wait ", .val .feedWaitAbove 0 [.sep ">", .num 0, .sep "s"], .text " ", .source "*(source: Laws of UX #16 \"5-6\", p.69)*", .text "."],
      .rung false 6 "6" [.text " — + the progress/advancement signal updates meaningfully at least once during a longer wait, not a single static message the whole time ", .source "*(source: Laws of UX #16 \"7-8\")*", .text "."],
      .rung false 8 "8" [.text " — + the stage text names the SPECIFIC current operation (\"Finding your driver\" / \"Confirming payment\"), not a generic \"Loading…\" ", .source "*(source: Laws of UX #16, p.69)*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ Uber case: animated pin + explicit ETA/how-it's-calculated + sequential status updates (\"Finding drivers\" → \"Driver found, ", .num .example "4", .text " min away\"), all three woven together and updating as the wait progresses ", .source "*(source: Laws of UX #16 \"9-10\", p.69, Fig. 6-2)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — sole expert line (LU #16) is medium-high, rounded up on its own rationale (tied to a measured business outcome, cleanly observable in any wait state); noted as a between-band call."] } ]
  gap := [""]
}

def FEED_3 : Rule := {
  id := .FEED_3
  title := "Optimistic UI for near-certain actions"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " High-success low-risk actions (like, comment, toggle) show the success state within one frame of the gesture, before the server responds, with a defined rollback on rare failure."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " *Laws of UX*, p.126. Mechanism: because such actions almost always succeed, paying the round-trip latency on every action to guard against a rare failure inverts the odds — the app \"seems faster than it actually is\" while the error path still covers the exception."] },
    { kind := .test, label := "Objective test.",
      head := [.text " For a near-always-successful, low-risk action: client-side state updates synchronously with the user gesture — within one animation frame, before the network response resolves (no spinner for the round-trip) — AND a defined rollback + error path exists that visibly reverts the optimistic state on failure. Either half missing = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Tapping \"like\" shows a loading spinner on the heart icon for the full 200–800ms network round-trip before filling in."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The heart fills instantly on tap; if the background request later fails, the icon reverts and a small error toast appears."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-21; Fig. 10-6 (Instagram comment shown as \"Posting…\" pre-confirmation, Laws of UX p.127)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a high-stakes/irreversible action fires optimistically before confirmation, OR a near-always-successful low-risk action blocks visual feedback for the full network round-trip ", .source "*(source: Laws of UX #28 \"0\", p.126; scoping guard `[derived]` — convergence with LU #29 \"deliberate friction can build trust\")*", .text "."],
      .rung false 2 "2" [.text " — no high-stakes misapplication, but optimistic treatment is inconsistent across low-risk actions of similar risk profile ", .source "*(source: Laws of UX #28 \"3\", p.126)*", .text "."],
      .rung false 3 "3" [.text " — consistently optimistic across qualifying actions, but no rollback/error path is defined for failure ", .source "*(source: Laws of UX #28 \"3\", p.126)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " client-side state updates to the success state within one animation frame of the gesture, before the network response resolves, AND a defined rollback/error path exists if the request later fails ", .source "*(source: Laws of UX #28 \"5-6\", p.126)*", .text "."],
      .rung false 7 "7" [.text " — + the rollback is graceful and clearly communicated (a toast, a visible revert animation) rather than a silent or jarring state flip ", .source "*(source: Laws of UX #28 \"7-8\", p.126)*", .text "."],
      .rung false 9 "9" [.text " — + applied to every qualifying near-certain action on the surface — none left blocking on the round-trip path *[derived — convergence of the \"", .num .marker "9-10", .text "\" \"applied consistently\" clause with the scoping requirement]*."],
      .rung false 10 "10" [.text " — matches the ✓ Instagram comment-posting case: apparent success is instant, rollback/error handling is present and unobtrusive, applied consistently to every appropriate low-risk action, with zero high-stakes leakage ", .source "*(source: Laws of UX #28 \"9-10\", p.126–127, Fig. 10-6)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — LU #28 medium (real perceived-speed win, narrowly scoped; misapplication is a defect)."] } ]
  gap := [""]
}

def FEED_4 : Rule := {
  id := .FEED_4
  title := "Skeletons preserve layout; loading never jumps"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Loading states reserve the final layout's geometry (skeleton placeholders), replaced progressively — never a blank screen, never a content pop that shifts what was visible. Every late arrival lands in space already held: a shift is fixed by holding the final size before the content arrives, never by fading or delaying it. A skeleton is the real component in its loading state, and the page frame renders at once."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " *Laws of UX:* where true speed isn't achievable, engineer perceived speed — \"skeleton screens, blur-up image loading, animated loaders\" (pp.119–126, Doherty Threshold chapter); past 1,000ms \"people begin thinking about other things\" (p.120), so the loading interval must look like the destination, not like absence. Mechanism: a skeleton that holds the loaded content's bounding boxes gives the eye a stable frame to parse early and prevents the re-orientation cost of content shifting under an already-reading user (Instagram skeleton screen, Fig. 10-2, p.123)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " The loading DOM reserves the same bounding-box dimensions as the loaded content — cumulative layout shift ", .val .feedClsTest 0 [.sep "≈ ", .num 0], .text " as placeholders are replaced. Blank-white intervals ", .val .feedBlankMax 0 [.sep ">~", .num 0, .sep "s"], .text " = fail; a content pop that displaces anything already visible = fail. Reservations: (", .num .marker "1", .text ") every image, video, embed and inline icon has its size or ratio set. (", .num .marker "2", .text ") A web font ships a fallback with generated metrics and `font-display: swap` or `optional`. (", .num .marker "3", .text ") A line is reserved under each field for its message. (", .num .marker "4", .text ") Toasts, banners and cookie notes are fixed overlays or in the first paint. (", .num .marker "5", .text ") The page reserves its scrollbar gutter. (", .num .marker "6", .text ") A third-party slot holds a min-height. (", .num .marker "7", .text ") A header that shrinks keeps its in-flow height. (", .num .marker "8", .text ") Full-height layout uses `svh`, and `dvh` only for app shells and overlays. (", .num .marker "9", .text ") Client-only state (sign-in, theme, a collapsed side bar) is resolved before first paint or held at final size. (", .num .marker "10", .text ") A list of fixed capacity keeps its height. Test throttled (", .num .example "Slow 4G", .text ", cache off) at ", .num .example "390", .text " and ", .num .example "1440", .text " wide, after interaction too. Skeletons: (", .num .marker "1", .text ") swap skeleton for content: no row changes height, bars fill the full line height, and the row count comes from the page size. (", .num .marker "2", .text ") An element present in both states (title, search, tabs) renders once, outside the loading region, and never dips. (", .num .marker "3", .text ") Header and navigation show at first paint while only the data region waits. (", .num .marker "4", .text ") An image shows a placeholder, then fades in over ", .val .feedImageFadeAbout 0 [.sep "about ", .num 0, .sep "ms"], .text "."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A feed shows a completely blank white screen for 2.5s, then all content pops in at once, shifting everything that was already visible. Content jumps 40px when the web font and the cookie bar arrive; the search box blinks out and back when results load."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Grey placeholder blocks matching each item's final geometry (avatar circle, two text lines, image rectangle), progressively replaced as data arrives — zero layout shift. A metric fallback font and the cookie bar as an overlay: nothing moves; the search box stays while only the list region fills."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-10; Fig. 10-2 (Instagram skeleton screen, Laws of UX p.123)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a completely blank white screen persists for the loading interval, then all content pops in at once, shifting anything already visible ", .source "*(source: Laws of UX #27 \"0\", pp.119–126)*", .text "."],
      .rung false 2 "2" [.text " — a loading indicator (spinner) exists but doesn't match the final layout's geometry; visible layout shift (CLS ", .num .rung ">0.25", .text ") once content arrives ", .source "*(source: Laws of UX #27 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — interactive response is fast for typical requests OR a skeleton is shown, but a blank-white interval of ", .num .rung "1–2.5s", .text " still occurs on at least one surface, or the shift reduction is only partial (CLS ", .num .rung "0.1–0.25", .text ") *[derived — splits LU #", .num .source "27", .text "'s \"", .num .marker "5-6", .text "\" band against its own CLS/blank-interval measure]*."],
      .rung false 5 "5 — THRESHOLD:" [.text " interactive response completes within ", .val .feedResponseTypical 0 [.sep "~", .num 0, .sep "ms"], .text " typical OR a skeleton/placeholder matching the final layout's bounding-box dimensions is shown (no blank white screen, CLS ", .val .feedClsPass 1 [.sep "≈ ", .num 0, .sep "/<", .num 1, .sep ".", .num 2], .text ") ", .source "*(source: Laws of UX #27 \"5-6\", pp.119–126)*", .text "."],
      .rung false 6 "6" [.text " — + placeholders are replaced progressively per-item/region as data arrives, rather than a single all-at-once swap ", .source "*(source: Laws of UX #27, Instagram skeleton mechanism, p.123, Fig. 10-2)*", .text "."],
      .rung false 8 "8" [.text " — + the fast-or-skeleton, zero-CLS pattern is applied consistently across every async/loading surface in the product, including the ", .val .feedLongWaitAbove 0 [.sep ">", .num 0, .sep "s"], .text " dual indicator (time estimate + progress) where relevant ", .source "*(source: Laws of UX #27 \"7-8\")*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ Instagram/Apple cases: skeleton precisely mirrors the content's structure (avatar circle, text lines, image rectangle at final positions) with zero CLS, applied everywhere relevant in the product ", .source "*(source: Laws of UX #27 \"9-10\", p.123–126)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — LU #27 high (measurable, business-outcome-linked perceived-speed engineering)."] } ]
  gap := [""]
}

def FEED_5 : Rule := {
  id := .FEED_5
  title := "Motion communicates spatial continuity, never decorates"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Transitions show where things came from and where they went, preserving the mental map; visually continuous, with a duration set by its role (a spatial move ", .val .feedTransitionAtMost 0 [.sep "≤", .num 0, .sep "ms"], .text ") and an exit shorter than its entrance; rapid repeated inputs coalesce into ONE animation; emphasis-motion is rationed and respects reduced-motion, with nothing essential conveyed by motion alone. Each animation names one purpose, and motion shrinks with how often a person sees it. Things leave the way they came, and every transition keeps its origin, timing family and chrome. Under reduced motion, movement goes and meaning stays: fades, colour changes and drag tracking remain, and decorative loops show a still. Style setting, motion amount: Standard by default (the durations of this rule and one page entrance); the design record may pick Minimal (state changes only) or Expressive. Expressive is for showcase pages only: one authored entrance of ", .val .feedShowcaseEntrance 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text " in steps of ", .val .feedShowcaseStep 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text "; scroll scenes follow the scrollbar and rest finished at both ends; playful elements may bounce a little. A working screen never takes Expressive."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face*, Ch11, p.266; per Saffer, transitions should keep context between views and states and give a virtual space that guides the user from state to state (p.267). Mechanism: motion's job is expressing relationships between objects across states — decoration that shows no before→after relationship does none of that work."],
      .bullet [.text "*Designing Interfaces*, p.203; about 300 milliseconds suits smooth scrolling, and for rapid repeats merge repeats into one animation so the user is not left waiting through seconds of motion (p.204). Mechanism: the animation serves orientation only up to the point it delays input — hence the fixed duration class and the coalescing rule."],
      .bullet [.text "*Laws of UX:* motion \"can trigger dizziness, nausea, headaches, or worse\" for users with BPPV, labyrinthitis, epilepsy, and migraine sensitivities (p.102). Mechanism: emphasis-motion is an accessibility hazard class, so it needs a dampened `prefers-reduced-motion` branch and can never be the sole carrier of a state."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Spatial state changes (delete, collapse, view switch) render a continuous path from before-position to after-position, ", .val .feedTransitionAtMost 0 [.sep "≤~", .num 0, .sep "ms"], .text "; an instant cut with no positional relationship = fail. (b) ", .val .feedRapidInputs 0 [.num 0], .text " rapid repeated inputs coalesce into ONE animation to the final state; duration stacking linearly per input (", .num .example "10×", .text " down-arrow = ", .num .example "10", .text " sequential animations) = fail. (c) Every emphasis animation has a `@media (prefers-reduced-motion: reduce)` branch that removes its movement and keeps its meaning: no translation, scale, overshoot or parallax plays; success and error states still show; menus fade; a press is a deeper tone; loops rest on their finished frame; a global ", .num .example "0.01ms", .text " kill that removes feedback = fail; no state is communicated by motion only. (d) Purpose and frequency: (", .num .marker "1", .text ") the motion list gives each animation one purpose (feedback, spatial continuity, state, bridging a jarring change, explanation, or delight on rare moments); an unlisted one is cut. (", .num .marker "2", .text ") Seen ", .val .feedDailyUsesFrequent 0 [.num 0], .text " times a day or more: no travel and no entrance, only a colour step for press and hover; seen tens of times: ", .val .feedFrequentMotionMax 0 [.num 0, .sep "ms or less"], .text ". (", .num .marker "3", .text ") An action started from the keyboard plays no motion. (", .num .marker "4", .text ") On a data screen motion shows what you point at, that a value changed, or where something went. (e) Durations by role: press and hover ", .val .feedPressHoverDuration 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text "; tooltip ", .val .feedTooltipDuration 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text "; menu or popover ", .val .feedPopoverDuration 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text "; spatial move ", .val .feedTransitionAtMost 0 [.num 0, .sep "ms or less"], .text "; modal, drawer, sheet or morph ", .val .feedOverlayDuration 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text "; data transition ", .val .feedDataTransitionDuration 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text ", a rolling number ", .val .feedRollingNumberMax 0 [.sep "up to ", .num 0, .sep "ms"], .text "; an authored showcase entrance ", .val .feedShowcaseEntrance 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text ". An exit runs ", .val .feedExitShorter 0 [.sep "about ", .num 0, .sep "%"], .text " shorter than its entrance. Outside its band, or an exit as long as its entrance, = flag. (f) Spatial grammar: (", .num .marker "1", .text ") an element leaves along its entry path, and a swipe dismisses along that axis. (", .num .marker "2", .text ") Forward moves content left, back moves it right, and sibling tabs fade or cut, never slide. (", .num .marker "3", .text ") A popover, menu or tooltip grows from its trigger, and only a modal grows from the centre. (", .num .marker "4", .text ") No entrance starts at scale zero: it starts at ", .val .feedEntranceScaleMin 0 [.num 0, .sep "%"], .text " or more. (", .num .marker "5", .text ") A resize scales its duration with the distance (", .val .feedResizeDuration 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text "). (", .num .marker "6", .text ") The parts of one component share one duration and curve family. (", .num .marker "7", .text ") A page slide travels ", .val .feedPageSlideAbout 0 [.sep "about ", .num 0, .sep "px"], .text ", not the whole width. (", .num .marker "8", .text ") Header, side bar and player stay still during a route change. (", .num .marker "9", .text ") In a cross-fade, old plus new opacity stays between ", .val .feedCrossFadeSum 0 [.num 0, .sep "% and ", .num 1, .sep "%"], .text ". (", .num .marker "10", .text ") Blur appears only during a change, ", .val .feedTransitionBlur 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ", never at rest. (", .num .marker "11", .text ") A morph keeps rounded corners, shows the new text sharp, and cuts when its target is not ready. (", .num .marker "12", .text ") A removed item leaves the layout at once, so neighbours close the gap while it fades. (", .num .marker "13", .text ") The active tab indicator slides as one element. (g) Motion amount setting: each motion fits the value the design record picks (Standard by default, Minimal or Expressive); Expressive on a working screen = fail. (h) Movement covers only enough to show direction. A text swap moves ", .val .feedTextSwapShift 0 [.num 0, .sep "px"], .text "; a dropdown or tooltip moves ", .val .feedDropdownShift 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ", away from its trigger; a drawer or side panel travels at most ", .val .feedDrawerTravelMax 0 [.num 0, .sep "%"], .text " of its own size. A small exit is a fade with a blur of ", .val .feedExitBlur 0 [.num 0, .sep "px"], .text " and a fixed upward move of ", .val .feedExitRise 0 [.num 0, .sep "px"], .text ", never the height of its container, in ", .val .feedExitDuration 0 [.num 0, .sep "ms"], .text " against an enter of ", .val .feedExitEnterDuration 0 [.num 0, .sep "ms"], .text "; a full slide-out is kept for exits whose destination matters. A list row enters with a fade and a slide of ", .val .feedRowSlide 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " over ", .val .feedRowEnterDuration 0 [.sep "about ", .num 0, .sep "ms"], .text ", and leaves with a fade and a collapse over ", .val .feedRowCollapseDuration 0 [.sep "about ", .num 0, .sep "ms"], .text ". (i) Spring or curve follows the cause. A spring suits motion that is physical, living or interruptible: a drag with momentum, a sheet, a morph, a slider thumb, a gesture cut off mid-flight, a decorative pointer tracking (never on a functional graph). A change that the system starts, such as an announcement arriving, uses an easing curve, never a spring; a continuous loop is linear; a colour or opacity change never takes a spring. (j) Content replaced in place cross-fades. Both states stay mounted so the exit can animate, one in the flow to set the size and the other stacked over it in the same cell. In a small container, or between similar views, the cross-fade carries a shift of ", .val .feedSmallContainerShift 0 [.num 0, .sep "px"], .text " and a light blur in place of a full slide. (k) Entrance by overlay type: a popover or tooltip starts at a scale of ", .val .feedPopoverStartScale 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ", a modal or panel at ", .val .feedModalStartScale 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ", with the backdrop fading alongside the modal. An overlay fades in over ", .val .feedOverlayEnterDuration 0 [.sep "about ", .num 0, .sep "ms"], .text " and out over ", .val .feedOverlayExitDuration 0 [.sep "about ", .num 0, .sep "ms"], .text ". A drawer slides in from its own edge."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A deleted row vanishing with the list snapping up; 10 down-arrows queuing 3 seconds of back-to-back scroll animation; a parallax hero ignoring the OS motion setting. A command palette that slides in 300ms on every keystroke; a tooltip that takes 400ms; a drawer closing slower than it opened; a toast that enters from the bottom and leaves to the right; a dropdown scaling from its centre; reduced motion killing every transition, so a saved state never shows."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The row collapses ~250ms while neighbors slide up to fill the space; rapid repeats coalesce into one scroll to the final position; reduced-motion swaps parallax for a static or minimal-fade treatment. The palette appears at once and a rare first-run moment keeps its flourish; tooltip 150ms; drawer 300ms in, 240ms out; the toast leaves through the bottom; the dropdown grows from its button; under reduced motion the saved state fades in."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-14."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a spatial state change (delete, collapse, view switch) cuts instantly with the surrounding layout snapping, no transition ", .source "*(source: About Face #15 \"0\", p.266; Designing Interfaces #3 \"0\", p.203)*", .text "."],
      .rung false 2 "2" [.text " — a transition exists but is a generic fade with no positional before→after relationship ", .source "*(source: About Face #15 \"3\"; Designing Interfaces #3 \"3\")*", .text "."],
      .rung false 3 "3" [.text " — a continuous positional transition exists but runs outside the duration band of its role, the ", .val .feedTransitionAbout 0 [.sep "~", .num 0, .sep "ms"], .text " class of a spatial move included (delays input), or repeated rapid input stacks linearly (", .num .example "10", .text " presses = ", .num .example "10×", .text " duration, \"punishment\") ", .source "*(source: Designing Interfaces #3 \"3\", p.204)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " a continuous visual path from before-position to after-position renders ", .val .feedTransitionAtMost 0 [.sep "≤~", .num 0, .sep "ms"], .text " on every spatial state change; a modal, drawer, sheet or shared-element morph follows its band in test (e), ", .val .feedOverlayDuration 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text ", and the cap of about ", .val .feedTransitionAtMost 0 [.num 0, .sep "ms"], .text " covers the other spatial changes ", .source "*(source: About Face #15 \"5-6\"; Designing Interfaces #3 \"5-6\", p.204)*", .text "."],
      .rung false 6 "6" [.text " — + rapid repeated input coalesces into ONE animation to the final state rather than queuing serially ", .source "*(source: Designing Interfaces #3 \"7-8\", p.204)*", .text "."],
      .rung false 7 "7" [.text " — + every emphasis-only animation has a `prefers-reduced-motion: reduce` branch that removes its movement and keeps its meaning (no parallax, no large-amplitude motion; fades and colour changes still show) ", .source "*(source: Laws of UX #22 \"5-6\", p.102)*", .text "."],
      .rung false 8 "8" [.text " — + applied consistently across every similar state change and every animated element on the surface, not just one case ", .source "*(source: About Face #15 \"7-8\"; Laws of UX #22 \"7-8\")*", .text ". the choice of spring or curve follows test point (i) ", .source "*(source: emilkowalski/skills, jakubkrehel/skills, raphaelsalaja/userinterface-wiki)*", .text "."],
      .rung false 9 "9" [.text " — + no state is communicated by motion alone — every motion-conveyed state also has a static cue (color/label/position) ", .source "*(source: Laws of UX #22, p.102 mechanism)*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ macOS-dock/iOS-flick class: motion itself communicates where things came from/went, zero decorative excess, reduced-motion fully handled everywhere ", .source "*(source: About Face #15 \"9-10\", Fig. 11-10; Designing Interfaces #3 \"9-10\", Fig. 3-62; Laws of UX #22 \"9-10\")*", .text ". Small moves, exits and row changes keep the distances and times of test point (h) ", .source "*(source: jakubkrehel/make-interfaces-feel-better, jakubkrehel/skills, referodesign/refero_skill, nextlevelbuilder/ui-ux-pro-max-skill)*", .text ". Each overlay type keeps the start scale, the in and out times and the edge of test point (k) ", .source "*(source: emilkowalski/skills, jakubkrehel/skills, referodesign/refero_skill)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — AF #15 med, DI #3 med, LU #22 low-med; majority med (LU's low-med noted — its lens is the reduced-motion accessibility slice only)."] } ]
  gap := [""]
}

def FEED_6 : Rule := {
  id := .FEED_6
  title := "Peaks and endings carry the verdict"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Users judge a whole flow by its most intense moment and its ending, not the average; the completion/confirmation/recovery screens deserve craft at least equal to the middle, and negative peaks weigh heavier than positive ones — prevent them first."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " *Laws of UX*, p.65. Evidence: Kahneman's cold-water experiment — participants preferred repeating a LONGER, objectively-more-painful trial because it ended less painfully — and the colonoscopy studies, where patients with the objectively longer procedure that ended gently \"rated their overall experience as less unpleasant\" and \"were more likely to return for subsequent procedures\" (p.66). On the negative side, p.74, same memory-bias family as peak-end, p.67. Mechanism: memory samples the peak and the end, not the integral — so a review that only averages severity mis-weights a single rage moment or a dead ending, and preventing negative peaks (e.g., inline validation) beats polishing the average."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Audit two moments in isolation from the rest of the flow: (", .num .marker "1", .text ") the single most emotionally intense step (error / wait / celebration) shows deliberate design investment — not a bare default browser/OS state; (", .num .marker "2", .text ") the final screen contains more than a bare system-default \"Success\" toast — matching the flow's polish, summarizing what happened, offering the next action. Both yes = pass; and no severity-averaged review may outvote a failing peak or ending."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Five illustrated onboarding steps ending on a grey browser alert \"Setup complete.\""] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A final screen at step-1-level polish with a personalized summary of what was set up and a clear next action."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (studies are data-only); Fig. 6-1 (Spotify Wrapped, Laws of UX p.68) is the adjacent visual for a designed peak moment."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — the flow's most intense moment AND its ending are both bare system defaults (e.g. a polished flow ending on a plain gray browser alert \"Setup complete\") ", .source "*(source: Laws of UX #14 \"0\", pp.65–66)*", .text "."],
      .rung false 2 "2" [.text " — of the two moments, the one with investment is only above-default and generic (styled but no summary/next action for the ending, or partially-designed custom styling around a default control for the peak) *[derived — splits LU #", .num .source "14", .text "'s \"", .num .marker "3", .text "\" band by which moment carries the partial credit]*."],
      .rung false 3 "3" [.text " — one of the two moments (peak or ending) received deliberate design investment, but the other remains a bare default ", .source "*(source: Laws of UX #14 \"3\", pp.65–66)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " BOTH the single most emotionally intense step (error/wait/celebration) AND the final screen show deliberate design investment beyond a bare default state ", .source "*(source: Laws of UX #14 \"5-6\", pp.65–66)*", .text "."],
      .rung false 7 "7" [.text " — + the ending includes a personalized summary of what happened and a clear next action, not a generic success state ", .source "*(source: Laws of UX #14 \"7-8\", pp.65–66)*", .text "."],
      .rung false 8 "8" [.text " — + foreseeable negative peaks are pre-empted before they occur (inline validation instead of submit-and-reject; a warned wait instead of a hang) rather than merely handled gracefully after the fact ", .source "*(source: Laws of UX #15 \"negativity bias\", p.74; [derived] convergence with #14's peak framing)*", .text "."],
      .rung false 9 "9" [.text " — + the audit treats a failing peak or ending as failing the whole flow, regardless of the average of the other steps ", .source "*(source: Laws of UX #14, p.65 mechanism)*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ redesigned-ending case: final screen matches the rest of the flow's polish, with a personalized summary and next action, negative peaks pre-empted, and the peak-weighted verdict applied throughout ", .source "*(source: Laws of UX #14 \"9-10\", pp.65–68, Fig. 6-1)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — LU #14 high, LU #15 medium-high; majority high (a single moment can override the whole recalled verdict)."] } ]
  gap := [""]
}

def FEED_7 : Rule := {
  id := .FEED_7
  title := "Interaction pliancy (micro-feedback)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Hover/pressed/active/selected states on every interactive element confirm \"the system heard you\" before any network response. Every interactive component is drawn in all its states `[derived]`: default, hover, focus, active, disabled, loading and error; the focus state is a ring of ", .val .feedFocusRingWidth 0 [.num 0, .sep "px"], .text " set ", .val .feedFocusRingOffset 0 [.num 0, .sep "px"], .text " off the control in the action color (a focused field shows the same ring and may keep its action-colored border; never a soft ", .val .feedFieldRing 0 [.num 0, .sep "px"], .text " ring in its place). Hover lives only where a fine pointer exists, press shows on pointer-down, and no state changes the size of a box. Style setting, press and hover feel: Quiet by default (one property, one step); the design record may pick Tactile, where a press scales to ", .val .feedPressScaleTactile 0 [.num 0, .sep " to ", .num 1, .sep "%"], .text " on pointer-down."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " *About Face*, Ch21, p.591; (Ch13, p.315). Mechanism: the state change is a local, zero-latency acknowledgment that closes the gesture loop before any round-trip — without it every click ends in doubt (and often a second, duplicate click). Mechanics and the screenshot-diff test live in ", .ref .AFFORD_5, .text "."] },
    { kind := .test, label := "Objective test.",
      head := [.text " ", .ref .AFFORD_5, .text "'s pseudo-state screenshot diff: capture each interactive element at idle / hover / active (pressed) / selected; zero pixel change across the states = fail. The acknowledgment must be local and immediate — rendered before (and independent of) any network response. `[derived]` State sheet: each interactive component of the design shows its seven states (default, hover, focus, active, disabled, loading, error) or names the ones that cannot occur; a state that can occur and is not drawn = flag. Focus: a ring of ", .val .feedFocusRingMin 0 [.sep "≥", .num 0, .sep "px"], .text " with a ", .val .feedFocusRingOffset 0 [.num 0, .sep "px"], .text " offset in the action color (a field too, which may keep its action-colored border), visible on every ground of the screen; a focus shown by a color change alone = fail; the ring shows on keyboard focus only (a text field shows its focus on a click too, as the browser's own keyboard-focus state does) and never animates `[derived]`. Hover and press `[derived]`: a hover changes ONE property by one step: the ground or the border of a control, the underline or the colour of a text link (", .ref .TYPE_6, .text "); no lift, tilt, scale or glow (the Tactile setting apart), and nothing moves a neighbour; a press goes one step further on the same property; an item with no link does nothing on hover. Precision: (", .num .marker "1", .text ") hover styles sit inside `(hover: hover) and (pointer: fine)`, and keyboard focus shows the same state everywhere. (", .num .marker "2", .text ") The pressed state shows in the first frame after contact. (", .num .marker "3", .text ") The browser tap flash is off, every tappable element has its own pressed state, and there is no tap delay (`touch-action: manipulation`). (", .num .marker "4", .text ") Measure boxes at rest, hover, focus and selected: any change in size, or a neighbour moving, = fail; a border exists in every state, and bold text reserves its width. (", .num .marker "5", .text ") A button whose label changes (Save, Saving, Saved) keeps the width of its longest label. Press and hover feel setting: with Quiet (the default), hover and press change one property by one step. With Tactile picked, a press scales to ", .val .feedPressScaleTactile 0 [.num 0, .sep " to ", .num 1, .sep "%"], .text ", never under it; on a showcase page a linked card lifts ", .val .feedHoverMoveMax 0 [.num 0, .sep "px"], .text " and a linked photo zooms to ", .val .feedShowcasePhotoZoom 0 [.num 0, .sep " to ", .num 1, .sep "%"], .text "; hover never moves a neighbour. The focus indicator holds ", .val .colorNonTextContrast 0 [.num 0, .sep ":", .num 1], .text " on its full outline against each colour behind it, and against the control's own unfocused look; its colour has its own value in each theme (a dark ring on the light theme, a light ring on the dark one)."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A styled div-button identical across all states; the only sign a click registered is the page changing 600ms later. A select with no drawn disabled or error state, whose focus only tints the border by one shade. A tab that grows 2px when bold; a grey flash on tap; a hover stuck after a tap."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Darken one step on hover, one step further on press, distinct selected state — instant local confirmation before the server replies. The select's seven states on one sheet, its focus a 2px ring set 2px off the control. A colour step on pointer-down; the tab reserves its bold width."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-03."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a custom control has identical CSS across idle/hover/active states — zero pixel difference on click ", .source "*(source: About Face #22 \"0\", p.591)*", .text "."],
      .rung false 2 "2" [.text " — one state (hover XOR pressed) is implemented across elements; the other gives no feedback ", .source "*(source: About Face #22 \"3\")*", .text "."],
      .rung false 3 "3" [.text " — pliancy exists but is tied to/delayed by the network response rather than rendering instantly and independently of it (the only sign a click registered is the page changing later) ", .source "*(source: About Face #22, p.591 mechanism)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " idle, hover/focus, and pressed/active states are all visually distinguishable, rendering before any network round-trip ", .source "*(source: About Face #22 \"5-6\", p.591)*", .text "."],
      .rung false 6 "6" [.text " — + a visible `:focus-visible` treatment exists on interactive elements for keyboard navigation *[derived — keyboard focus is the accessibility twin of the same \"did that register\" mechanism, About Face p.", .num .source "591", .text "]*; the focus ring is ", .val .feedFocusRingMin 0 [.sep "≥", .num 0, .sep "px"], .text ", set ", .val .feedFocusRingOffset 0 [.num 0, .sep "px"], .text " off the control, in the action color, on a field too ", .source "*([derived])*", .text ". the indicator holds ", .val .colorNonTextContrast 0 [.num 0, .sep ":", .num 1], .text " over its full outline and against the unfocused look, and its colour flips with the theme ", .source "*(source: jakubkrehel/skills, nextlevelbuilder/ui-ux-pro-max-skill, wshobson/agents)*", .text "."],
      .rung false 7 "7" [.text " — + selectable elements (tabs, rows, options) carry a persistent selected state clearly distinct at a glance from unselected siblings (not just detectable side-by-side) ", .source "*(source: About Face #22 \"7-8\", mechanism extension)*", .text "."],
      .rung false 9 "9" [.text " — + the feedback is near-instant and plain to see: one clear step on hover, one step further on press, on the same property ", .source "*(source: About Face #22 \"7-8\"/\"9-10\", p.591; the one-step reading [derived])*", .text "; each component is drawn in every state that can occur, disabled, loading and error included ", .source "*([derived])*", .text ". With Tactile picked, the press scale is that further step."],
      .rung false 10 "10" [.text " — matches the ✓ case: unambiguous pliancy on every imperative control; automated hover/active screenshot diffs show zero controls with no visual delta ", .source "*(source: About Face #22 \"9-10\", p.591)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — AF #22 high (\"did that do something?\" is a universal failure mode; base-level trust signal)."] } ]
  gap := ["", "---", ""]
}

def FEED_8 : Rule := {
  id := .FEED_8
  title := "Motion follows the library canon"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " On any app built on a component library that ships its own motion set, motion and micro-interaction are implemented through that library's closed vocabulary and components, per its motion guide: entrance families with per-item stagger (never on menus, rows or tabs opened many times a day; its timing follows ", .ref .FEED_12, .text "), acknowledgment on every interactive element, grid-rows expansion on the settle ease, shimmer + elapsed timer for working states, word-by-word streaming, one automatic reduced-motion guard."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " A shared motion guide (its rules and anti-patterns) replaces per-feature motion: in one measured component library, before such a guide, 15 or more per-feature keyframe copies stood beside 7 uses of the shared motion utilities across about 100 components."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Grep the app for `@keyframes`: every hit is either the library vocabulary or a documented component-specific keyframe with a reduced-motion guard. Every interactive element shows a visible hover and press delta (AF #", .num .source "22", .text " test above). Working states ", .val .feedIndicatorAbove 0 [.sep ">", .num 0, .sep "s"], .text " show the shimmer-label + elapsed grammar, streamed text lands word-by-word with a frontier caret that unmounts when settled."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A surface hand-rolls `fadeInUp` per feature; a caret rendered at the end of fully-painted text while \"streaming\"; a working label with no elapsed indication past 5s."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " List entrances via `nx-rise-in` + `--i`; the agent trace via `blocks/ai` `ThinkingTrace`; streaming via `StreamText` **in host-paced mode** — its DEFAULT mode replays an already-finished string on a timer, which is not streaming and must never ship as if it were."] },
    { kind := .weight, label := "Weight.",
      head := [.text " medium (2) — consistency + AI-native feel signal; composes with ", .ref .FEED_1, .text " tiers."] } ]
  gap := [""]
}

def FEED_9 : Rule := {
  id := .FEED_9
  title := "A state reads as itself [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Each state has its own look, and a look promises a real state: a pending item never looks active; a sign of life (a pulse, a moving dot) shows an activity that runs now, never decoration; a chip marks a state that asks for an act, with its word and its mark `[derived]`: the normal state of a row is ink text with a small mark (", .ref .COLOR_6, .text "), a row whose state asks for an act may carry ONE soft chip, in its state column, and a row never carries chips in several columns."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived — no book states it; feedback from the person who picked the look named it, and two lines of this file entail it. *About Face*, quoted under ", .ref .FEED_7, .text ", Ch13, p.315 — feedback is rich when each state has its own look; a pending row drawn like an active one answers the question the state exists for with the wrong answer. *About Face*, quoted under ", .ref .FEED_7, .text ", Ch21, p.591 — a visual signal promises a fact; a pulsing dot or a row of green dots promises an activity or a health that nothing measures. Convergence: a signal that carries no state teaches the reader to ignore signals, and the next real one is missed (the chip on every value is the same failure in color)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Lay the states of one object side by side (pending, active, done, failed, paused): each pair differs on ", .val .feedStateChannels 0 [.sep "≥", .num 0], .text " channels (", .ref .DATA_9, .text "); pending drawn like active = fail. (b) Each moving or colored sign of life maps to a live fact (a job that runs, a connection that is open); a pulsing dot or a row of green dots that maps to none = fail; a sign of a real wait is feedback (", .ref .FEED_2, .text "). (c) `[derived]` Count the chips of one row: one soft chip in the state column is allowed where the state asks for an act; a soft chip on a normal state, or on every row of a list = fail (", .ref .COLOR_3, .text "); chips in two or more columns of the same row = flag."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A list where \"Pending\" and \"Active\" share one green pill, a dot pulses beside the logo, and every cell of the status, type and owner columns is a colored chip."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The state column in ink text with a small mark: a clock for \"Pending\", a dot for \"Active\"; the one soft chip is red with its icon for \"Failed\", the state that asks for an act; the only thing that moves is the bar of the import that is running."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a pending or failed item is drawn like an active one, OR a sign of life (a pulse, a row of green dots) maps to no live fact ", .source "*([derived])*", .text "."],
      .rung false 2 "2" [.text " — the states differ on one weak channel only (a shade), or a decorative sign of life remains beside real ones ", .source "*([derived])*", .text "."],
      .rung false 4 "4" [.text " — the states are distinct, but a row carries chips in two or more columns ", .source "*([derived])*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every state of an object has its own look on ", .val .feedStateChannels 0 [.sep "≥", .num 0], .text " channels; every sign of life maps to a live fact; no pending item is drawn as active ", .source "*([derived])*", .text "."],
      .rung false 6 "6" [.text " — + a soft chip only on the rows whose state asks for an act, at most one per row, in the state column; every other state and value is plain text ", .source "*([derived])*", .text "."],
      .rung false 7 "7" [.text " — + each state carries its word with its mark, never color alone (", .ref .DATA_9, .text ") ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + one state looks the same on every screen of the product ", .source "*([derived])*", .text "."],
      .rung false 10 "10" [.text " — a fresh screenshot at rest suffices to say the state of every object in view, and nothing moves that is not running ", .source "*([derived])*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no object with a state). On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived principle with no direct expert weight line; seeded by ", .ref .FEED_7, .text " (high)."] } ]
  gap := [""]
}

def FEED_10 : Rule := {
  id := .FEED_10
  title := "Arrivals decelerate; nothing overshoots by default"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Motion uses named ease-out curves for arrivals, never ease-in on interface elements, and overshoots only after a gesture with momentum."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book: the Emil Kowalski motion skills, impeccable, unslop, taste-skill and the dashboard design skill agree that interface arrivals decelerate. Credit: Damir Sokolovsky (unslop, CC BY 4.0)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") Every timing function is a named token: enter or exit ease-out (for example `", .num .example "cubic-bezier(0.23, 1, 0.32, 1)", .text "`), a move on screen ease-in-out, a colour change ease, an elapsed-time fill linear. (", .num .marker "2", .text ") An ease-in curve on an interface element = fail. (", .num .marker "3", .text ") A bounce or overshoot outside a released drag, or above the band of point (", .num .marker "7", .text "), = fail, unless the design record picks the Expressive value of the motion amount setting of ", .ref .FEED_5, .text ", on a showcase page. (", .num .marker "4", .text ") A data mark never passes its final value. (", .num .marker "5", .text ") The stronger custom curves (a snappy ease-out, a snappy ease-in-out and a drawer curve) are defined as tokens, since the built-in easings are too weak, and no curve is invented per use or approximated from a familiar one. A counter or numeric roll-up takes a stronger ease-out than a panel. (", .num .marker "6", .text ") Durations (", .val .feedTokenDurations 0 [.num 0, .sep ", ", .num 1, .sep " and ", .num 2, .sep "ms"], .text " as fast, default and slow) and distances (", .val .feedTokenDistances 0 [.num 0, .sep ", ", .num 1, .sep " and ", .num 2, .sep "px"], .text ") are tokens too, each mapped to component classes. The token set is extended when a case needs it and never forked into a parallel one. (", .num .marker "7", .text ") A spring is set by duration and bounce: a default spring is critically damped, with no bounce and a response of ", .val .feedSpringResponse 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3, .sep "s"], .text "; bounce is added only when the gesture carried momentum, stays subtle in the band ", .val .feedSpringBounce 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ", and is larger on a smaller element. A stiffness of about ", .val .feedSpringStiffness 0 [.num 0], .text " with a damping of about ", .val .feedSpringDamping 0 [.num 0], .text " settles cleanly; a far stiffer and far less damped pair oscillates too much."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A modal that eases in slowly and bounces to rest."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The modal decelerates into place; a flung sheet may settle with a small bounce."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " an ease-in curve on an interface element, or a bounce with no gesture behind it."],
      .rung false 5 "5 — THRESHOLD:" [.text " every timing function is a named token, arrivals ease out, and nothing overshoots outside a released drag or a picked Expressive motion value on a showcase page."],
      .rung false 10 "10 — ✓" [.text " one curve family per kind of motion across the product, and no data mark passes its final value. durations and distances are tokens as well, and the set is extended and never forked ", .source "*(source: emilkowalski/skills, nextlevelbuilder/ui-ux-pro-max-skill, referodesign/refero_skill)*", .text ". Every spring holds the values of point (", .num .marker "7", .text ") of the test ", .source "*(source: emilkowalski/skills, expo/skills, raphaelsalaja/userinterface-wiki)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): derived from outside sources; one feel for all motion."] } ]
  gap := [""]
}

def FEED_11 : Rule := {
  id := .FEED_11
  title := "Only transform, opacity and colour move"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Motion animates transform, opacity and colour only, names the properties it moves, and moves nothing on hover by more than ", .val .feedHoverMoveMax 0 [.num 0, .sep "px"], .text "."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book: unslop, impeccable, taste-skill, the Emil Kowalski motion skills and the Vercel agent skills; animating layout properties makes motion stutter on weak devices. Credit: Damir Sokolovsky (unslop, CC BY 4.0)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") A transition or keyframe on width, height, top, left, margin or padding = flag; an accordion height and a clip-path are the exceptions. (", .num .marker "2", .text ") `transition: all` = fail. (", .num .marker "3", .text ") `will-change` at rest, or on a large container, without a measured cause = flag. (", .num .marker "4", .text ") A hover that moves an element by more than ", .val .feedHoverMoveMax 0 [.num 0, .sep "px"], .text " = flag. (", .num .marker "5", .text ") Animated properties are graded by cost. Transform and opacity alone stay on the compositor. Shadow, radius and colour force a repaint on each frame. Layout properties (size, spacing, offsets, border width) force a relayout. A property outside the first grade needs a stated reason. (", .num .marker "6", .text ") A compositing hint (will-change) names one of transform, opacity or filter, is never set to all, and is added only once a stutter in the first frame has been seen; every promoted layer costs memory, so the layers stay few and small and are checked with tooling; a hint also opens a stacking context. (", .num .marker "7", .text ") A large surface, or one with a blurred backdrop, is never animated; an animated blur stays within the band of ", .ref .FEED_5, .text ". (", .num .marker "8", .text ") Swap down a grade: scale instead of size, translate instead of offsets, fade the opacity and then set hidden so the element stops taking clicks; a shadow changes by fading a pseudo-element that carries the end shadow, or by a drop-shadow filter, never by transitioning the box-shadow."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " `transition: all .3s` on cards that grow on hover."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " `transition: background-color 150ms` and no movement."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " `transition: all`, or layout properties animated across the screen."],
      .rung false 5 "5 — THRESHOLD:" [.text " every motion names its properties, moves only transform, opacity and colour (accordion height and clip-path apart), and no hover moves an element by more than ", .val .feedHoverMoveMax 0 [.num 0, .sep "px"], .text ". no large or backdrop-blurred surface is animated ", .source "*(source: ibelick/skills, emilkowalski/skills, jakubkrehel/make-interfaces-feel-better, jakubkrehel/skills)*", .text "."],
      .rung false 10 "10 — ✓" [.text " no `will-change` without a measured cause, on every surface of the product. Properties are graded by cost with a swap-down for each, and a compositing hint stays rare and checked ", .source "*(source: emilkowalski/skills, ibelick/skills, jakubkrehel/make-interfaces-feel-better, jakubkrehel/skills, raphaelsalaja/userinterface-wiki)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): derived from outside sources; smooth motion in every style."] } ]
  gap := [""]
}

def FEED_12 : Rule := {
  id := .FEED_12
  title := "Entrances are few, short and never hide content"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A page has ", .val .feedLoadEntrancesMax 0 [.num 0], .text " load entrance at most, data appears final, and a working screen never reveals content on scroll."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book: unslop, impeccable, the Emil Kowalski motion skills, taste-skill and the dashboard design skill; a reveal costs a daily user time, and a showcase page may choose more by the motion amount setting. Credit: Damir Sokolovsky (unslop, CC BY 4.0)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") At most ", .val .feedLoadEntrancesMax 0 [.num 0], .text " entrance on load: a fade and a rise of ", .val .feedEntranceRise 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " on the main content. (", .num .marker "2", .text ") On a working screen nothing fades, rises or staggers in as the page scrolls, and there is no parallax; a showcase page follows the motion amount setting of ", .ref .FEED_5, .text ". (", .num .marker "3", .text ") Figures, charts and tables appear at their final values: no count-up, no bars growing from zero. (", .num .marker "4", .text ") A panel and its content never both enter. (", .num .marker "5", .text ") A stagger runs ", .val .feedStaggerStep 0 [.num 0, .sep " to ", .num 1, .sep "ms"], .text " per item, uneven, and the group ends within ", .val .feedStaggerGroupAbout 0 [.sep "about ", .num 0, .sep "ms"], .text "; it never runs on menus, rows or tabs opened many times a day. (", .num .marker "6", .text ") Content is visible with scripts blocked; no readable text is blank after ", .val .feedBlankTextMax 0 [.num 0, .sep "ms"], .text ". (", .num .marker "7", .text ") A list stagger runs ", .val .feedListStaggerMax 0 [.num 0, .sep "ms"], .text " or less per item, and about ", .val .feedStaggeredItemsMax 0 [.num 0], .text " items stagger at most. (", .num .marker "8", .text ") A staged entrance, kept for an infrequent moment (first load, a success, an empty state), splits the content into semantic chunks (title, description, actions) ", .val .feedChunkStagger 0 [.num 0, .sep "ms"], .text " apart, each fading in and rising ", .val .feedChunkRise 0 [.num 0, .sep "px"], .text " from a blur of ", .val .feedChunkBlur 0 [.num 0, .sep "px"], .text " over ", .val .feedChunkDuration 0 [.num 0, .sep "ms"], .text "; a headline split by words staggers ", .val .feedWordStagger 0 [.num 0, .sep "ms"], .text " apart. A routine interaction never staggers. (", .num .marker "9", .text ") A default state or a container never animates in on first render: a state swap plays only after a change, and a container keeps its natural size until it is measured, with no growth from zero. Only an intentional entrance plays on mount, checked on a full refresh. Items that wait for their turn hold their start state, and never flash the final state first."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Dashboard cards that rise one by one on every load while the numbers count up."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The dashboard paints final; one short fade on the first visit."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " figures count up or bars grow from zero, or readable text stays blank with scripts blocked."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .feedLoadEntrancesMax 0 [.num 0], .text " load entrance at most, no scroll reveal or parallax on a working screen, data final at first paint, no stagger on frequent menus, rows or tabs. A list stagger stays within its per-item step and its item count ", .source "*(source: raphaelsalaja/userinterface-wiki, nextlevelbuilder/ui-ux-pro-max-skill)*", .text ". A default state and a container do not animate in on first render, and waiting items hold their start state ", .source "*(source: jakubkrehel/make-interfaces-feel-better, jakubkrehel/skills, raphaelsalaja/userinterface-wiki, emilkowalski/skills)*", .text "."],
      .rung false 10 "10 — ✓" [.text " every surface holds the same, and the one entrance plays on the first visit only."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): derived from outside sources; entrances on every load cost daily users time."] } ]
  gap := [""]
}

def FEED_13 : Rule := {
  id := .FEED_13
  title := "Motion never makes a person wait"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " No control is disabled, ignored or queued while an animation plays, and the state changes on the click."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book: the Emil Kowalski motion skills and the Vercel agent skills; an animation that blocks input turns motion into a delay."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") Click an item at ", .num .example "50%", .text " of the open animation of a menu: the click lands. (", .num .marker "2", .text ") A closing overlay stops catching clicks as soon as it starts to close, and focus returns to its trigger. (", .num .marker "3", .text ") Anything triggered several times a second (toast, toggle, menu) uses a transition or spring, never a restarting keyframe, and ends in the last state. (", .num .marker "4", .text ") The own state of a control (active tab, sort label) changes in the same frame while the content loads. (", .num .marker "5", .text ") The page can scroll during a transition; a freeze over ", .val .feedScrollFreezeMax 0 [.num 0, .sep "ms"], .text " = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A tab bar that ignores clicks until its slide finishes."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The second click retargets the slide at once."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a control ignores or queues input while it animates."],
      .rung false 5 "5 — THRESHOLD:" [.text " every click during an animation lands, a closing overlay lets clicks through, and the state of the control changes in the same frame."],
      .rung false 10 "10 — ✓" [.text " repeated triggers retarget at once everywhere, and no transition freezes scrolling over ", .val .feedScrollFreezeMax 0 [.num 0, .sep "ms"], .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): derived from outside sources; a blocked click reads as a broken control."] } ]
  gap := [""]
}

def FEED_14 : Rule := {
  id := .FEED_14
  title := "Content that moves by itself can be paused"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Content that advances or moves by itself can be paused, stops while a person points at it, and never holds the primary content."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " WCAG 2.2.2 (Pause, Stop, Hide), as the taste-skill and Vercel reports cite it; moving content that cannot be stopped takes attention from the task."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") A carousel, timed tab, rotating notice or marquee has a visible pause, stops on hover and focus, and holds no primary content (", .ref .DENS_1, .text "). (", .num .marker "2", .text ") A loop on a persistent element (pulse, glow, shimmer) runs only while a job runs; otherwise it plays once. (", .num .marker "3", .text ") Anything moving for ", .val .feedAutoMotionPause 0 [.num 0, .sep "s"], .text " or more beside other content has its pause in one place and size on every panel. (", .num .marker "4", .text ") A loop out of view pauses. (", .num .marker "5", .text ") No sound without the opt-in of a person. (", .num .marker "6", .text ") No full-viewport moving background, and no slow oscillation near one cycle per ", .val .feedAutoMotionPause 0 [.num 0, .sep "s"], .text ". (", .num .marker "7", .text ") A demo loop starts on its finished picture."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A testimonial carousel with no pause that holds the pricing."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A logo marquee with a pause that stops on hover; the pricing in the page."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " primary content sits in a carousel or loop that cannot be paused."],
      .rung false 5 "5 — THRESHOLD:" [.text " everything that moves by itself for ", .val .feedAutoMotionPause 0 [.num 0, .sep "s"], .text " or more has a visible pause, stops on hover and focus, and holds no primary content."],
      .rung false 10 "10 — ✓" [.text " loops run only while a job runs, pause out of view, and no sound plays without an opt-in."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): WCAG level A, cited by outside sources."] } ]
  gap := [""]
}

def FEED_15 : Rule := {
  id := .FEED_15
  title := "Data that updates in place stays readable"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Data that updates keeps the old values visible, moves each mark from old to new, and never shifts what a person is reading."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book: the dashboard design skill, the Vercel agent skills and the Emil Kowalski motion skills; a value that blanks or jumps loses the reader."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") While new data loads, old figures stay visible and dimmed; nothing flashes to zero; an older response never overwrites a newer one. (", .num .marker "2", .text ") A filter or range change morphs each mark from its old value, keyed by date. (", .num .marker "3", .text ") A changing figure rolls in place at its own width. (", .num .marker "4", .text ") A row that arrives after load takes a soft tint that fades in ", .val .feedArrivalTintFade 0 [.sep "about ", .num 0, .sep " to ", .num 1, .sep "ms"], .text ". (", .num .marker "5", .text ") A list never reorders under the pointer; new items wait behind a count pill and never insert above the reader. (", .num .marker "6", .text ") A background refresh with unchanged data moves nothing. (", .num .marker "7", .text ") Typing in a filter does not cross-fade the rows that stay."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A table that blanks and reshuffles while the user hovers a row."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Old rows stay dimmed; \"3 new\" waits above the list."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " an update blanks the data, or rows reorder under the pointer."],
      .rung false 5 "5 — THRESHOLD:" [.text " old values stay visible while new ones load, no row moves under the pointer, and an older response never overwrites a newer one."],
      .rung false 10 "10 — ✓" [.text " each mark morphs from its old value, arrivals take a fading tint, and an unchanged refresh moves nothing."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): derived from outside sources; matters on every live data screen."] } ]
  gap := [""]
}

def FEED_16 : Rule := {
  id := .FEED_16
  title := "Sound and touch follow a real event"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A sound or a tick of the device marks an event that matters: done, failed, sent, snapped into place. It comes in the same frame as the visible change, at most ", .val .feedTicksPerAct 0 [.num 0], .text " per act, and never alone. None on hover, on typing, on scroll, or on what moves by itself."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "raphaelsalaja/userinterface-wiki (MIT): sound is kept for moments such as a payment or a fault, and a fault sounds gentle."],
      .bullet [.text "expo/skills (MIT): one tick for one act, in the same frame, and never as the only sign."],
      .bullet [.text "emilkowalski/skills (MIT): too many ticks teach people to ignore them."],
      .bullet [.text "pbakaus/impeccable (Apache License): sound asks for consent and respects the mute switch."],
      .bullet [.text "Mechanism: the ear cannot look away. A signal that fires on everything carries nothing."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Switch sound and ticks off: no information is lost. Switch them on and work for five minutes: count the signals per act, and none comes from scrolling, typing or a hover. A fault sounds gentle. The settings hold one switch for sound, apart from the volume of the device, and ", .ref .FEED_14, .text " asks for the opt-in."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Each key press clicks, and a saved form plays a tune."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One light tick when the dial snaps to the hour; a soft sound when the payment has arrived, with its line turning green."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a sound or a tick with no event, or an event told by sound alone `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " signals mark real events only, once, beside a visible change, and they can be switched off `[derived]`."],
      .rung false 10 "10 — ✓" [.text " a person knows with closed eyes whether it worked `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): only where a product uses sound or touch at all."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "feedback-status-motion.md"
  blocks := [prose1, .rule FEED_1, .rule FEED_2, .rule FEED_3, .rule FEED_4, .rule FEED_5, .rule FEED_6, .rule FEED_7, .rule FEED_8, .rule FEED_9, .rule FEED_10, .rule FEED_11, .rule FEED_12, .rule FEED_13, .rule FEED_14, .rule FEED_15, .rule FEED_16] }

end DesignRules.Lib.FeedbackStatusMotion
