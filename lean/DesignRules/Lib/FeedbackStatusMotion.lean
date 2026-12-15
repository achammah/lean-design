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
      head := [.text " Match feedback intensity to latency: ", .val .feedInstantUnder 0 [.sep "<", .num 0, .sep ".", .num 1, .sep "s"], .text " feels live, nothing extra; up to ", .val .feedSubtleCueAbout 0 [.sep "~", .num 0, .sep "s"], .text " a subtle cue; ", .val .feedProgressRange 0 [.num 0, .sep "–", .num 1, .sep "s"], .text " a visible animated progress indicator (real proportion when computable, not a stateless spinner); ", .val .feedLongWaitAbove 0 [.sep ">", .num 0, .sep "s"], .text " explicit status + time estimate + background option + cancel."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face*, Ch17, p.422. Its Ch11 companion gives the same buckets with the escalation, Ch11, pp.265–266. Mechanism: the feedback tier is set by the MEASURED latency bucket, not by taste — under-feedback reads as a hang, over-feedback as noise."],
      .bullet [.text "*Designing Interfaces*, pp.409–410, citing Nielsen/Norman. Mechanism: a stateless spinner \"does not communicate a changing state,\" so where progress is computable the book requires the meter form (pp.409–410)."],
      .bullet [.text "*Laws of UX*, p.120, p.126. Mechanism: <400ms keeps the human-computer pace matched so \"neither has to wait on the other\" (p.119) — flow breaks are a productivity cost, not just annoyance."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Measure actual operation latency; bucket it against the four thresholds (", .val .feedInstantAtMost 0 [.sep "≤", .num 0, .sep ".", .num 1, .sep "s"], .text " / ", .val .feedSubtleCueAtMost 0 [.sep "≤", .num 0, .sep "s"], .text " / ", .val .feedProgressAtMost 0 [.sep "≤", .num 0, .sep "s"], .text " / ", .val .feedLongWaitAbove 0 [.sep ">", .num 0, .sep "s"], .text ") and check the implemented feedback matches the tier: nothing extra / one subtle cue / visible animated progress indicator / explicit status + time-remaining + cancel + background option. Interactive feedback (press → visible response) within ", .val .feedAckLatencyMax 0 [.num 0, .sep "ms"], .text " at p", .val .feedAckPercentile 0 [.num 0], .text " (RUM or synthetic timing). Fails: ", .val .feedIndicatorAbove 0 [.sep ">", .num 0, .sep "s"], .text " with no indicator; a stateless spinner where byte/step counts exist (known-progress operation); ", .val .feedLongWaitAbove 0 [.sep ">", .num 0, .sep "s"], .text " with no time estimate, no cancel, or no background path."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 25s report generation behind a static spinner, no estimate, no cancel; a 45s upload with known byte counts showing a generic circle."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Generating, about 20s left\" with a filling bar, Cancel, and dismiss-and-notify; the upload showing percent and bytes processed vs. total."] },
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
      head := [.text " Loading states reserve the final layout's geometry (skeleton placeholders), replaced progressively — never a blank screen, never a content pop that shifts what was visible."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " *Laws of UX:* where true speed isn't achievable, engineer perceived speed — \"skeleton screens, blur-up image loading, animated loaders\" (pp.119–126, Doherty Threshold chapter); past 1,000ms \"people begin thinking about other things\" (p.120), so the loading interval must look like the destination, not like absence. Mechanism: a skeleton that holds the loaded content's bounding boxes gives the eye a stable frame to parse early and prevents the re-orientation cost of content shifting under an already-reading user (Instagram skeleton screen, Fig. 10-2, p.123)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " The loading DOM reserves the same bounding-box dimensions as the loaded content — cumulative layout shift ", .val .feedClsTest 0 [.sep "≈ ", .num 0], .text " as placeholders are replaced. Blank-white intervals ", .val .feedBlankMax 0 [.sep ">~", .num 0, .sep "s"], .text " = fail; a content pop that displaces anything already visible = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A feed shows a completely blank white screen for 2.5s, then all content pops in at once, shifting everything that was already visible."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Grey placeholder blocks matching each item's final geometry (avatar circle, two text lines, image rectangle), progressively replaced as data arrives — zero layout shift."] },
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
      head := [.text " Transitions show where things came from and where they went, preserving the mental map; ", .val .feedTransitionAbout 0 [.sep "~", .num 0, .sep "ms"], .text "-class, visually continuous; rapid repeated inputs coalesce into ONE animation; emphasis-motion is rationed and respects reduced-motion, with nothing essential conveyed by motion alone."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face*, Ch11, p.266; per Saffer, transitions should keep context between views and states and give a virtual space that guides the user from state to state (p.267). Mechanism: motion's job is expressing relationships between objects across states — decoration that shows no before→after relationship does none of that work."],
      .bullet [.text "*Designing Interfaces*, p.203; about 300 milliseconds suits smooth scrolling, and for rapid repeats merge repeats into one animation so the user is not left waiting through seconds of motion (p.204). Mechanism: the animation serves orientation only up to the point it delays input — hence the fixed duration class and the coalescing rule."],
      .bullet [.text "*Laws of UX:* motion \"can trigger dizziness, nausea, headaches, or worse\" for users with BPPV, labyrinthitis, epilepsy, and migraine sensitivities (p.102). Mechanism: emphasis-motion is an accessibility hazard class, so it needs a dampened `prefers-reduced-motion` branch and can never be the sole carrier of a state."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Spatial state changes (delete, collapse, view switch) render a continuous path from before-position to after-position, ", .val .feedTransitionAtMost 0 [.sep "≤~", .num 0, .sep "ms"], .text "; an instant cut with no positional relationship = fail. (b) ", .val .feedRapidInputs 0 [.num 0], .text " rapid repeated inputs coalesce into ONE animation to the final state; duration stacking linearly per input (", .num .example "10×", .text " down-arrow = ", .num .example "10", .text " sequential animations) = fail. (c) Every emphasis animation has a `@media (prefers-reduced-motion: reduce)` branch that disables or substantially dampens it (no parallax, no large-amplitude motion); no state is communicated by motion only."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A deleted row vanishing with the list snapping up; 10 down-arrows queuing 3 seconds of back-to-back scroll animation; a parallax hero ignoring the OS motion setting."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The row collapses ~250ms while neighbors slide up to fill the space; rapid repeats coalesce into one scroll to the final position; reduced-motion swaps parallax for a static or minimal-fade treatment."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-14."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a spatial state change (delete, collapse, view switch) cuts instantly with the surrounding layout snapping, no transition ", .source "*(source: About Face #15 \"0\", p.266; Designing Interfaces #3 \"0\", p.203)*", .text "."],
      .rung false 2 "2" [.text " — a transition exists but is a generic fade with no positional before→after relationship ", .source "*(source: About Face #15 \"3\"; Designing Interfaces #3 \"3\")*", .text "."],
      .rung false 3 "3" [.text " — a continuous positional transition exists but exceeds ", .val .feedTransitionAbout 0 [.sep "~", .num 0, .sep "ms"], .text " (delays input), or repeated rapid input stacks linearly (", .num .example "10", .text " presses = ", .num .example "10×", .text " duration, \"punishment\") ", .source "*(source: Designing Interfaces #3 \"3\", p.204)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " a continuous visual path from before-position to after-position renders ", .val .feedTransitionAtMost 0 [.sep "≤~", .num 0, .sep "ms"], .text " on every spatial state change ", .source "*(source: About Face #15 \"5-6\"; Designing Interfaces #3 \"5-6\", p.204)*", .text "."],
      .rung false 6 "6" [.text " — + rapid repeated input coalesces into ONE animation to the final state rather than queuing serially ", .source "*(source: Designing Interfaces #3 \"7-8\", p.204)*", .text "."],
      .rung false 7 "7" [.text " — + every emphasis-only animation has a `prefers-reduced-motion: reduce` branch that disables or substantially dampens it (no parallax, no large-amplitude motion) ", .source "*(source: Laws of UX #22 \"5-6\", p.102)*", .text "."],
      .rung false 8 "8" [.text " — + applied consistently across every similar state change and every animated element on the surface, not just one case ", .source "*(source: About Face #15 \"7-8\"; Laws of UX #22 \"7-8\")*", .text "."],
      .rung false 9 "9" [.text " — + no state is communicated by motion alone — every motion-conveyed state also has a static cue (color/label/position) ", .source "*(source: Laws of UX #22, p.102 mechanism)*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ macOS-dock/iOS-flick class: motion itself communicates where things came from/went, zero decorative excess, reduced-motion fully handled everywhere ", .source "*(source: About Face #15 \"9-10\", Fig. 11-10; Designing Interfaces #3 \"9-10\", Fig. 3-62; Laws of UX #22 \"9-10\")*", .text "."],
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
      head := [.text " Hover/pressed/active/selected states on every interactive element confirm \"the system heard you\" before any network response. Every interactive component is drawn in all its states `[derived]`: default, hover, focus, active, disabled, loading and error; the focus state is a ring of ", .val .feedFocusRingWidth 0 [.num 0, .sep "px"], .text " set ", .val .feedFocusRingOffset 0 [.num 0, .sep "px"], .text " off the control in the action color (a focused field shows the same ring and may keep its action-colored border; never a soft ", .val .feedFieldRing 0 [.num 0, .sep "px"], .text " ring in its place)."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " *About Face*, Ch21, p.591; (Ch13, p.315). Mechanism: the state change is a local, zero-latency acknowledgment that closes the gesture loop before any round-trip — without it every click ends in doubt (and often a second, duplicate click). Mechanics and the screenshot-diff test live in ", .ref .AFFORD_5, .text "."] },
    { kind := .test, label := "Objective test.",
      head := [.text " ", .ref .AFFORD_5, .text "'s pseudo-state screenshot diff: capture each interactive element at idle / hover / active (pressed) / selected; zero pixel change across the states = fail. The acknowledgment must be local and immediate — rendered before (and independent of) any network response. `[derived]` State sheet: each interactive component of the design shows its seven states (default, hover, focus, active, disabled, loading, error) or names the ones that cannot occur; a state that can occur and is not drawn = flag. Focus: a ring of ", .val .feedFocusRingMin 0 [.sep "≥", .num 0, .sep "px"], .text " with a ", .val .feedFocusRingOffset 0 [.num 0, .sep "px"], .text " offset in the action color (a field too, which may keep its action-colored border), visible on every ground of the screen; a focus shown by a color change alone = fail; the ring shows on keyboard focus only (a text field shows its focus on a click too, as the browser's own keyboard-focus state does) and never animates `[derived]`. Hover and press `[derived]`: a hover changes ONE property by one step: the ground or the border of a control, the underline or the colour of a text link (", .ref .TYPE_6, .text "); no lift, tilt, scale or glow, and nothing moves a neighbour; a press goes one step further on the same property; an item with no link does nothing on hover."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A styled div-button identical across all states; the only sign a click registered is the page changing 600ms later. A select with no drawn disabled or error state, whose focus only tints the border by one shade."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Darken one step on hover, one step further on press, distinct selected state — instant local confirmation before the server replies. The select's seven states on one sheet, its focus a 2px ring set 2px off the control."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-03."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a custom control has identical CSS across idle/hover/active states — zero pixel difference on click ", .source "*(source: About Face #22 \"0\", p.591)*", .text "."],
      .rung false 2 "2" [.text " — one state (hover XOR pressed) is implemented across elements; the other gives no feedback ", .source "*(source: About Face #22 \"3\")*", .text "."],
      .rung false 3 "3" [.text " — pliancy exists but is tied to/delayed by the network response rather than rendering instantly and independently of it (the only sign a click registered is the page changing later) ", .source "*(source: About Face #22, p.591 mechanism)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " idle, hover/focus, and pressed/active states are all visually distinguishable, rendering before any network round-trip ", .source "*(source: About Face #22 \"5-6\", p.591)*", .text "."],
      .rung false 6 "6" [.text " — + a visible `:focus-visible` treatment exists on interactive elements for keyboard navigation *[derived — keyboard focus is the accessibility twin of the same \"did that register\" mechanism, About Face p.", .num .source "591", .text "]*; the focus ring is ", .val .feedFocusRingMin 0 [.sep "≥", .num 0, .sep "px"], .text ", set ", .val .feedFocusRingOffset 0 [.num 0, .sep "px"], .text " off the control, in the action color, on a field too ", .source "*([derived])*", .text "."],
      .rung false 7 "7" [.text " — + selectable elements (tabs, rows, options) carry a persistent selected state clearly distinct at a glance from unselected siblings (not just detectable side-by-side) ", .source "*(source: About Face #22 \"7-8\", mechanism extension)*", .text "."],
      .rung false 9 "9" [.text " — + the feedback is near-instant and plain to see: one clear step on hover, one step further on press, on the same property ", .source "*(source: About Face #22 \"7-8\"/\"9-10\", p.591; the one-step reading [derived])*", .text "; each component is drawn in every state that can occur, disabled, loading and error included ", .source "*([derived])*", .text "."],
      .rung false 10 "10" [.text " — matches the ✓ case: unambiguous pliancy on every imperative control; automated hover/active screenshot diffs show zero controls with no visual delta ", .source "*(source: About Face #22 \"9-10\", p.591)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — AF #22 high (\"did that do something?\" is a universal failure mode; base-level trust signal)."] } ]
  gap := ["", "---", ""]
}

def FEED_8 : Rule := {
  id := .FEED_8
  title := "Motion follows the library canon (2026-08-11)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " On any app built on a component library that ships its own motion set, motion and micro-interaction are implemented through that library's closed vocabulary and components, per its motion guide: entrance families with per-item stagger, acknowledgment on every interactive element, grid-rows expansion on the settle ease, shimmer + elapsed timer for working states, word-by-word streaming, one automatic reduced-motion guard."] },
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
      head := [.text " Derived — no book states it; owner feedback named it, and two lines of this file entail it. *About Face*, quoted under ", .ref .FEED_7, .text ", Ch13, p.315 — feedback is rich when each state has its own look; a pending row drawn like an active one answers the question the state exists for with the wrong answer. *About Face*, quoted under ", .ref .FEED_7, .text ", Ch21, p.591 — a visual signal promises a fact; a pulsing dot or a row of green dots promises an activity or a health that nothing measures. Convergence: a signal that carries no state teaches the reader to ignore signals, and the next real one is missed (the chip on every value is the same failure in color)."] },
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

def doc : Doc := {
  file := "feedback-status-motion.md"
  blocks := [prose1, .rule FEED_1, .rule FEED_2, .rule FEED_3, .rule FEED_4, .rule FEED_5, .rule FEED_6, .rule FEED_7, .rule FEED_8, .rule FEED_9] }

end DesignRules.Lib.FeedbackStatusMotion
