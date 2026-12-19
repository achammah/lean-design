import DesignRules.Basic

/-! The rule file `performance-and-speed.md` as source. -/

namespace DesignRules.Lib.PerformanceAndSpeed
open DesignRules

def prose1 : Block := .prose [
  [.text "# Performance & Speed"],
  [],
  [.text "The surface is fast where it claims to be, measured — not felt — and it never regresses"],
  [.text "silently. FEED-* judges how an app FEELS while slow; this category judges whether it IS slow,"],
  [.text "with numbers. Pillars: 3."],
  [],
  [.text "Method notes for the seat: drive the LIVE app at the latency-floor fixture (a zero-latency"],
  [.text "fixture certifies a screen that exists on no real machine). Measure cold and warm separately —"],
  [.text "a mean is the number that hides the cold path. Read the PRD `Perf-budget:` line and"],
  [.text "`docs/PERF.md` before scoring; a surface with no budget line scores against the ", .ref .FEED_1],
  [.text "latency tiers instead and files that absence as a ", .ref .PERF_1, .text " defect. When a read is slow, bound"],
  [.text "the FLOOR before judging the query: a no-op probe (`SELECT 1`-class) over the same path"],
  [.text "separates the channel's constant cost from the query's work, and STATE the dataset's actual"],
  [.text "size — multi-second reads over megabyte-scale data indict the channel or architecture, never"],
  [.text "the query; classify against a performance diagnosis guide (measure, classify, then pick the lever)"],
  [.text "and file channel findings as ARCHITECTURE rows, not query defects. A confirmed perf storm on"],
  [.text "a surface HOLDS craft redesign of that surface (file it as a sequencing note): redesigning a"],
  [.text "screen whose real problem is that it hammers the backend is thrown-away work."],
  [],
  [.text "---"],
  []
]

def PERF_1 : Rule := {
  id := .PERF_1
  title := "A budget exists and every route is measured against it"
  sections := [
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured build practice: a declared-but-unread budget preceded a day of user-reported slowness (5 complaints, every one the first measurement of its route); ", .ref .FEED_1, .text "'s latency tiers (About Face Ch17/Ch11 · Laws of UX, Doherty) all presume a MEASURED number exists to tier against."] },
    { kind := .rule, label := "Rule.",
      head := [.text " The PRD carries a machine-readable `Perf-budget:` line, and every primary route's"],
      lines := [
      .plain [.text "interactive latency has a MEASURED number (cold and warm) compared against it this round. When the PRD names no budget, the default budget of the test holds."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " `docs/PRD.md` contains `Perf-budget:`; `docs/PERF.md` (or this seat's own"],
      lines := [
      .plain [.text "drive) holds dated cold/warm numbers per primary route; each number is within its budget"],
      .plain [.text "component. With no budget in the PRD, the default holds: LCP ", .val .perfLcpSeconds 0 [.sep "≤", .num 0, .sep ".", .num 1, .sep "s"], .text ", INP ", .val .perfInpMs 0 [.sep "≤", .num 0, .sep "ms"], .text ", CLS ", .val .perfClsMax 0 [.sep "≤", .num 0, .sep ".", .num 1], .text ", read at the ", .val .perfFieldPercentile 0 [.num 0, .sep "th"], .text " percentile of real visits. Page transfer warns above ", .val .perfTransferWarnKiB 0 [.num 0, .sep " KiB"], .text " and fails above ", .val .perfTransferFailKiB 0 [.num 0, .sep " KiB"], .text ". Parsed scripts warn above ", .val .perfScriptWarnKiB 0 [.num 0, .sep " KiB"], .text " and fail above ", .val .perfScriptFailKiB 0 [.num 0, .sep " KiB"], .text ". Parsed styles warn above ", .val .perfStyleWarnKiB 0 [.num 0, .sep " KiB"], .text " and fail above ", .val .perfStyleFailKiB 0 [.num 0, .sep " KiB"], .text ". In the lab each timing is the median of ", .val .perfMedianLoads 0 [.num 0, .sep " loads"], .text ", with the spread shown."] ] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A budget declared at P0 that no artifact ever measures against; \"feels fine\""],
      lines := [
      .plain [.text "as the only evidence. A 4 MB landing page with no budget line, judged by no default either."] ] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Route /list: 320ms warm / 1.4s cold vs budget 500/2000 — pass recorded this round. With no budget named, the PRD carries `Perf-budget: LCP 2.5s · INP 200ms · CLS 0.1`."] },
    { kind := .score, label := "Score (0–10).",
      head := [.text " ", .num .marker "0", .text " — no budget line and no measurements anywhere. ", .num .marker "2", .text " — a budget exists but"],
      lines := [
      .plain [.text "nothing was measured against it this round. ", .num .marker "4", .text " — measurements exist but warm-only (the cold"],
      .plain [.text "path is unmeasured). **", .num .marker "5", .text " — THRESHOLD:** every primary route measured cold AND warm this round"],
      .plain [.text "against an explicit budget, overruns named. ", .num .marker "7", .text " — + measured at the latency-floor fixture with"],
      .plain [.text "the fixture named in the evidence. ", .num .marker "9", .text " — + the per-route numbers are tracked across rounds"],
      .plain [.text "(movement visible). ", .num .marker "10", .text " — + zero overruns, all routes, both paths."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A never — an app with no routes is"],
      .plain [.text "not under review. A PRD with no budget line is scored against the default budget of the test."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — the category's anchor: an unmeasured budget is the measured root of"],
      lines := [
      .plain [.text "day-long user-reported slowness."] ] } ]
  gap := [""]
}

def PERF_2 : Rule := {
  id := .PERF_2
  title := "Cold and warm are separated, and the cold path is owned"
  sections := [
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured instrument lesson: a blended mean hid a 2.3s cold path behind an 80ms warm one, and the slowness recurred every morning until the two were measured apart."] },
    { kind := .rule, label := "Rule.",
      head := [.text " First-load and after-idle latency are measured apart from warm-path latency, and"],
      lines := [
      .plain [.text "the cold path has a named owner-strategy (warming, projection, skeleton-to-content budget) —"],
      .plain [.text "not an accident the user discovers."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Evidence distinguishes cold from warm per route; the cold number has a"],
      lines := [
      .plain [.text "strategy attached where it exceeds the interactive tier."] ] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Average 400ms\" over a 2.3s cold / 80ms warm distribution; slowness that"],
      lines := [
      .plain [.text "reappears every morning because only the warm path was ever measured."] ] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Cold 1.9s (projection warms at boot, skeleton holds layout), warm 0.08s."] },
    { kind := .score, label := "Score (0–10).",
      head := [.text " ", .num .marker "0", .text " — one blended number per route. ", .num .marker "3", .text " — cold/warm separated on some routes."] },
    { kind := .other, label := "5 — THRESHOLD:",
      head := [.text " separated on every primary route. 7 — + every out-of-tier cold number"],
      lines := [
      .plain [.text "carries its named strategy. 10 — + the strategy is asserted by a journey (e.g. skeleton"],
      .plain [.text "present at the cold rung, content within budget)."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if the app has no primary route that reads server data."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2)."] } ]
  gap := [""]
}

def PERF_3 : Rule := {
  id := .PERF_3
  title := "Request efficiency: no waterfalls, no refetch storms"
  sections := [
    { kind := .grounding, label := "Grounding.",
      head := [.text " The measured recurrence mechanism of a real build: 15 requests refired on tab return and an N-line write firing N refetches — each fast read multiplied into felt slowness; R3 (frontend-architecture §6) states the parallel-reads half."] },
    { kind := .rule, label := "Rule.",
      head := [.text " Independent reads go out together (R", .num .marker "3", .text "); returning to a visited surface refires only"],
      lines := [
      .plain [.text "what changed; writes BATCH their invalidations (one user action dirties its tags ONCE — never"],
      .plain [.text "once per line of a loop); the same data is not fetched by parallel bespoke paths beside the"],
      .plain [.text "app's data layer. Search input is debounced, and a destination a person is about to open is warmed on hover or focus."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count requests on route entry, on RETURN to a visited route, and after a"],
      lines := [
      .plain [.text "multi-line write; independent reads are parallel; the return count covers only invalidated"],
      .plain [.text "reads; one N-line submit produces one refetch per dirtied tag; grep finds no raw-fetch hook"],
      .plain [.text "duplicating a cached read. Type ", .num .example "5", .text " characters fast into a search: one request goes out, after a pause of ", .val .perfSearchDebounceMs 0 [.sep "about ", .num 0, .sep "ms"], .text ". Hover a navigation item: its data starts loading before the click."] ] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " 15 requests refired on returning to an already-visited tab, 12 of them identical"],
      lines := [
      .plain [.text "per-band reads a cache already held; an N-line delivery firing N refetches because invalidation"],
      .plain [.text "runs per mutation inside the write loop; a code comment claiming the cache dedupes while a"],
      .plain [.text "bespoke hook bypasses it. A search that sends one request per keystroke."] ] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Return to a visited surface refires 0–2 invalidated reads; every server read"],
      lines := [
      .plain [.text "goes through the one data layer. Search sends one request once typing pauses."] ] },
    { kind := .score, label := "Score (0–10).",
      head := [.text " ", .num .marker "0", .text " — sequential waterfalls on primary routes. ", .num .marker "2", .text " — parallel entry reads but"],
      lines := [
      .plain [.text "full refetch storms on return. ", .num .marker "4", .text " — return refires bounded but bespoke fetch paths exist beside"],
      .plain [.text "the data layer. **", .num .marker "5", .text " — THRESHOLD:** parallel entry + bounded return + one data layer, on the"],
      .plain [.text "primary routes. ", .num .marker "7", .text " — + measured request counts in evidence per route. ", .num .marker "10", .text " — + the counts are"],
      .plain [.text "journey-asserted so a regression goes red."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no surface reads server data."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — the measured recurrence mechanism of the mined build."] } ]
  gap := [""]
}

def PERF_4 : Rule := {
  id := .PERF_4
  title := "Payload discipline: the served bundle is within budget"
  sections := [
    { kind := .grounding, label := "Grounding.",
      head := [.text " The served bundle is what ships (the dev server proves nothing about it — gates-and-ledger L08 class); an unmeasured served artifact grows silently."] },
    { kind := .rule, label := "Rule.",
      head := [.text " The served production bundle's size is measured against the budget; removals state"],
      lines := [
      .plain [.text "the bundle delta; a dependency added for one feature is visible in the delta."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " `guard.sh perf` (layer ", .num .marker "5", .text ") green on bundle size; \"removed\" claims carry"],
      lines := [
      .plain [.text "before → after bytes."] ] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A \"removed\" feature whose dependency still ships; bundle growth nobody noticed"],
      lines := [
      .plain [.text "because nothing measures the served artifact."] ] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Bundle 412KB → 388KB after retiring the chart lib\" in the round's evidence."] },
    { kind := .score, label := "Score (0–10).",
      head := [.text " ", .num .marker "0", .text " — bundle never measured. **", .num .marker "5", .text " — THRESHOLD:** measured this round against"],
      lines := [
      .plain [.text "the budget, delta stated when it moved. ", .num .marker "8", .text " — + gate-enforced (layer ", .num .marker "5", .text " red on overrun). ", .num .marker "10", .text " — +"],
      .plain [.text "per-route code-split budgets where routes differ materially."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if the app ships no client bundle (API-only archetype)."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2)."] } ]
  gap := [""]
}

def PERF_5 : Rule := {
  id := .PERF_5
  title := "No silent regression: speed work stays fixed"
  sections := [
    { kind := .grounding, label := "Grounding.",
      head := [.text " The check-ratchet doctrine (gates-and-ledger) applied to latency: every class that got a structural re-check stopped recurring; the measured failure was \"fixed\" speed complaints recurring next morning with no number re-measured."] },
    { kind := .rule, label := "Rule.",
      head := [.text " A route that was measured fast stays measured: a closed speed issue re-measures its"],
      lines := [
      .plain [.text "number at wave close (the check-ratchet applies to latency exactly as to defects); a speed"],
      .plain [.text "complaint closed without a re-measured number is open."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Each previously-recorded route number re-measured this round; any regression"],
      lines := [
      .plain [.text "surfaced as a REGRESSION (outranks new work per the ISSUE-LEDGER rule); no speed-tagged ledger"],
      .plain [.text "row closed without a number."] ] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Fixed the slowness\" with no number; the same complaint recurring next morning"],
      lines := [
      .plain [.text "with nothing having re-measured the route."] ] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Route /board 6.1s → 4.1s (round 3) → 3.9s (round 4) tracked in the ledger."] },
    { kind := .score, label := "Score (0–10).",
      head := [.text " ", .num .marker "0", .text " — speed issues closed without numbers. ", .num .marker "3", .text " — numbers at close but never"],
      lines := [
      .plain [.text "re-measured after. **", .num .marker "5", .text " — THRESHOLD:** every speed-tagged row closes with a number AND prior"],
      .plain [.text "numbers re-measured at wave close. ", .num .marker "8", .text " — + regressions auto-surface via the ratchet"],
      .plain [.text "(`guard.sh perf` history). ", .num .marker "10", .text " — + cross-round movement visible per route in one place."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A only on a first round with no prior numbers recorded."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — recurrence is the user-visible failure (\"again ages to load\")."] } ]
  gap := [""]
}

def PERF_6 : Rule := {
  id := .PERF_6
  title := "Images and fonts ship at their size"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Images ship in a modern format at no more than twice their box, and load by their position. A page loads few font files, each with a job."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book: taste-skill, impeccable, Vercel's web guidelines, and unslop (credit: Damir Sokolovsky, unslop, CC BY 4.0)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") Images are AVIF or WebP at ", .val .perfImageQuality 0 [.num 0, .sep " to ", .num 1, .sep "%"], .text " quality, at most ", .val .perfImageScaleMax 0 [.num 0, .sep "×"], .text " the shown width. A hero image is under ", .val .perfHeroImageKiB 0 [.num 0, .sep " KiB"], .text "; any other photo is under ", .val .perfPhotoKiB 0 [.num 0, .sep " KiB"], .text ". (", .num .marker "2", .text ") Images below the first screen load lazily; first-screen images load eagerly, and exactly ", .val .perfHighPriorityImages 0 [.num 0, .sep " image"], .text " carries `fetchpriority=\"high\"`. (", .num .marker "3", .text ") No animated GIF: a muted looping video with a still stands in its place. (", .num .marker "4", .text ") The page loads at most ", .val .perfFontFilesMax 0 [.num 0, .sep " font files"], .text ", each with a named job."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 3 MB PNG hero loaded lazily."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A 280 KiB AVIF hero, loaded eagerly with high priority."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " an image ships far larger than its box, or the first-screen image loads lazily."],
      .rung false 5 "5 — THRESHOLD:" [.text " every image meets the format, size and loading order of the test, and the page loads at most ", .val .perfFontFilesMax 0 [.num 0, .sep " font files"], .text "."],
      .rung false 10 "10 — ✓" [.text " the threshold holds on every route, each font file has a named job, and no animated GIF ships."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): outside sources only (taste-skill, impeccable, Vercel, unslop); no book weight line."] } ]
  gap := [""]
}

def PERF_7 : Rule := {
  id := .PERF_7
  title := "Motion holds its frame budget"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Motion holds its frame rate on a mid-range phone, and a heavy effect frees its resources when it leaves the view."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book: impeccable, taste-skill, Emil Kowalski's interface skills, and unslop (credit: Damir Sokolovsky, unslop, CC BY 4.0)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") Record a trace on a mid-range phone: a frame over ", .val .perfFrameMs 0 [.num 0, .sep "ms"], .text " during an animation = fail; under ", .val .perfFpsMin 0 [.num 0, .sep "fps"], .text ", simplify the effect. (", .num .marker "2", .text ") At most ", .val .perfWebglContextsMax 0 [.num 0], .text " WebGL contexts are live at once. (", .num .marker "3", .text ") A canvas effect reads pixels once, pauses out of view and caps its pixel ratio at ", .val .perfPixelRatioMax 0 [.num 0], .text "."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A shader hero that drops to 20fps on a 3-year-old phone."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The hero pauses off screen and holds 60fps."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " an animation drops frames on a mid-range phone, and nothing pauses out of view."],
      .rung false 5 "5 — THRESHOLD:" [.text " no frame runs over ", .val .perfFrameMs 0 [.num 0, .sep "ms"], .text " during any animation on a mid-range phone, and every heavy effect pauses out of view."],
      .rung false 10 "10 — ✓" [.text " the threshold holds on every route, the context count and pixel ratio stay within the test, and the trace sits in the evidence."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): outside sources only (impeccable, taste-skill, Emil Kowalski, unslop); no book weight line."] } ]
  gap := [""]
}

def PERF_8 : Rule := {
  id := .PERF_8
  title := "Long lists"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A long list is virtualised, or its rows are drawn only near the screen, and a large set is paged or virtualised, never loaded whole. The list is tested with a set far longer than real data."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived: no book states it; four outside sources state it (nextlevelbuilder/ui-ux-pro-max-skill, pbakaus/impeccable, referodesign/refero_skill, vercel-labs/agent-skills). `[derived]` Mechanism: the cost of a list grows with the rows on the page, so a list that draws all of them slows scroll and first paint as data grows."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) A list of ", .val .perfListVirtualiseFrom 0 [.num 0, .sep " items or more"], .text " is virtualised, or its off-screen rows are skipped by a content-visibility rule. (b) A large set is paged or virtualised and is never fetched whole. (c) Load the list with ", .val .perfListTestRows 0 [.num 0, .sep " rows or more"], .text ": scrolling and first paint stay within the budget of ", .ref .PERF_7, .text ". Not measured on graded screens: no graded screen holds a list long enough for this rule."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A table that renders every one of its rows into the page."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A table that draws the visible rows and a small margin, and scrolls smoothly at a long length."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a long list draws all its rows and scroll stutters `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every list at the length of test point (a) is virtualised or skips off-screen rows `[derived]`."],
      .rung false 10 "10 — ✓" [.text " + a large set is paged or virtualised, and the long-list test passes within the frame budget `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): derived from outside sources; a long list is the common cause of a slow scroll."] } ]
  gap := [""]
}

def PERF_9 : Rule := {
  id := .PERF_9
  title := "Font delivery"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Fonts are delivered in the order of need: critical fonts are preloaded, each font is cut to the scripts in use, asset hosts get an early connection, and the modern format is served first."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived: no book states it; three outside sources state it (jakubkrehel/skills, referodesign/refero_skill, vercel-labs/agent-skills). `[derived]` Mechanism: text waits for its font, so every step that brings the font earlier or makes it smaller shortens the blank or swapped first paint."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Count the critical fonts that are not preloaded: target ", .val .perfCriticalFontsUnloaded 0 [.num 0], .text ". (b) Each font file holds only the scripts the product uses. (c) The asset host of the fonts has an early connection hint. (d) The format ", .num .example "woff2", .text " comes first; the older web format only for old browsers, and a raw desktop font file only when nothing else exists. Measured on the five versions of one screen, graded from ", .num .source "1.8", .text " to ", .num .source "3", .text ": no version preloads its font, at every grade, so the rule does not separate the grades."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A full font file of every script loaded late from a host connected only when the font is requested."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A subset of the used scripts, preloaded, in the modern format, from a pre-connected host."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " critical fonts load late and whole `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " critical fonts are preloaded and served in the modern format first `[derived]`."],
      .rung false 10 "10 — ✓" [.text " + each font is cut to the scripts in use, and the asset host has an early connection `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): derived from outside sources; font delivery sets the time to readable text."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "performance-and-speed.md"
  blocks := [prose1, .rule PERF_1, .rule PERF_2, .rule PERF_3, .rule PERF_4, .rule PERF_5, .rule PERF_6, .rule PERF_7, .rule PERF_8, .rule PERF_9] }

end DesignRules.Lib.PerformanceAndSpeed
