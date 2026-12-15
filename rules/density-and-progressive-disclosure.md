# Density & Progressive Disclosure

The "clogged / crammed / everything up-front" failure family. Rest state shows the minimum the task needs; depth is earned by interaction. Pillars: 1, 3.

---

### DENS-1 — Progressive disclosure: reveal complexity on demand
**Rule.** Show only what the current step needs; put advanced/secondary/rare-path content behind an explicit interaction (expand, drill-down, hover/click reveal) — reachable, never amputated.
**Grounding.**
- Universal Principles (p.188). Mechanism — the book's own note demolishes the show-everything excuse, p.188, note 2.
- Laws of UX (p.116). Mechanism — Stripe's hover-menus keep the surface scannable without digging through a mountain of content (p.116).
- Laws of UX, Hick's-law staging (pp.42–44): Google keeps the first search simple and offers filters only after it starts (p.44). Mechanism — the jam study: shoppers shown 24 varieties were "only one-tenth as likely to buy" than those shown 6, even though "the larger display captured more attention" (p.42) — more simultaneous choice raises engagement but collapses conversion.
- Designing Interfaces (p.224). Mechanism — the trigger for revealing depth is the user entering the region that needs it.
- About Face (Ch11, p.250). Mechanism — orchestration reveals work progressively; the chapter's harmonious-interaction strategies (pp.261–262) explicitly avoid front-loading every option.
**Objective test.** (a) A control whose use-frequency is <1 in 10 sessions rendered at the same visual weight (size/contrast) as an every-session control = violation (UP p.188). (b) A "More Choices"/"Fewer Choices"-style disclosure pair must exist for the second tier; clicking it must add ≥1 new field group in place, without navigation or lost state (UP p.189). (c) Decision-critical screens: initial-screen option count >8 equally-weighted with zero options deferred to a secondary interaction (dropdown, "more filters", step 2) = fail (LU Ch.4). (d) Count controls visible on initial load vs controls actually exercised by a majority of users completing the primary task — a large gap = disclosure failure (DI p.224). (e) Multi-step tasks: controls visible on the FIRST screen that are only relevant to step 3+ target 0 (AF Ch11). (f) Nav: DOM top-level-visible item count materially smaller than full reachable item count, sub-items one interaction away (LU p.116). (g) `[derived]` A disclosure never hides what most readers came for: an accordion over the answers the page exists for, or a carousel or a sideways-scrolling row that holds primary content = fail; that content sits in the second tier by layout, not by frequency.
**✗ WRONG.** A filter panel renders 14 fields at once, ungrouped, though users only ever touch status+date; every annotation shows full metadata at rest; a "create invoice" screen shows tax, shipping, discounts AND recurring-billing config before a customer name is entered.
**✓ RIGHT.** Two fields + "More filters" revealing the other 12 in place without reload or lost state; the rest state shows identity + one key figure, selection reveals the full assessment; the invoice screen opens with customer + line items, everything else in expandable sections revealed once the core exists.
**Crop.** UP-01, LU-13, LU-20, DI-09.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold.
- **0 — ✗:** no disclosure affordance for the second tier at all — every reachable control/option flatly rendered at first load, >8 equally-weighted options with zero deferral, ≥2 controls used <1 in 10 sessions at the same visual weight as every-session controls *(source: Universal Principles p.188 note 2; Laws of UX Hick's pp.42–44; Designing Interfaces p.224)*.
- **2** — a second-tier disclosure trigger exists but reveals via page navigation/reload or loses entered state (not in place) *(source: Universal Principles p.189 "More Choices/Fewer Choices" in-place requirement; Designing Interfaces PD band-3)*.
- **3** — in-place reveal works, but decision-critical first render still shows >8 equally-weighted options (only partial staging) *(source: Laws of UX Hick's pp.42–44, band 3)*.
- **4** — ≤8 equally-weighted initial options, but ≥3 controls serving only step 3+ sit on a multi-step first screen, or ≥2 sub-1/10-session controls remain at every-session weight *(source: About Face Ch11 orchestration p.250; Universal Principles p.188 test a)*.
- **5 — THRESHOLD:** a "More"-type disclosure adds ≥1 field group in place with no navigation and no lost state; initial equally-weighted option count ≤8 with extras deferred to a secondary interaction; ≤2 leaked step-3+ controls; ≤1 rare control at full weight *(source: Universal Principles p.189; Laws of UX Hick's pp.42–44; About Face Ch11)*.
- **6** — + zero step-3+ controls on first screens of multi-step tasks AND zero <1/10-session controls rendered at every-session weight *(source: About Face Ch13-orchestration band 5–6, p.250; Universal Principles p.188)*.
- **7** — + nav: top-level always-visible item count materially smaller than the full reachable item count, sub-items one hover/expand interaction away *(source: Laws of UX p.116 Stripe; Designing Interfaces p.224)*.
- **8** — + the default first-render set is verified against actual/estimated use-frequency across the product, not just this screen *(source: Universal Principles Progressive Disclosure band 7–8, p.188)*.
- **9** — + the reveal interaction is low-friction (hover/inline, no full navigation) and revealed second-tier sets are themselves grouped and labeled, not one undifferentiated overflow *(source: Laws of UX #26 band 7–8 p.116; Laws of UX Hick's band 7–8)*.
- **10 — ✓ top-1%:** + layered disclosure with >2 tiers where warranted, state/position preserved across toggles, and a measured near-zero gap between controls shown at load and controls exercised by a majority of users on the primary task *(source: Universal Principles p.188–189 band 9–10; Designing Interfaces p.224 band 9–10; Laws of UX p.116 Stripe band 9–10)*.
N/A if no instances on the surface.
**Weight.** high (3) — high in Universal Principles, Laws of UX (Hick's staging), and About Face (orchestration); Designing Interfaces and LU's nav-disclosure entry say med; majority high.

### DENS-2 — Chunk everything; walls of anything fail — and count-caps are a myth
**Rule.** Group related content/controls into labeled, scannable clusters via headings, dividers, whitespace; an unbroken block fails regardless of item count — and never trim a visible list to ~7 "because Miller".
**Grounding.**
- Laws of UX (p.36). And the direct rebuttal of the 7-cap, p.36. Mechanism — Miller used the 'magical number seven' only as a figure of speech (p.30); Nike.com's primary nav lists far more than seven items yet stays easy to scan through clear categories and dividers (p.36).
- Universal Principles (p.40). Mechanism — scope limit stated, p.40.
**Objective test.** (a) Any parent containing ≥5 sibling interactive/text items with zero heading, zero divider/border, and uniform inter-item spacing (no group gap larger than item gap) fails — REGARDLESS of total item count (LU p.36; group gap should be ≥1.5× the within-group gap; an app screen is written at 2:1, the pass line of SPACE-4 `[derived]`). (b) An option set trimmed to exactly ~7 with no stated functional reason (search relevance, business priority) and no accompanying grouping change = cargo-cult flag (LU p.36). (c) Memory-bearing strings (phone numbers, codes the user must retain after looking away) chunk into 3–5 groups of 3–5 (4±1); scan/search references (alphabetized lists) stay flat and dense (UP p.40). (d) `[derived]` A row of tabs is a container with a capacity: past about seven tabs or states the row wraps or scrolls, and the set moves to a grouped list or a select (a grouped list stays readable at thirty items). This is the size of the container, not a cap on memory.
**✗ WRONG.** A settings page lists 24 toggles in one flat vertical list at uniform 12px spacing, no headers, no dividers; a review note says "cut the nav to 7 per Miller" with items simply deleted and no grouping change.
**✓ RIGHT.** The 24 toggles in 5 labeled sections ("Notifications," "Privacy," "Display," …), 24px between sections and 12px within; the 11-item nav ships whole, organized into 3 labeled sub-groups with dividers — nothing removed, everything scannable.
**Crop.** LU-04, LU-05.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
- **0 — ✗:** ≥2 parents containing ≥5 sibling interactive/text items with zero grouping cue — no heading, no divider, uniform spacing throughout (walls) *(source: Laws of UX p.36 Chunking band 0 — "24 toggles in one flat list")*.
- **2** — exactly one uncued dense parent remains; grouping elsewhere inconsistent (some sections headed, others not) *(source: Laws of UX p.36 Chunking band 3)*.
- **3** — every dense parent carries some cue but the inter-group gap is <1.5× the within-group gap — groups barely distinguishable from items *(source: Laws of UX p.36 Chunking band 3 gap clause)*.
- **4** — cues + ≥1.5× group gap present, but groups are unlabeled or are arbitrary chunks of 5–7 with no semantic basis *(source: Laws of UX p.36 band 7–8 inverse — semantic labeling absent)*.
- **5 — THRESHOLD:** every parent with ≥5 sibling items carries ≥1 visible grouping cue (heading, divider, background band, or ≥1.5× inter-group vs intra-group spacing) — passes regardless of total item count *(source: Laws of UX p.36 Chunking band 5–6)*.
- **6** — + groups carry text labels naming genuine semantic categories *(source: Laws of UX p.36 band 7–8)*.
- **7** — + no option set trimmed to ~7 without a stated functional reason; large sets (>7) ship in full, organized into labeled sub-groups *(source: Laws of UX p.36 magic-7 anti-pattern bands 5–8; Miller p.30)*.
- **8** — + memory-bearing strings (codes, phone numbers the user must retain after looking away) chunk into 3–5 groups of 3–5 (4±1), AND scan/reference lists (alphabetized lookups) stay flat and unchunked *(source: Universal Principles p.40 Chunking band 5–6, memory-vs-scan scope)*.
- **9** — + memory-chunk boundaries match real-world convention (area code / exchange / line), not arbitrary splits *(source: Universal Principles p.40 band 7–8)*.
- **10 — ✓ top-1%:** labeled, well-spaced grouping holds across EVERY dense region of the product (reads as information architecture, not a list); full large sets ship whole per the Nike-nav case; the memory-vs-scan distinction correctly applied everywhere *(source: Laws of UX p.36 bands 9–10; Universal Principles p.40 band 9–10)*.
N/A if no instances on the surface.
**Weight.** high (3) — Laws of UX rates chunking high (structural, script-auditable); Universal Principles rates its memory-scoped chunking med and LU rates the magic-7 anti-pattern low; the core grouping rule carries the entry, so high (disagreement noted).

### DENS-3 — Maximize signal-to-noise; every element earns its place
**Rule.** Remove anything whose deletion loses no information or function; Cooper's test: take things away until the design breaks, then put the last thing back.
**Grounding.**
- Universal Principles (p.224). / "Excess is noise." Mechanism — removing needless elements and toning down the needed ones stops them taking attention from what matters.
- About Face (Ch17, p.424). Mechanism — framed via Saint-Exupéry; noise survives precisely because no one tested whether each element is load-bearing.
- About Face, named noise forms (Ch17, p.423). And crowding is functional damage, p.423.
- Krug (p.62). Mechanism — the burden of proof sits on each element, not on the remover.
**Objective test.** (a) Per element (rule, box, icon, color swatch, label): remove it in a mockup — zero observable loss of capability or information = defect; target 0 removable-without-loss elements per screen; any survivor is cut or justified in writing (AF p.424). (b) Tick the named noise forms present per screen, citing the specific triggering element; ≥2 categories present = mandatory noise-reduction pass (AF p.423). (c) Charts/tables: every unbolded gridline or border duplicating an already-labeled data value is removable; audit non-data ink as a fraction of total ink (UP p.224). (d) Dense regions: any pair of adjacent controls whose hit-areas nearly touch/overlap or whose boundaries lack a consistent gutter = flagged; target 0 flagged pairs (AF p.423).
**✗ WRONG.** Bordered boxes around every field group + rules between every row + alternating tints — spacing already carried the grouping; a 3D-beveled pie chart with drop shadow and cross-hatch textures for categories color alone could distinguish.
**✓ RIGHT.** Spacing-only grouping (24px between groups, 8px within); the same data as a flat 2D donut with thin 1px separators and direct labels — identical story, far less ink.
**Crop.** UP-02, AF-13.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold.
- **0 — ✗:** ≥2 elements removable in a mockup with zero observable loss (rule-boxes + tint + borders duplicating what spacing carries) AND ≥2 of the six named noise categories present *(source: About Face p.424 subtraction band 0; About Face p.423 named noise forms)*.
- **2** — 2–3 removable-with-zero-loss elements remain; only some redundant chrome trimmed *(source: About Face p.424 band 3)*.
- **3** — ≤1 removable element, but ≥2 named noise categories still ticked (the mandatory noise-reduction-pass threshold still breached) *(source: About Face p.423 band 3)*.
- **4** — exactly 1 noise category present, and redundant gridlines/borders duplicating already-labeled values remain *(source: About Face p.423 band 5–6; Universal Principles p.224 band 3)*.
- **5 — THRESHOLD:** ≤1 removable-with-zero-loss element; ≤1 named noise category; zero adjacent-control pairs whose hit-areas nearly touch or lack a consistent gutter *(source: About Face p.424 band 5–6; About Face p.423 bands 5–6 [noise + clutter]; Universal Principles p.224)*.
- **6** — + zero removable elements — every survivor is load-bearing under the presumed-guilty burden of proof *(source: About Face p.424 band 7–8; Krug p.62)*.
- **7** — + zero of the six named noise categories (ornate embellishment, uninformative 3D, heavy rule boxes, crowding, intense colors/textures, too many colors) *(source: About Face p.423 band 7–8)*.
- **8** — + no gridline/border/decoration duplicating an already-labeled data value; remaining structural ink deliberately minimized in weight (thin, muted) *(source: Universal Principles p.224 band 7–8)*.
- **9** — + clean cluster/gutter discipline in the densest region — consistent gutters, related actions visually unitized, zero flagged pairs *(source: About Face p.423 clutter band 9–10)*.
- **10 — ✓ top-1%:** grouping/hierarchy carried entirely by spacing/type-weight alone; charts flat 2D with direct labels replacing decorated originals — identical story, markedly less ink; a reviewer cannot suggest a single further cut *(source: About Face p.424 band 9–10; Universal Principles p.224 band 9–10)*.
N/A if no instances on the surface.
**Weight.** high (3) — unanimous: Universal Principles (signal-to-noise), About Face (subtraction test, named noise forms, clutter-as-functional-defect) all high.

### DENS-4 — Leverage: one element, several purposes
**Rule.** Prefer one element legitimately serving multiple related purposes over one control per purpose.
**Grounding.**
- About Face (Ch17, p.424). Mechanism — leverage reduces total surface area without reducing function, the chapter's very definition of visual efficiency, p.424.
- Universal Principles, propositional density (p.190). Mechanism — the same economy stated as a ratio: pack multiple deep propositions into few surface elements (PD ≈ Pd/Ps; the book scores the Obama 2008 logo at "PD ≈ 10 / 3 = 3.33", p.191).
**Objective test.** For each pair of adjacent single-purpose controls: (a) do they occupy overlapping semantic territory (identity + configuration of the SAME object)? (b) can one merged control's legend/icon still communicate both functions unambiguously to a first-time user? Both yes = an unmerged-leverage finding; ship the count of such pairs as a review metric (AF p.424). For a designed focal element (logo, hero icon): list surface vs deep propositions and compute PD = deep/surface; PD ≤ 1 = redesign candidate (UP p.190).
**✗ WRONG.** A file-browser row shows a purely decorative generic type icon AND a separate "…" button for that row's rename/move/delete actions.
**✓ RIGHT.** The row's icon shows the real content thumbnail (communicates content) AND anchors the row's context menu (provides the actions) — one element, two jobs, as in the Windows 8 title-bar icon.
**Crop.** AF-01.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold.
- **0 — ✗:** ≥2 adjacent single-purpose control pairs pass both merge questions (overlapping semantic territory of the same object + a merged control would still be unambiguous) yet remain unmerged *(source: About Face p.424 leverage band 0 — decorative icon + separate "…" button)*.
- **2** — exactly 1 such unmerged pair; or leverage only partially realized (icon shows content but a separate button duplicates one of its functions) *(source: About Face p.424 band 3)*.
- **3** — a merged element exists but its second function is not visually communicated (undiscoverable to a first-time user) *(source: About Face p.424 band 3; p.424 "retaining clarity" clause)*.
- **5 — THRESHOLD:** zero unmerged leverage-eligible pairs remain; controls stay single-purpose only where merging would create ambiguity *(source: About Face p.424 band 5–6)*.
- **6** — + every designed focal element (logo, hero icon) has PD ≥ 1 — at least as many articulable meanings as surface marks (vacuously satisfied if none exists) *(source: Universal Principles p.190 band 3, PD ≈ 1)*.
- **7** — + ≥1 element demonstrably serves ≥2 related purposes, both unambiguous to a first-time user (the Windows 8 title-bar-icon pattern) *(source: About Face p.424 band 7–8)*.
- **8** — + every designed focal element has PD > 1 (≥2 meanings on ≥1 surface element) *(source: Universal Principles p.190 band 5–6, Apple-logo tier)*.
- **9** — + leverage is the default posture: every eligible identity+configuration pair merged, each merge unambiguous *(source: About Face p.424 band 9–10)*.
- **10 — ✓ top-1%:** + focal-design PD in the ≈3+ range, each deep proposition independently articulable by a naive viewer *(source: Universal Principles p.190–191 band 9–10, Obama-logo PD ≈ 3.33)*.
N/A if no instances on the surface.
**Weight.** med (2) — Universal Principles rates propositional density med; About Face rates leverage low-med (an efficiency bonus, absence not a defect unless crowding also fails); majority med (noted).

### DENS-5 — Visibility without the kitchen sink
**Rule.** Status, available actions, and consequences must be apparent at a glance — but total exposure is visibility's own failure mode; survive complexity via hierarchical organization and context sensitivity (show what's relevant to the current state, hide or nest the rest, and dim only the few that apply after the next step).
**Grounding.**
- Universal Principles (p.250). The named failure mode, p.250. The stated remedy, p.250. Mechanism — both hiding everything and showing everything converge on the same outcome: "operators do not know" what state the system is in; Three Mile Island operators could not see true system state (the true water level in the primary loop was falling while every visible indicator said otherwise, p.251) and misdiagnosed fatally.
- About Face (Ch11): orchestration corollary — controls for a downstream step the user hasn't reached are clutter now, relevant later; reveal them at the step that needs them (pp.250, 261–262).
**Objective test.** (a) Current system status, available-vs-disabled actions, and confirmation of the last triggered action each answerable from the screen alone, without hovering, clicking, or asking, in ≤2 seconds (UP p.250). (b) Count controls rendered at full opacity/size: any disabled/context-irrelevant control rendered at the same opacity/weight as active ones (not dimmed, hidden, or nested) = kitchen-sink fail (UP p.250). A context-irrelevant control is hidden or nested; dimming is kept for the few that apply after the next step, since many disabled controls on one screen fail AFFORD-3 `[derived]`. (c) Controls relevant only to a downstream step visible before the user reaches it = orchestration fail, target 0 (AF Ch11).
**✗ WRONG.** A toolbar shows 40 icons at full color at all times regardless of selection, 30 of them inert until a specific object type is selected, with nothing distinguishing them; a Save button that looks identical before, during, and after saving — the user must reload to find out.
**✓ RIGHT.** The toolbar for a text object shows only text-relevant tools, the others hidden or nested in a menu; only the one or two that apply after the next step stay dimmed to about 50% and non-clickable until their preconditions are met; Save becomes a spinner on click, then a checkmark + "Saved" on success or a red inline error on failure, returning to idle.
**Crop.** UP-09.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold.
- **0 — ✗:** none of the three glance states (current status / available-vs-disabled / last-action confirmation) answerable from the screen, AND irrelevant controls indistinguishable from active ones at scale (the 40-icon toolbar) *(source: Universal Principles p.250 Visibility band 0 + Kitchen-Sink band 0)*.
- **2** — only one of the three glance states answerable, or dimming attempted but inconsistent ("hidden" controls still clickable — dead clicks) *(source: Universal Principles p.250 Visibility band 3; Kitchen-Sink band 3)*.
- **3** — two of the three glance states answerable from the screen alone in ≤2 seconds *(source: Universal Principles p.250 objective test)*.
- **4** — all three glance states answerable, but a minority of context-irrelevant controls remain at full opacity/size/weight *(source: Universal Principles p.250 Kitchen-Sink band 3)*.
- **5 — THRESHOLD:** all three states answerable from the screen alone, without hover/click, in ≤2s AND every context-irrelevant control is hidden or nested and the few disabled ones are dimmed — active controls alone at full weight *(source: Universal Principles p.250 Visibility + Kitchen-Sink bands 5–6, the stated context-sensitivity remedy)*.
- **6** — + ≤2 controls visible that are relevant only to a step the user hasn't reached *(source: About Face Ch11 orchestration band 3, p.250)*.
- **7** — + zero downstream-step controls leaked *(source: About Face Ch11 band 5–6, pp.261–262)*.
- **8** — + the surviving high-visibility set is itself compact (hierarchical organization, not just binary dim/hide) and the three-state answerability holds for every mutating action incl. edge outcomes (partial failure, timeout) *(source: Universal Principles p.250 Kitchen-Sink band 7–8 + Visibility band 7–8)*.
- **9** — + the visible-control count scales with context precisely (a text-object toolbar shows only text tools), verified across every object-type context *(source: Universal Principles p.250 Kitchen-Sink band 9–10)*.
- **10 — ✓ top-1%:** + the full state machine is visible at a glance (idle→loading→success/error→idle) with no ambiguous window, verified under simulated failure — the anti-Three-Mile-Island state *(source: Universal Principles pp.250–251 Visibility band 9–10)*.
N/A if no instances on the surface.
**Weight.** high (3) — Universal Principles rates both Visibility and Kitchen-Sink Visibility high ("most important and most violated"); About Face's orchestration corollary is high; unanimous.

### DENS-6 — The tragedy of the commons clogs shared surfaces
**Rule.** Prime shared real estate degrades by accretion — each stakeholder's addition is locally rational while the clutter cost is diffused; a clogged screen is usually accreted, not designed, and prevention is standing governance.
**Grounding.**
- Krug (p.129). Mechanism — asymmetric incentives: gain is concentrated on the promoter, cost diffused across everyone, so each addition is individually rational.
- Krug, governance corollary (p.130). Mechanism — the failure is a process failure, so a one-time redesign without a review-cadence rule will simply recur.
**Objective test.** (a) Count distinct stakeholder-championed CTAs competing for primary visual weight in the top fold: ≥3 CTAs of near-equal weight, each traceable to a different internal owner rather than one user-need hierarchy = commons-degraded (KR p.129). (b) Root-cause classification of a clogged surface: trace each competing element to its origin date/owner; elements added across ≥3 time periods by ≥2 owners with no single coordinating review = governance drift — a redesign without a review-cadence fix will recur (KR p.130).
**✗ WRONG.** A dashboard header carries five equally-sized promotional banners from five product teams rotating in a carousel, none clearly more important; a de-cluttering redesign ships with no add-review process — six months later the same clutter is back from four teams.
**✓ RIGHT.** One primary action tied to the user's top task; other promotions demoted to a low-weight secondary zone; the redesign ships alongside a standing rule — any new element needs single-design-owner sign-off and one existing element removed or demoted for each one added.
**Crop.** KR-06, KR-07.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold.
- **0 — ✗:** ≥5 near-equal-weight promotional elements compete for primary attention, each traceable to a different internal owner, no hierarchy (the 5-banner carousel) *(source: Krug p.129 band 0)*.
- **2** — 3–4 competing near-equal-weight elements from different owners *(source: Krug p.129 band 3)*.
- **4** — exactly 2 near-equal competitors, but the governance-drift signature is present: competing elements trace to ≥3 time periods and ≥2 owners with no coordinating review *(source: Krug p.129 band 5–6; Krug p.130)*.
- **5 — THRESHOLD:** ≤2 near-equal-weight competing elements AND no ≥3-period/≥2-owner accretion signature — the surface still reads as one hierarchy *(source: Krug p.129 band 5–6; Krug p.130)*.
- **7** — + exactly one primary CTA dominates the top fold, tied to the user's top task; other promotions sit in a visibly lower-weight zone (smaller, dimmer, or below the primary region) *(source: Krug p.129 band 7–8)*.
- **9** — + all other promotions demonstrably secondary/dismissible; every element traces to one user-need hierarchy rather than stakeholder ownership *(source: Krug p.129 band 9–10)*.
- **10 — ✓ top-1%:** + a documented standing add-review rule exists (single design-owner sign-off, one-in-one-out) and audit shows zero unauthorized accretion since *(source: Krug p.130 band 9–10)*.
N/A if no instances on the surface (single-owner, non-shared surfaces).
**Weight.** med (2) — Krug rates the commons diagnostic med (home-page/dashboard specific) and the governance corollary low (process, only scoreable when ownership history is knowable); majority med (noted).

### DENS-7 — Excise: separate goal-work from bookkeeping
**Rule.** Excise is work/chrome serving the software's own navigation/configuration/bookkeeping rather than the user's goal; classify every element and eliminate avoidable excise — but excise is CONTEXTUAL, so the fix for power-user controls is conditional reveal, not deletion; absorb the system's own complexity instead of displacing it.
**Grounding.**
- About Face (Ch12, p.272). Design principle: "Eliminate excise wherever possible" (p.273). Mechanism — users perform four types of work (cognitive, memory, visual, physical, p.271) and excise spends all four on the tool instead of the goal.
- About Face, contextuality (Ch12, p.285). Mechanism — the same control is goal-directed for one persona and clutter for another, so the remedy is conditional reveal, never blanket deletion.
- About Face, absorb bookkeeping (Ch14, pp.325–338): the unified file model replaces Save dialogs that mirror how the machine stores data rather than how users think (p.325). Design principle: "Save documents and settings automatically" (p.337). Also, Ch11, p.250.
- Laws of UX, Tesler (pp.107–110), p.107; Tesler quoted directly, p.108. Mechanism — Gmail reduces complexity by filling the 'from' line and suggesting the 'to' line (p.110): the complexity is absorbed, not gone.
- Laws of UX, complexity bias (p.109). Mechanism — elaborateness is mistaken for rigor, so gratuitous flows survive review.
**Objective test.** (a) Classify every visible element/step goal-directed vs excise; avoidable-excise count target 0 — only excise genuinely unavoidable given current technology remains (AF p.273). (b) Any field re-asking data the system already holds from the same session/account (billing address, prior contacts, account email) with no prefill/"same as above" = fail (LU p.112 pattern). (c) Internal-concept leaks in user copy (raw statuses, error codes, file mechanics, "sync"/"commit"/"flush", literal paths) target 0 outside debug surfaces (AF pp.325–338). (d) A control goal-directed for one persona and excise for another passes only if conditionally revealed — hidden by default, reachable in one explicit "Advanced"/expert step (AF p.285). (e) For each proposed extra step/field: a reviewer must articulate the specific NEW requirement it serves; "feels more thorough" = complexity-bias candidate (LU p.109).
**✗ WRONG.** Two fully blank address forms back-to-back with no "same as billing"; a note app asking "save changes to Untitled-4.tmp?" on every close; a 20-slider color-grading panel shown by default to every first-time user who only wants to trim a clip.
**✓ RIGHT.** "Same as billing" pre-checked, collapsing the duplicate block entirely; continuous silent autosave with no Save dialog at all; trim front-and-center, the grading panel behind an explicit "Advanced" tab a beginner never sees and a pro reaches in one click.
**Crop.** LU-19, AF-09.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold.
- **0 — ✗:** ≥6 avoidable excise steps in the audited flow (the 8-step phone-number-change state) and/or fully blank re-asks of data the system already holds this session/account *(source: About Face p.272 excise band 0; Laws of UX Tesler pp.107–110 band 0)*.
- **1** — 4–6 avoidable excise steps remain after the obvious ones are removed *(source: About Face p.272 band 3)*.
- **2** — 3–5 avoidable excise steps; some prefill exists but is incomplete or requires noticing an unobvious shortcut *(source: About Face p.272; Laws of UX Tesler band 3)*.
- **3** — ≤2 avoidable excise steps, but ≥2 internal-concept leaks (raw statuses, "sync"/"commit"/"flush", literal temp filenames) in user-facing copy *(source: About Face pp.325–338 absorb-bookkeeping band 0/3)*.
- **4** — ≤1 internal-concept leak, but a persona-split control (goal-directed for one persona, excise for another) is shown to all by default, or its reveal is buried for the persona who needs it *(source: About Face p.285 contextual-excise bands 0/3)*.
- **5 — THRESHOLD:** only technology-unavoidable excise remains; no blank re-ask of held data (prefilled or defaulted "same as above"); zero internal-concept leaks outside debug surfaces; persona-split controls hidden by default and reachable in one explicit "Advanced" step *(source: About Face p.273 + pp.325–338 bands 5–6; About Face p.285 band 5–6; Laws of UX Tesler p.110 band 5–6)*.
- **6** — + the inference is opt-out, not opt-in: defaults pre-checked/pre-selected, collapsing redundant entry entirely *(source: Laws of UX Tesler band 7–8, "same as billing" pre-checked)*.
- **7** — + a reviewer can articulate the specific NEW requirement every extra step/field serves — no step justified only as "feels more thorough" *(source: Laws of UX complexity bias p.109 band 5–6)*.
- **8** — + goal-directed step count verified near the theoretical minimum for the task (counted, compared to a stripped-down redesign) *(source: About Face p.272 band 7–8)*.
- **9** — + the underlying mechanism is absorbed automatically (continuous silent autosave; the Save dialog gone from the mainstream interface), with the Advanced reveal sensibly placed and labeled *(source: About Face pp.325–337 bands 7–10; About Face p.285 band 7–8)*.
- **10 — ✓ top-1%:** the top task collapses to essentially one goal-directed action (8 steps → 1), and a simpler alternative was demonstrably attempted before the shipped complexity *(source: About Face p.272 band 9–10; Laws of UX p.109 band 9–10)*.
N/A if no instances on the surface.
**Weight.** high (3) — About Face rates excise and absorb-bookkeeping high (contextual-excise med); Laws of UX rates Tesler high (complexity bias low-med); majority high.

### DENS-8 — The oversimplification ceiling (the opposite failure)
**Rule.** Reducing too far strips the cues that say what's possible: icon-only actions, hidden-gesture-only features, chrome so minimal nothing is discoverable — a screen can fail clarity by being TOO reduced.
**Grounding.**
- Laws of UX (p.48). Mechanism — icon meaning is not universal, p.49 — the heart/star glyphs usually mean favourite, like, bookmark or rate, but sometimes just mark a featured item (p.49).
- Krug, the Clear-app case (pp.193–195): after a ten-screen tour and tutorial, users asked to create a list with three items, and no one managed it; without that they could not reach Help, a Catch-22. Mechanism — a novel interaction vocabulary that is neither inferable nor re-discoverable collapses learnability entirely, tour or no tour.
**Objective test.** (a) Every icon-only control beyond the universally-recognized set (home, search, back, close, hamburger-menu) carries a visible text label OR a hover/long-press tooltip discoverable without trial interaction — an accessible name only in `aria-label` (invisible to sighted users) does not count (LU p.49). A bottom bar shows the label of every item (NAV-3). When the design record picks "current only" for its bottom-bar labels, only the current item shows its label. Every other icon then comes from the closed set above. (b) A novel-interaction feature must have a persistent visible affordance AND re-openable help; run the onboarding exactly once, then assign the single most common task with zero further help — if the team cannot state a measured first-attempt success rate, presume the principle failing (KR pp.193–195).
**✗ WRONG.** An 8-icon toolbar (share/duplicate/archive/flag/pin/mute/export/more) with zero labels or tooltips, relying purely on glyph recognition; folder-creation only via a two-finger gesture shown once in an onboarding animation, with no persistent control and no way to re-open the tutorial.
**✓ RIGHT.** Visible labels beside/below each icon, or the less-common actions collapsed into a labeled "More" menu; the gesture stays as a power-user shortcut while a persistent "+" button also creates folders and a "?" reopens the tutorial at any time.
**Crop.** LU-06.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold.
- **0 — ✗:** ≥3 unlabeled non-universal icon-only controls (the 8-icon toolbar), or a novel gesture is the ONLY path to a core action with onboarding shown once and no way to re-open it (the Clear-app Catch-22) *(source: Laws of UX pp.48–49 band 0; Krug pp.193–195 band 0)*.
- **2** — 1–2 non-universal icons remain unlabeled, or the gesture remains the only path but the tutorial is at least re-openable *(source: Laws of UX p.49 band 3; Krug pp.193–195 band 3)*.
- **3** — every control is named, but ≥1 only in `aria-label` — invisible to sighted users *(source: Laws of UX p.49 band 5–6, visible-text clause)*.
- **4** — every icon named sighted-visibly, but the conventional path for a novel-gesture feature exists only buried/undiscoverable *(source: Krug pp.193–195 band 5–6)*.
- **5 — THRESHOLD:** every icon-only control beyond the universal set (home, search, back, close, hamburger) carries a visible text label OR a hover/long-press tooltip discoverable without trial interaction; every novel-gesture feature also has a conventional path *(source: Laws of UX p.49 band 5–6; Krug pp.193–195 band 5–6)*.
- **6** — + the conventional control is persistent and visible (button/menu item); the gesture is an optional shortcut *(source: Krug pp.193–195 band 7–8)*.
- **7** — + less-common actions are organized into a labeled "More" menu rather than a flat unlabeled row *(source: Laws of UX p.49 band 7–8)*.
- **8** — + onboarding/tutorial content re-accessible at any time from the surface itself *(source: Krug pp.193–195 band 9–10, reopenable "?" clause)*.
- **9** — + a measured first-attempt success rate exists for the primary task after exactly one onboarding pass, and it is adequate *(source: Krug pp.193–195 objective test)*.
- **10 — ✓ top-1%:** every icon carries a visible text label at all times (not hover-only) — no action anywhere in the product requires prior glyph-meaning knowledge *(source: Laws of UX p.49 band 9–10, X/Twitter-nav case)*. A bottom bar under a picked "current only" value counts when its current item shows its label.
N/A if no instances on the surface (no icon-only controls and no novel interactions).
**Weight.** high (3) — Laws of UX rates the abstraction ceiling high (unlabeled icons silently block completion); Krug rates learnability collapse high when novel interactions exist; unanimous.

### DENS-9 — Prioritize by frequency under space pressure
**Rule.** On constrained surfaces, frequent/urgent things go close at hand; rare things go a few taps deeper with a discoverable path — depth-based disclosure, never omission of the capability.
**Grounding.**
- Krug (p.183). Mechanism — follows directly from "the tyranny of the itty-bitty living space" (p.183): a small screen cannot hold everything at rank one, so frequency, not omission, allocates the prime positions.
- Universal Principles, performance load (p.178). Mechanism — every extra tap on a frequent action is repeated kinematic load; depth belongs on rare actions where its cost is paid rarely.
**Objective test.** Classify each control on a constrained surface frequent vs rare (by actual usage data or stated task priority): frequent-use controls reachable in ≤1 tap from the default view; rare-use controls may sit 2+ taps deep but must retain a labeled, discoverable path — never removed outright (KR p.183). Kinematic audit: taps-to-complete for the top 1–3 tasks; a redesign reducing that count without adding memory burden is a net win (UP p.179).
**✗ WRONG.** "Create new task" sits 3 taps deep in a hamburger menu while a rarely-used "Export to CSV" occupies the main toolbar.
**✓ RIGHT.** Create is a persistent primary/floating action button on the main screen; Export moves into a labeled "More options" menu — still reachable, just not prime real estate.
**Crop.** none (prose principle).
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold.
- **0 — ✗:** a frequent-class action sits ≥3 taps deep while a rare-use action occupies prime real estate (Create buried, Export on the toolbar), or a rare capability is removed outright instead of deepened *(source: Krug p.183 band 0 + "never removed" clause)*.
- **2** — the frequent action is 2 taps deep; rare paths reachable but entry is unlabeled/icon-only *(source: Krug p.183 band 3)*.
- **4** — frequent actions reach ≤1 tap in some flows but not from the default view; no prime-slot inversion remains *(source: Krug p.183 band 5–6)*.
- **5 — THRESHOLD:** every frequent-class control (by usage data or stated task priority) is reachable in ≤1 tap from the default view; rare controls sit deeper but retain a labeled, discoverable path *(source: Krug p.183 band 7–8; the doc's objective test)*.
- **6** — + rare actions live behind a clearly labeled "More options"-type path *(source: Krug p.183 band 9–10 clause)*.
- **7** — + taps-to-complete counted for the top 1–3 tasks; at most one removable step remains *(source: Universal Principles pp.178–179 kinematic audit)*.
- **8** — + no step removable without adding memory burden — kinematic minimum reached *(source: Universal Principles p.179)*.
- **9** — + the frequent action is a persistent 1-tap control (FAB/primary button) on the default view *(source: Krug p.183 band 9–10)*.
- **10 — ✓ top-1%:** + the frequent/rare classification is backed by actual usage data (not guessed priority) and the kinematic count is verified against a baseline product-wide *[derived: Krug p.183 measure + Universal Principles Performance Load band 7–8]*.
N/A if no instances on the surface (unconstrained surfaces with no space pressure).
**Weight.** med (2) — Krug rates frequency prioritization med (constrained/mobile-specific); Universal Principles rates performance load high; the direct-source book carries the entry, so med (split noted).

### DENS-10 — Layering: choose the disclosure structure by the data's relationship type
**Rule.** 2D layering (linear wizard, hierarchical tree, parallel, web) switches context; 3D layering (opaque popup vs transparent overlay) elaborates without switching context — match the type to the content's actual relationships.
**Grounding.**
- Universal Principles (p.146). The 3D distinction, p.146. Mechanism — a hierarchical dataset forced into a flat linear presentation hides the relationship the data actually has: the layering type either reinforces or erases the structure (pp.146–147).
**Objective test.** Classify the content's actual relationship type and check the layering matches: sequential/story-shaped → linear layers (wizard, slideshow); superordinate/subordinate → hierarchical layers (nested/collapsible tree); organized by external correspondence → parallel layers; densely cross-linked → web layers. Flag any mismatch (org-chart data as one long scroll; flat content forced into a wizard). Elaboration that must keep the parent visible → transparent/dimmed overlay, not a full navigation (UP pp.146–147).
**✗ WRONG.** An org-chart-shaped dataset (clear superordinate/subordinate relationships) presented as one long flat scroll with no nesting — the hierarchy the data has is invisible; an in-place point-detail forced into a full page navigation that discards the parent context.
**✓ RIGHT.** The same data as a collapsible tree where each node's children reveal only on expand — the layering type matches the data's structure; point-detail in a dimming overlay that keeps the parent visible behind it.
**Crop.** UP-21.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold.
- **0 — ✗:** clear relationship-type mismatch — content with an obvious structural relationship presented so the relationship is invisible (org-chart data as one long flat scroll) *(source: Universal Principles p.146 band 0)*.
- **2** — content is layered but with a poor-fit type (densely cross-linked content forced into strict linear steps, losing the links) *(source: Universal Principles p.146 band 3)*.
- **3** — the 2D type matches, but point-detail that needed its parent discards the parent context entirely via full navigation *(source: Universal Principles p.146, opaque-vs-transparent distinction)*.
- **4** — detail keeps only partial context (a pane replaces part of the overview); opaque/transparent uses mixed correct and incorrect *(source: Universal Principles p.146)*.
- **5 — THRESHOLD:** the layering type used matches the content's actual relationship classification — sequential→linear, superordinate/subordinate→hierarchical/collapsible, external correspondence→parallel, densely cross-linked→web *(source: Universal Principles p.146 band 5–6)*.
- **6** — + opaque layers used for context-free item detail (popups) AND transparent layers used where information must combine with what is beneath (overlays/maps), each per its content *(source: Universal Principles p.146, opaque/transparent rule)*.
- **7** — + elaboration that must keep the parent visible uses a transparent/dimmed overlay or in-place expansion, never a context-discarding navigation *(source: Universal Principles pp.146–147)*.
- **8** — + layer transitions (expand/collapse, popup, overlay) preserve whatever context the content type requires — no state or orientation lost across a toggle *(source: Universal Principles p.146 band 7–8)*.
- **10 — ✓ top-1%:** + verified that the chosen layering type could not be swapped for another without degrading the content's actual structure (the genuinely-hierarchical dataset as a collapsible tree) *(source: Universal Principles pp.146–147 band 9–10)*.
N/A if no instances on the surface (no layered/disclosed content).
**Weight.** med (2) — Universal Principles (sole grounding book) rates Layering med.

### DENS-11 — [derived] Rest-state budget
**Rule.** Define what a surface's rest state is FOR (orient + select) and admit only elements serving that; everything else must justify itself as earned-by-interaction. A rest state already showing the deepest detail has no disclosure architecture at all.
**Grounding.** Derived — no single book states the composite; four converge on it:
- Universal Principles (p.188): at rest, the user is not yet ready for depth, so resident detail is noise by definition.
- Universal Principles (p.250): kitchen-sink visibility makes the relevant information and controls harder to reach, through overload — total exposure defeats the very visibility it seeks.
- About Face (Ch11–12): orchestration reveals work progressively (p.250) and excise tasks do not contribute directly to the goal (p.272) — rest-state chrome not serving orient-or-select is excise.
- Designing Interfaces (p.224): Moo.com — the customisation options appear only once the user enters the editable part of the card — depth is earned by entering the region that needs it.
- Refactoring UI (p.67/69) supplies the sanctioned exception: dense UIs ("dashboards needing max info-density") are "a deliberate exception, not a fallback default" — density must be chosen, not accreted.
Convergence: all four give the same two-state architecture — a lean rest state for orienting/selecting, and a distinct richer state entered by explicit interaction.
**Objective test.** (a) Compare the rest render and the post-selection render of the same object: if selection changes nothing meaningful (all detail already visible at rest), disclosure is absent — fail. (b) Enumerate the rest state's elements: each member maps to orient-or-select, or to an explicit, user-approved density exception (an info-max dashboard, RU p.69); unmapped elements are excise findings. (c) The detail state must be reachable by one explicit interaction and must not require navigation that discards the overview. (d) `[derived]` The opposite pole: where the objective of the screen calls for density (a dashboard read at a glance, a list of records), the exception is stated with the objective; the screen then answers on ONE view with no scroll, and a rest state reduced to a few values per row, with nothing that answers the user's next question, is plain and not lean (CRAFT-7).
**✗ WRONG.** Every item on an overview canvas permanently displays its full metadata block; clicking an item adds only one more field — the two states are indistinguishable and the canvas reads as a wall.
**✓ RIGHT.** Items at rest show identity + one key value; selection populates a dedicated detail region with the full record — two visibly different states, depth earned by the click.
**Crop.** UP-01 (as the canonical two-state pair).
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold. (Derived principle — every rung synthesized; sources are the convergent seeds.)
- **0 — ✗:** rest render and post-selection render of the same object are indistinguishable — all detail already resident at rest, selection changes nothing meaningful; no disclosure architecture exists *[derived: Universal Principles p.188 ("noise" at rest) + Designing Interfaces p.224 (depth entered by action)]*.
- **2** — selection adds only marginal detail (≤1 additional field) — the two states nearly indistinguishable *[derived: Designing Interfaces p.224 + Universal Principles p.188]*.
- **3** — a distinct detail state exists, but ≥3 rest-state elements map to neither orient nor select (the canvas reads as a wall) *[derived: About Face p.272 excise + Universal Principles p.250 kitchen-sink]*.
- **4** — ≤2 unmapped rest elements, but the detail state needs multi-step reach or a navigation that discards the overview *[derived: Designing Interfaces p.224 + About Face Ch11 orchestration]*.
- **5 — THRESHOLD:** selection enters a visibly distinct, richer detail state reachable by ONE explicit interaction, without losing the overview *[derived: Designing Interfaces p.224 (Moo.com) + Universal Principles p.188 + About Face Ch11]*.
- **6** — + ≤1 rest-state element unmapped to orient-or-select *[derived: About Face pp.272–273 excise classification]*.
- **7** — + zero unmapped rest elements — every resident element serves orienting or selecting (the excise target of 0) *[derived: About Face p.273 "eliminate excise wherever possible"]*.
- **8** — + any info-max dense region present is a stated deliberate exception (dashboard class) — density chosen, never accreted *(source: Refactoring UI pp.67/69, the sanctioned exception)*.
- **10 — ✓ top-1%:** + the two-state architecture holds for every object class on the surface — rest = identity + one key value, selection = the full record in a dedicated detail region — with no accreted resident density anywhere *[derived: Universal Principles p.188 + p.250 + Designing Interfaces p.224 + About Face Ch11–12 convergence]*.
N/A if no instances on the surface.
**Weight.** high (3) — derived principle; its seeds are all high (Universal Principles progressive disclosure p.188 and kitchen-sink visibility p.250, About Face excise/orchestration); Refactoring UI supplies only the exception clause.
