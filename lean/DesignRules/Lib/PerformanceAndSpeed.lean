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
      .plain [.text "interactive latency has a MEASURED number (cold and warm) compared against it this round."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " `docs/PRD.md` contains `Perf-budget:`; `docs/PERF.md` (or this seat's own"],
      lines := [
      .plain [.text "drive) holds dated cold/warm numbers per primary route; each number is within its budget"],
      .plain [.text "component."] ] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A budget declared at P0 that no artifact ever measures against; \"feels fine\""],
      lines := [
      .plain [.text "as the only evidence."] ] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Route /list: 320ms warm / 1.4s cold vs budget 500/2000 — pass recorded this round."] },
    { kind := .score, label := "Score (0–10).",
      head := [.text " ", .num .marker "0", .text " — no budget line and no measurements anywhere. ", .num .marker "2", .text " — a budget exists but"],
      lines := [
      .plain [.text "nothing was measured against it this round. ", .num .marker "4", .text " — measurements exist but warm-only (the cold"],
      .plain [.text "path is unmeasured). **", .num .marker "5", .text " — THRESHOLD:** every primary route measured cold AND warm this round"],
      .plain [.text "against an explicit budget, overruns named. ", .num .marker "7", .text " — + measured at the latency-floor fixture with"],
      .plain [.text "the fixture named in the evidence. ", .num .marker "9", .text " — + the per-route numbers are tracked across rounds"],
      .plain [.text "(movement visible). ", .num .marker "10", .text " — + zero overruns, all routes, both paths."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A never — an app with no routes is"],
      .plain [.text "not under review."] ] },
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
      .plain [.text "app's data layer."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count requests on route entry, on RETURN to a visited route, and after a"],
      lines := [
      .plain [.text "multi-line write; independent reads are parallel; the return count covers only invalidated"],
      .plain [.text "reads; one N-line submit produces one refetch per dirtied tag; grep finds no raw-fetch hook"],
      .plain [.text "duplicating a cached read."] ] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " 15 requests refired on returning to an already-visited tab, 12 of them identical"],
      lines := [
      .plain [.text "per-band reads a cache already held; an N-line delivery firing N refetches because invalidation"],
      .plain [.text "runs per mutation inside the write loop; a code comment claiming the cache dedupes while a"],
      .plain [.text "bespoke hook bypasses it."] ] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Return to a visited surface refires 0–2 invalidated reads; every server read"],
      lines := [
      .plain [.text "goes through the one data layer."] ] },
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

def doc : Doc := {
  file := "performance-and-speed.md"
  blocks := [prose1, .rule PERF_1, .rule PERF_2, .rule PERF_3, .rule PERF_4, .rule PERF_5] }

end DesignRules.Lib.PerformanceAndSpeed
