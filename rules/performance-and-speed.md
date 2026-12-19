# Performance & Speed

The surface is fast where it claims to be, measured — not felt — and it never regresses
silently. FEED-* judges how an app FEELS while slow; this category judges whether it IS slow,
with numbers. Pillars: 3.

Method notes for the seat: drive the LIVE app at the latency-floor fixture (a zero-latency
fixture certifies a screen that exists on no real machine). Measure cold and warm separately —
a mean is the number that hides the cold path. Read the PRD `Perf-budget:` line and
`docs/PERF.md` before scoring; a surface with no budget line scores against the FEED-1
latency tiers instead and files that absence as a PERF-1 defect. When a read is slow, bound
the FLOOR before judging the query: a no-op probe (`SELECT 1`-class) over the same path
separates the channel's constant cost from the query's work, and STATE the dataset's actual
size — multi-second reads over megabyte-scale data indict the channel or architecture, never
the query; classify against a performance diagnosis guide (measure, classify, then pick the lever)
and file channel findings as ARCHITECTURE rows, not query defects. A confirmed perf storm on
a surface HOLDS craft redesign of that surface (file it as a sequencing note): redesigning a
screen whose real problem is that it hammers the backend is thrown-away work.

---

### PERF-1 — A budget exists and every route is measured against it
**Grounding.** Measured build practice: a declared-but-unread budget preceded a day of user-reported slowness (5 complaints, every one the first measurement of its route); FEED-1's latency tiers (About Face Ch17/Ch11 · Laws of UX, Doherty) all presume a MEASURED number exists to tier against.
**Rule.** The PRD carries a machine-readable `Perf-budget:` line, and every primary route's
interactive latency has a MEASURED number (cold and warm) compared against it this round. When the PRD names no budget, the default budget of the test holds.
**Objective test.** `docs/PRD.md` contains `Perf-budget:`; `docs/PERF.md` (or this seat's own
drive) holds dated cold/warm numbers per primary route; each number is within its budget
component. With no budget in the PRD, the default holds: LCP ≤2.5s, INP ≤200ms, CLS ≤0.1, read at the 75th percentile of real visits. Page transfer warns above 1500 KiB and fails above 3000 KiB. Parsed scripts warn above 450 KiB and fail above 900 KiB. Parsed styles warn above 120 KiB and fail above 250 KiB. In the lab each timing is the median of 3 loads, with the spread shown.
**✗ WRONG.** A budget declared at P0 that no artifact ever measures against; "feels fine"
as the only evidence. A 4 MB landing page with no budget line, judged by no default either.
**✓ RIGHT.** Route /list: 320ms warm / 1.4s cold vs budget 500/2000 — pass recorded this round. With no budget named, the PRD carries `Perf-budget: LCP 2.5s · INP 200ms · CLS 0.1`.
**Score (0–10).** 0 — no budget line and no measurements anywhere. 2 — a budget exists but
nothing was measured against it this round. 4 — measurements exist but warm-only (the cold
path is unmeasured). **5 — THRESHOLD:** every primary route measured cold AND warm this round
against an explicit budget, overruns named. 7 — + measured at the latency-floor fixture with
the fixture named in the evidence. 9 — + the per-route numbers are tracked across rounds
(movement visible). 10 — + zero overruns, all routes, both paths.
Score = highest rung whose condition + all below hold. N/A never — an app with no routes is
not under review. A PRD with no budget line is scored against the default budget of the test.
**Weight.** high (3) — the category's anchor: an unmeasured budget is the measured root of
day-long user-reported slowness.

### PERF-2 — Cold and warm are separated, and the cold path is owned
**Grounding.** Measured instrument lesson: a blended mean hid a 2.3s cold path behind an 80ms warm one, and the slowness recurred every morning until the two were measured apart.
**Rule.** First-load and after-idle latency are measured apart from warm-path latency, and
the cold path has a named owner-strategy (warming, projection, skeleton-to-content budget) —
not an accident the user discovers.
**Objective test.** Evidence distinguishes cold from warm per route; the cold number has a
strategy attached where it exceeds the interactive tier.
**✗ WRONG.** "Average 400ms" over a 2.3s cold / 80ms warm distribution; slowness that
reappears every morning because only the warm path was ever measured.
**✓ RIGHT.** Cold 1.9s (projection warms at boot, skeleton holds layout), warm 0.08s.
**Score (0–10).** 0 — one blended number per route. 3 — cold/warm separated on some routes.
**5 — THRESHOLD:** separated on every primary route. 7 — + every out-of-tier cold number
carries its named strategy. 10 — + the strategy is asserted by a journey (e.g. skeleton
present at the cold rung, content within budget).
Score = highest rung whose condition + all below hold. N/A if the app has no primary route that reads server data.
**Weight.** med (2).

### PERF-3 — Request efficiency: no waterfalls, no refetch storms
**Grounding.** The measured recurrence mechanism of a real build: 15 requests refired on tab return and an N-line write firing N refetches — each fast read multiplied into felt slowness; R3 (frontend-architecture §6) states the parallel-reads half.
**Rule.** Independent reads go out together (R3); returning to a visited surface refires only
what changed; writes BATCH their invalidations (one user action dirties its tags ONCE — never
once per line of a loop); the same data is not fetched by parallel bespoke paths beside the
app's data layer. Search input is debounced, and a destination a person is about to open is warmed on hover or focus.
**Objective test.** Count requests on route entry, on RETURN to a visited route, and after a
multi-line write; independent reads are parallel; the return count covers only invalidated
reads; one N-line submit produces one refetch per dirtied tag; grep finds no raw-fetch hook
duplicating a cached read. Type 5 characters fast into a search: one request goes out, after a pause of about 300ms. Hover a navigation item: its data starts loading before the click.
**✗ WRONG.** 15 requests refired on returning to an already-visited tab, 12 of them identical
per-band reads a cache already held; an N-line delivery firing N refetches because invalidation
runs per mutation inside the write loop; a code comment claiming the cache dedupes while a
bespoke hook bypasses it. A search that sends one request per keystroke.
**✓ RIGHT.** Return to a visited surface refires 0–2 invalidated reads; every server read
goes through the one data layer. Search sends one request once typing pauses.
**Score (0–10).** 0 — sequential waterfalls on primary routes. 2 — parallel entry reads but
full refetch storms on return. 4 — return refires bounded but bespoke fetch paths exist beside
the data layer. **5 — THRESHOLD:** parallel entry + bounded return + one data layer, on the
primary routes. 7 — + measured request counts in evidence per route. 10 — + the counts are
journey-asserted so a regression goes red.
Score = highest rung whose condition + all below hold. N/A if no surface reads server data.
**Weight.** high (3) — the measured recurrence mechanism of the mined build.

### PERF-4 — Payload discipline: the served bundle is within budget
**Grounding.** The served bundle is what ships (the dev server proves nothing about it — gates-and-ledger L08 class); an unmeasured served artifact grows silently.
**Rule.** The served production bundle's size is measured against the budget; removals state
the bundle delta; a dependency added for one feature is visible in the delta.
**Objective test.** `guard.sh perf` (layer 5) green on bundle size; "removed" claims carry
before → after bytes.
**✗ WRONG.** A "removed" feature whose dependency still ships; bundle growth nobody noticed
because nothing measures the served artifact.
**✓ RIGHT.** "Bundle 412KB → 388KB after retiring the chart lib" in the round's evidence.
**Score (0–10).** 0 — bundle never measured. **5 — THRESHOLD:** measured this round against
the budget, delta stated when it moved. 8 — + gate-enforced (layer 5 red on overrun). 10 — +
per-route code-split budgets where routes differ materially.
Score = highest rung whose condition + all below hold. N/A if the app ships no client bundle (API-only archetype).
**Weight.** med (2).

### PERF-5 — No silent regression: speed work stays fixed
**Grounding.** The check-ratchet doctrine (gates-and-ledger) applied to latency: every class that got a structural re-check stopped recurring; the measured failure was "fixed" speed complaints recurring next morning with no number re-measured.
**Rule.** A route that was measured fast stays measured: a closed speed issue re-measures its
number at wave close (the check-ratchet applies to latency exactly as to defects); a speed
complaint closed without a re-measured number is open.
**Objective test.** Each previously-recorded route number re-measured this round; any regression
surfaced as a REGRESSION (outranks new work per the ISSUE-LEDGER rule); no speed-tagged ledger
row closed without a number.
**✗ WRONG.** "Fixed the slowness" with no number; the same complaint recurring next morning
with nothing having re-measured the route.
**✓ RIGHT.** Route /board 6.1s → 4.1s (round 3) → 3.9s (round 4) tracked in the ledger.
**Score (0–10).** 0 — speed issues closed without numbers. 3 — numbers at close but never
re-measured after. **5 — THRESHOLD:** every speed-tagged row closes with a number AND prior
numbers re-measured at wave close. 8 — + regressions auto-surface via the ratchet
(`guard.sh perf` history). 10 — + cross-round movement visible per route in one place.
Score = highest rung whose condition + all below hold. N/A only on a first round with no prior numbers recorded.
**Weight.** high (3) — recurrence is the user-visible failure ("again ages to load").

### PERF-6 — Images and fonts ship at their size
**Rule.** Images ship in a modern format at no more than twice their box, and load by their position. A page loads few font files, each with a job.
**Grounding.** Outside sources, no book: taste-skill, impeccable, Vercel's web guidelines, and unslop (credit: Damir Sokolovsky, unslop, CC BY 4.0).
**Objective test.** (1) Images are AVIF or WebP at 80 to 85% quality, at most 2× the shown width. A hero image is under 400 KiB; any other photo is under 250 KiB. (2) Images below the first screen load lazily; first-screen images load eagerly, and exactly 1 image carries `fetchpriority="high"`. (3) No animated GIF: a muted looping video with a still stands in its place. (4) The page loads at most 4 font files, each with a named job.
**✗ WRONG.** A 3 MB PNG hero loaded lazily.
**✓ RIGHT.** A 280 KiB AVIF hero, loaded eagerly with high priority.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** an image ships far larger than its box, or the first-screen image loads lazily.
- **5 — THRESHOLD:** every image meets the format, size and loading order of the test, and the page loads at most 4 font files.
- **10 — ✓** the threshold holds on every route, each font file has a named job, and no animated GIF ships.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): outside sources only (taste-skill, impeccable, Vercel, unslop); no book weight line.

### PERF-7 — Motion holds its frame budget
**Rule.** Motion holds its frame rate on a mid-range phone, and a heavy effect frees its resources when it leaves the view.
**Grounding.** Outside sources, no book: impeccable, taste-skill, Emil Kowalski's interface skills, and unslop (credit: Damir Sokolovsky, unslop, CC BY 4.0).
**Objective test.** (1) Record a trace on a mid-range phone: a frame over 20ms during an animation = fail; under 50fps, simplify the effect. (2) At most 4 WebGL contexts are live at once. (3) A canvas effect reads pixels once, pauses out of view and caps its pixel ratio at 2.
**✗ WRONG.** A shader hero that drops to 20fps on a 3-year-old phone.
**✓ RIGHT.** The hero pauses off screen and holds 60fps.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** an animation drops frames on a mid-range phone, and nothing pauses out of view.
- **5 — THRESHOLD:** no frame runs over 20ms during any animation on a mid-range phone, and every heavy effect pauses out of view.
- **10 — ✓** the threshold holds on every route, the context count and pixel ratio stay within the test, and the trace sits in the evidence.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): outside sources only (impeccable, taste-skill, Emil Kowalski, unslop); no book weight line.

### PERF-8 — Long lists
**Rule.** A long list is virtualised, or its rows are drawn only near the screen, and a large set is paged or virtualised, never loaded whole. The list is tested with a set far longer than real data.
**Grounding.** Derived: no book states it; four outside sources state it (nextlevelbuilder/ui-ux-pro-max-skill, pbakaus/impeccable, referodesign/refero_skill, vercel-labs/agent-skills). `[derived]` Mechanism: the cost of a list grows with the rows on the page, so a list that draws all of them slows scroll and first paint as data grows.
**Objective test.** (a) A list of 50 items or more is virtualised, or its off-screen rows are skipped by a content-visibility rule. (b) A large set is paged or virtualised and is never fetched whole. (c) Load the list with 1000 rows or more: scrolling and first paint stay within the budget of PERF-7. Not measured on graded screens: no graded screen holds a list long enough for this rule.
**✗ WRONG.** A table that renders every one of its rows into the page.
**✓ RIGHT.** A table that draws the visible rows and a small margin, and scrolls smoothly at a long length.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a long list draws all its rows and scroll stutters `[derived]`.
- **5 — THRESHOLD:** every list at the length of test point (a) is virtualised or skips off-screen rows `[derived]`.
- **10 — ✓** + a large set is paged or virtualised, and the long-list test passes within the frame budget `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived from outside sources; a long list is the common cause of a slow scroll.

### PERF-9 — Font delivery
**Rule.** Fonts are delivered in the order of need: critical fonts are preloaded, each font is cut to the scripts in use, asset hosts get an early connection, and the modern format is served first.
**Grounding.** Derived: no book states it; three outside sources state it (jakubkrehel/skills, referodesign/refero_skill, vercel-labs/agent-skills). `[derived]` Mechanism: text waits for its font, so every step that brings the font earlier or makes it smaller shortens the blank or swapped first paint.
**Objective test.** (a) Count the critical fonts that are not preloaded: target 0. (b) Each font file holds only the scripts the product uses. (c) The asset host of the fonts has an early connection hint. (d) The format woff2 comes first; the older web format only for old browsers, and a raw desktop font file only when nothing else exists. Measured on the five versions of one screen, graded from 1.8 to 3: no version preloads its font, at every grade, so the rule does not separate the grades.
**✗ WRONG.** A full font file of every script loaded late from a host connected only when the font is requested.
**✓ RIGHT.** A subset of the used scripts, preloaded, in the modern format, from a pre-connected host.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** critical fonts load late and whole `[derived]`.
- **5 — THRESHOLD:** critical fonts are preloaded and served in the modern format first `[derived]`.
- **10 — ✓** + each font is cut to the scripts in use, and the asset host has an early connection `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived from outside sources; font delivery sets the time to readable text.
