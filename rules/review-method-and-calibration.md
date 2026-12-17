# Review Method & Calibration

How the assessor judges — the stance, the biases to correct, the severity model. Meta-doc: the assessor's stance, biases to correct, and severity model.

---

### METH-1 — Falsifiable verdicts, not taste
**Rule.** "People would(n't) like X" is unresolvable; a valid finding names a specific element, its context, and a principle — and a strong review verdict reads like a good design principle: opinionated, tradeoff-bearing, resolving to a checkable rule, never a truism.
**Grounding.** Krug: all users are unique, use is idiosyncratic — the productive question is whether THIS element, worded this way, in this context, works for likely users; testing is the only way to answer that kind of question (p.139); debates move into the question of what works and what does not (p.139). Laws of UX Ch.11: good design principles "aren't truisms… direct, clear, and actionable" (p.135); the worked frame ties a principle ("clarity over abundance of choice") to a named law (Hick's) and a numeric rule ("≤3 items at a time") (pp.136–137).
**Objective test.** Every finding parses as: element + context + principle ID + mechanism + checkable fix. Any argument phrased as a global preference claim with no instance and no test = invalid and struck.
**✗ WRONG.** "I don't think users like carousels" vetoing a specific design; "make it more intuitive" as a recommendation.
**✓ RIGHT.** This carousel shows no next-arrow in the mobile viewport (AFFORD-2) — test whether slides 2–3 are ever discovered; fix: visible arrows + peek.
**Crop.** LU-22.

### METH-2 — Discount your own delight; probe pretty screens hardest
**Rule.** The aesthetic-usability effect inflates evaluator leniency exactly where defects hide; separate "looks resolved" from "is resolved" by exercising the interaction, and gate verdicts on task outcomes, never on the reviewer's visceral reaction.
**Grounding.** Laws of UX: functionally-identical prototypes — the attractive one even completed faster; polish can hide usability problems, which matters most in usability tests (pp.90–91); watch what users do over what they say (p.91).
**Objective test.** Review protocol records task exercise results independently of aesthetic impressions; the task result gates. Reviewer rule: the most polished surface receives at least as much interaction probing as the roughest.
**✗ WRONG.** A beautiful screen waved through on sight; verdict citing only visual praise.
**✓ RIGHT.** The beautiful screen's flows driven end-to-end; its two real defects found behind the polish.
**Crop.** LU-07, LU-17.

### METH-3 — Fresh-eyes proxy: the structured cold-viewer pass
**Rule.** Without live users, substitute the mechanical cold-viewer battery — trunk test at a blur (NAV-1), squint for focal order (HIER-1/11), self-evidence ("would a first-timer stop and think?"), name-match click-test (XCON-6) — never a general impression. The cold pass also times the first action, strips the words, and cold-reads the copy alone. It also asks of each element what it is, what it is for, what it tells and how to act on it `[derived]`.
**Grounding.** Krug: the trunk test is a literal procedure — blur, time the six answers (pp.112–113); self-evidence is the tie-breaker law (p.29); insiders cannot judge the big picture — show it cold (p.124); before any verdict on an ambiguous element, run the structured pass, not opinion (p.139 application).
**Objective test.** Each screen's review artifact contains the battery's outputs (trunk-test timings, squint focal order, name-match diffs); a verdict without them is incomplete. Every hesitation the reviewer personally feels is recorded AS a finding, not smoothed over. The battery adds four checks. First, a first-time viewer names the first action within 5 seconds. Second, with all text replaced by grey bars, a reader still names each section's job and its lead element. Third, a stranger given only the page text answers six questions. The first four: what this is, for whom, why this over the alternative, and what it costs. The last two: what makes them hesitate, and which three lines sound like any site. Fourth `[derived]`, the element pass: for each element a cold reader states what it is, what it is for, what the reader learns from it, and how to act on it (or that it asks for no act). An element that leaves one of the four open within 5 seconds is a finding, named with the element.
**✗ WRONG.** "This nav feels a bit confusing." A verdict of "clear" with no timing.
**✓ RIGHT.** Trunk test: site ID + page name <2s; you-are-here MISSING — the active tab has no state styling (NAV-5). First action named in 3s; copy read: 2 of 6 answers wrong. Element pass: the row of dots fails what it tells; the cyan button fails what it is for.
**Crop.** KR-04.

### METH-4 — Severity follows consequence; performance ≠ preference
**Rule.** Don't flag "not maximally optimal" — weigh the shortfall's consequence tier: reversible/cosmetic shortfalls are legitimate satisficing; anything touching money, decisions, state truth, or irreversibility is never "good enough". And never collapse the two axes: what performs and what is preferred must both be measured, separately.
**Grounding.** Universal Principles, p.210 — with the explicit boundary: caution when a poor solution would have serious consequences (p.210); people are poor at telling features they like from features that improve their performance (p.180) — the keyboard-layout case wins on performance and loses on preference; never accept self-report as a performance proxy (p.180).
**Objective test.** Each finding carries a consequence tier: (a) reversible/cosmetic → satisficing allowed, severity low; (b) irreversible/high-stakes → no satisficing, severity floor high. Decisions citing preference data alone (or performance alone) where both exist = flagged incomplete.
**✗ WRONG.** Twenty nits on an admin page's sort default at the same severity as an ambiguous net-payable figure; "90% prefer it" green-lighting with no completion data.
**✓ RIGHT.** The sort default noted-and-passed; the money ambiguity S1; both axes measured and the tradeoff surfaced.
**Crop.** UP-23, UP-18.

### METH-5 — Diagnose the mechanism, not the symptom
**Rule.** Name the root cause in canon vocabulary: "clogged" = kitchen-sink visibility + disclosure failure + commons accretion; "flat numbers" = missing preattentive encoding; "feels off" = unnecessary variation / ambiguous spacing; "amateurish" = weight-distribution/figure-ground failure. Symptom → mechanism → principle → fix direction, every time.
**Grounding.** Universal Principles hands the vocabulary: kitchen-sink visibility (p.250), isolation-effect dilution (p.254); Designing Interfaces the mechanism for illegible data: linear-vs-constant search time (pp.436–437); Krug the process cause of clutter: commons accretion (p.129); About Face the named noise checklist (p.423) — six specific tells replacing "looks busy".
**Objective test.** Each finding's mechanism field is one of the canon's named mechanisms (or explicitly novel); "busy/cluttered/off" with no mechanism = incomplete finding.
**✗ WRONG.** "This screen is too busy."
**✓ RIGHT.** Rest state exposes step-3 controls (orchestration, DENS-5) + 6 same-level badges (HIER-8 dilution): kitchen-sink + emphasis-inflation — cut to one badge, defer step-3.
**Crop.** UP-09.

### METH-6 — Test the distribution's edges
**Rule.** Review with 1st- and 99th-percentile content — very long strings, extreme values, many items, zero items, rare states — the median demo case validates almost nothing. Edge fixtures are plausible: they follow real name patterns or schema limits, and they mix their failures across rows.
**Grounding.** Universal Principles: matching the average on two measures ≈ 7% of people, under 1% on eight; accommodate the 1st–99th percentile (p.166). Laws of UX: 3× translation expansion and max font scaling as standard probes (pp.61–62).
**Objective test.** The review's fixture list explicitly includes: longest plausible names/descriptions, min/max realistic amounts, 0 items (EMPTY-1), maximal item counts, rare states. A review that only saw the happy median = incomplete. Each fixture cites a limit or a real pattern, and no one row stacks every failure. Lists render empty, with one item, with exactly one page and with one page plus one item.
**✗ WRONG.** Every screenshot showing 4-digit amounts and short names. Random strings; one row that holds every edge case at once.
**✓ RIGHT.** The pass includes a 7-figure claim, a hyphenated 30-char name, an empty queue, and a 200-item list. A fixture of real long names, with lists of 0, 1, 25 and 26 rows.
**Crop.** UP-07.

### METH-7 — Trace defects to tradeoffs; recommend with costs
**Rule.** Serious failures usually come from a real constraint resolved against the user, not from ignorance; a complete finding names the constraint that likely produced it and weighs the user's cost against the business benefit in the fix.
**Grounding.** Krug, p.183; the mobile-pagination case is diagnosed exactly this way — ad impressions traded against read-completion, under-weighting the user (pp.180–183).
**Objective test.** Defect write-ups on systemic issues include: the producing constraint (revenue, performance, CMS, deadline) + an explicit user-cost vs business-benefit statement; absent = incomplete.
**✗ WRONG.** "Pagination is bad."
**✓ RIGHT.** 8 page-loads per article trades impression count against completion friction (8× waits); the tradeoff under-weights completion — recommend single-scroll with inline units.
**Crop.** KR-09.

### METH-8 — The subtraction audit
**Rule.** For any suspect region, run the removal test element by element: delete until something breaks, restore only the last removal; whatever never got restored was noise.
**Grounding.** About Face, p.424 — noise survives precisely because nobody tested load-bearing-ness. Krug's presumed-guilty framing (p.62) is the same audit as a default stance.
**Objective test.** Per element: removable with zero user-observable loss = defect; the region's write-up lists which elements failed.
**✗ WRONG.** Judging "looks busy" without identifying which elements carry nothing.
**✓ RIGHT.** Removable with zero loss: the row rules (spacing already groups), the duplicate status text, the decorative divider — three cuts.
**Crop.** AF-13.

### METH-9 — Shots first, then drive
**Rule.** Read ALL static shots and form the full composition/craft/consistency verdict FIRST (perception forms from stills; most such defects are visible at rest), THEN drive the app to confirm and extend into what only interaction reveals: input models, disclosure behavior, collisions, pliancy, undo, latency states.
**Grounding.** Laws of UX: the visual verdict forms in ~50ms from a still and resists revision (p.84) — the static layer is real and assessable alone. About Face: orchestration/flow properties (transitions, feedback, modality) exist only in motion (Ch11). Designing Interfaces: interaction patterns (cancel, undo granularity, validation timing) are runtime facts (Ch8/10). The split assigns each defect class its observable layer.
**Objective test.** The review artifact has two dated phases: a static verdict complete before first interaction (composition, hierarchy, craft, consistency matrix), then an interaction pass appending runtime findings — never a single blended impression; static findings are not revised by charm discovered while driving (METH-2). Motion is also reviewed on its own, never from a still alone: every animation built or changed is replayed at 10% speed and stepped through, and the hover, focus, active, loading and empty states are walked; what feels wrong slowed down is subtly wrong at full speed. Judge a motion from captured frames, one per phase (4 to 6 frames at low size, about 5 fps): before, first animated, middle, last animated and settled, once at normal settings and once under reduced motion; a single still or a single element proves nothing. Overlapping states, easing, origin and property sync are checked, a touch gesture is tested on a real device, and the motion is reviewed again the next day.
**✗ WRONG.** Driving the app first, then rationalizing the layout as "fine once you know it".
**✓ RIGHT.** The static verdict banked cold, then interaction findings appended with repro steps.
**Crop.** none (protocol).

### METH-10 — Both failure directions, always
**Rule.** Every axis has two poles and both are failures: crammed AND over-reduced (DENS-1 vs DENS-8); too loud AND too subtle (HIER-8 vs NAV-5); no ceremony AND nagging ceremony (ERR-5 vs ERR-4); over-decorated AND wabi-slobby (CRAFT-5 vs CRAFT-7); rigid conformity AND unanchored novelty (XCON-4). Check each axis in both directions before passing it.
**Grounding.** The two-pole structure is explicit in the sources: Universal Principles gives visibility BOTH failure modes (hidden state AND kitchen-sink, p.250) and names wabi-slobby (p.256); Laws of UX pairs Hick's-reduction with the abstraction ceiling (pp.39–50); About Face pairs confirmation-nagging with zero-safety (pp.648–652); Krug pairs under- and over-formatting (p.62).
**Objective test.** The review checklist runs each axis as a PAIR; a pass on one pole without the other's check = incomplete axis.
**✗ WRONG.** Certifying "not cluttered" while icon-only minimalism leaves actions undiscoverable.
**✓ RIGHT.** Density: rest state lean (pass); discoverability: 3 unlabeled icon actions (DENS-8 fail).
**Crop.** none (protocol).

## Time-shaped surfaces need a time-shaped instrument

A still capture cannot judge a surface whose defining property is arrival OVER TIME. A finished
string revealed word by word on a timer and a real token stream are pixel-identical in every
screenshot and near-identical on video; the only thing that separates them is when the bytes
arrived.

**The instrument.** `capture.mjs` records `frames[]` on every transition — timestamped,
un-deduplicated, request and response — plus `timing: { frameCount, spanMs, firstMs }`. Read
those, not the shot. (`network[]` is the de-duplicated endpoint list and answers a different
question; it cannot settle this one.)

**The rule of thumb that settles it: the first frame must arrive strictly before the last.**
A surface that produced ONE frame carrying the whole answer is not streaming, whatever it looks
like on screen. `timing.spanMs` at or near 0 with visible progressive text on screen is the
signature of a timer, and it is a defect.

**Where a dimension scores a time-shaped property and no frame log exists, the dimension is
`⚠ unmeasured`, never a score.** An instrument that cannot see the property it grades produces a
number that reads like a judgement and is not one.
