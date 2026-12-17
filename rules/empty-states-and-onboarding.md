# Empty States & Onboarding

Pillars: 1, 3.

---

### EMPTY-1 — The zero state is a first impression, designed with equal care
**Rule.** A bare "no items" message on a feature the user just entered is a dead end; the empty state gets an icon/illustration, encouraging copy, and one prominent CTA driving the very next action — and content-dependent chrome is hidden until content exists (TABLE-6). An empty state is one of five kinds `[derived]`: first use, cleared by the user, no results, no permission, error. It says which kind it is and gives the ONE next action that fits the kind (create the first item; nothing to do; change or clear the search; ask for access; retry). A first-use view with no data never reads as good news: it shows the setup step, never an all-clear.
**Grounding.** Refactoring UI, p.236 The failure scene is drawn concretely: after spending long on realistic sample data, an excited user opens the new item in the nav only to see a bare "No contacts found." (pp.234–235) On dead supporting UI, p.236 Mechanism: the zero state is the moment of maximum motivation and minimum content — designing it as an afterthought converts an excited first click into a letdown, while dead filter/sort/search controls advertise actions that cannot do anything yet.
**Objective test.** Render every list/table/dashboard view with zero data and inspect what appears. Fail = a bare text string ("No X found") with no icon/illustration and no CTA button, OR a fully-rendered filter bar / sort control / search input still visible above the empty body (dead chrome with nothing to act on). Pass = an icon or illustration + encouraging copy + one prominent CTA to create the first item, with all content-dependent controls (filter/sort/search tabs) hidden until content exists. `[derived]` Name the kind of each empty view (first use, cleared, no results, no permission, error): the copy says which it is, and its one action fits the kind; "No data" with no kind and no action = fail; a create button on a no-permission state = fail; a search with no hits keeps its search field. Render a new account with no data: any "all good" wording or a green state = fail. Only a view the person cleared may say there is nothing to do. An error empty state names its failure class (ERR-3), and a failed fetch is said once for the screen, never one empty state per card. While the first load runs, the empty state never shows (expo/skills, MIT).
**✗ WRONG.** A messaging app's new "Contacts" feature, when empty, shows only a centered grey "No contacts found." text string — no icon, no button, no next step; a discount-codes admin panel, when empty, still renders its full "All / Active / Scheduled / Expired" filter tab bar and a search box above the blank body; a search with no hits shows the first-use picture and "Create your first invoice". "Nothing urgent today" on a new account that has connected nothing.
**✓ RIGHT.** The empty Contacts screen shows a friendly illustration, the line "Add a new contact and start messaging," and a prominent "+ Add contact" button; the empty discounts panel hides tabs and search entirely, showing a large "Create a discount code" headline, supporting copy, and a single prominent CTA; the search with no hits reads "No invoice matches 'north'" with the one action "Clear search". The new account reads "Connect your bank to see payments".
**Crop.** RU-10 (pp.234–236: bare vs illustrated-CTA "Contacts" pair; dead-filter-chrome vs hidden-chrome discounts panel).
**Score (0–10).**
- **0** — a zero-data view shows a bare text string ("No X found") with no icon/illustration and no CTA *(source: Refactoring UI p.234–236, principle 32)*.
- **2** — a bare string, but at least a link-styled/generic CTA now exists ("Learn more") *(RU p.236)*.
- **3** — an icon or illustration exists, or a CTA exists, but not both; dead filter/search/sort chrome still renders above the empty body *(RU p.236, principle 32)*.
- **4** — icon/illustration AND a CTA both present, but the CTA is generic ("Learn more") rather than naming the first-item action *(RU p.236)*.
- **5 — THRESHOLD:** icon/illustration + encouraging copy + a CTA naming the create-first-item action are all present — objective-test met — but content-dependent chrome (filter/sort/search/tabs) is still shown despite nothing to filter/sort/search *(RU p.236, principle 32)*.
- **6** — as 5, AND the CTA is the single most visually prominent control in the view (largest filled/primary-styled element), but dead chrome is still visible *(RU p.236)*.
- **8** — full pass on one view: illustration + copy + prominent, correctly-labeled CTA, AND all content-dependent chrome hidden until content exists *(RU p.236, ✓ Contacts/discounts examples)*.
- **9** — the full pass (rung 8) holds across every empty-capable list/table/dashboard view on the surface, not just one *(RU p.234–236, principle 32 — "first interaction with a new product or feature")*; each empty view says its kind (first use, cleared, no results, no permission, error) and offers the one action that fits it *([derived])*.
- **10** — matches the ✓ examples exactly across every view: illustration + exact next-action copy + single prominent CTA, chrome fully hidden, with zero views regressing to a bare string *(RU p.234–236, ✓ Contacts + discounts pair)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Refactoring UI: high-value first-impression moment, but scoped to views that can be empty, not universal.

### EMPTY-2 — Users act first, read never: help lives in the flow
**Rule.** Nobody reads instructions before acting; guidance is embedded in context — sensible empty states, inline hints, tooltips at the point of need — never relegated to external docs or a one-shot tutorial that can't be re-found. Onboarding can be skipped at every step and found again, and a hint the person dismissed stays dismissed.
**Grounding.** Laws of UX (Paradox of the Active User), p.115, quoting Carroll & Rosson 1987, IBM User Interface Institute Mechanism, p.115. Krug (instructions must die), p.78 Krug's novel-gesture case (Clear app): after a ten-screen tour plus tutorial, first-time users asked to create a list with three items, and none managed it (pp.193–195) Mechanism: a one-shot tour is memory-bound guidance for users who act, not read — without a persistent affordance and re-openable help, the interaction vocabulary is unrecoverable under real task pressure.
**Objective test.** (1) For each nontrivial control/feature: in-context guidance (tooltip, inline hint, contextual empty-state copy) is reachable WITHOUT navigating away from the current screen — hovering/focusing the control or viewing its empty state surfaces guidance inline, zero navigation. (2) Remove all instructional/helper text: if a first-time user can still operate the control via labeling, placeholder convention, or affordance alone, the instruction was excise; anything surviving is ≤1 short sentence. (3) Novel-interaction features: a persistent visible affordance for the primary task AND a way to re-open the tutorial/help exist; give a first-time user the stated onboarding exactly once, then assign the most common primary task with zero further help — a team that cannot state the measured first-attempt success rate is presumptively failing. (4) A tour, when one exists, has 3 to 7 steps, a skip on each step and a replay in the help menu. Its welcome step says in one short sentence what the product does and how long setup takes (COPY-1). (5) Dismiss a hint, reload and switch account: the hint stays gone for that person only.
**✗ WRONG.** A complex filter-builder has no inline hint — its only explanation lives on a Help Center page three clicks away; a note-taking app's only way to create a folder is a two-finger swipe shown once in an onboarding animation, with no persistent icon and no way to re-open the tutorial. A tour of twelve steps with no skip; a dismissed hint that returns on every reload.
**✓ RIGHT.** The filter-builder shows a first-hover tooltip explaining its syntax and one example filter directly in its empty state; the gesture survives as a power-user shortcut beside a persistent visible "+" button, and a "?" icon reopens the tour at any time. A four-step tour with "Skip" on each step and "Replay tour" in Help.
**Crop.** KR-08.
**Score (0–10).**
- **0** — a nontrivial/complex control has no inline hint at all; its only explanation lives on a separate help page reached via multiple clicks *(source: Laws of UX — Paradox of the Active User p.115; Krug "Instructions must die" p.78)*. If a novel gesture is ALSO the only path to a core action with no persistent control and no re-openable tutorial, score 0 regardless of other rungs *(Krug pp.193–195, Clear-app Catch-22)*.
- **2** — inline guidance exists for some entry points only, or requires an explicit "?" click rather than hover/focus/empty-state *(Laws of UX p.115)*; a required instruction is still full-paragraph-length *(Krug p.78)*.
- **4** — in-context guidance (tooltip/inline hint/empty-state copy) is reachable for every nontrivial control WITHOUT navigating away — zero-navigation met — but any surviving instruction is still multi-sentence *(Laws of UX p.115; Krug p.78)*.
- **5 — THRESHOLD:** zero-navigation guidance covers every nontrivial control, AND any surviving instructional text is ≤1 short sentence, control mostly self-evident without it *(Laws of UX p.115; Krug p.78, "instruction ≤1 sentence" band)*. Every tour step offers a skip, and a dismissed hint stays dismissed.
- **6** — as 5, AND a novel gesture (if any) has at least a re-openable tutorial, even without a persistent conventional control *(Laws of UX — Learnability collapses #25 p.pp.193-195 band 3)*.
- **7** — as 5, AND ≥1 guidance instance includes a concrete working example (not just abstract description) *(Laws of UX p.115, "7-8" band)*.
- **8** — no instructional text remains anywhere beyond one-word microcopy (e.g. placeholder "Search"); affordance/labeling/convention alone suffice *(Krug p.78, "7–8" band)*; AND, if a novel gesture is used for a core action, a persistent visible conventional control now exists alongside it *(Laws of UX — Learnability collapse, "novel gesture + persistent button" pass)*.
- **9** — as 8, AND the flow's first-attempt success is verified: a first-time user given the stated onboarding exactly once completes the most common primary task unaided, OR re-opens help at most once *(Laws of UX #25 band 7-8; rule's stated onboarding-once test)*.
- **10** — matches the ✓ filter-builder case exactly: zero instructional text anywhere, a working example live in the UI, gesture (if any) is a pure optional shortcut beside a persistent "+"-style control and a re-openable "?" tutorial, and a measured first-attempt success rate is stated and passing *(Laws of UX p.115 band 9-10; Krug p.78 band 9-10; Laws of UX #25 band 9-10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — majority: Krug "instructions must die" high, Krug learnability-collapse high (when novel interactions present); Laws of UX rates the active-user paradox medium (noted disagreement).

### EMPTY-3 — Give complexity a familiar way in (Rosetta Stone)
**Rule.** Introduce novel/complex surfaces through a key of already-understood elements — an unmistakably familiar example/template first — revealing complexity in stages where each solved stage scaffolds the next.
**Grounding.** Universal Principles (Rosetta Stone), p.206 The two-step method is given directly, p.206 Mechanism: crossword-puzzle logic — each solved stage supplies the vocabulary the next stage needs, so a first-time user always has a familiar referent to decode the unfamiliar against.
**Objective test.** For an onboarding flow or complex-form introduction: (1) the first step contains an unambiguously familiar anchor for the target audience (a recognizable icon, a known concept, a pre-filled recognizable template, a solved example) BEFORE any abstract/unfamiliar step; (2) complexity is revealed in stages where each solved stage scaffolds the next — stage-removal test: delete stage 1 and check whether stage 2 becomes unsolvable/confusing without it (yes = the scaffold was real, pass); (3) a flow opening directly on its most abstract step = fail.
**✗ WRONG.** A complex configuration wizard opens directly on its most abstract, unfamiliar step ("define your data schema") with no prior familiar anchor for a first-time user to orient from.
**✓ RIGHT.** The wizard opens on a fully pre-filled, familiar "Customer list" template the user can inspect and modify; that familiar example becomes the key that scaffolds the abstract schema step that follows.
**Crop.** none (concept spread; book anchor: p.207 Pioneer plaque + Rosetta Disk).
**Score (0–10).**
- **0** — the flow opens directly on its most abstract/unfamiliar step, with no familiar anchor anywhere in the flow *(source: Universal Principles — Rosetta Stone p.206–207, band 0)*.
- **2** — a familiar anchor exists somewhere in the flow, but the first step is already abstract/unfamiliar (anchor mis-sequenced) *(UP p.206, band 3)*.
- **3** — the anchor is now first, but it is buried or unlabeled — a first-time user cannot tell it is the thing to decode against *(UP p.206, "key must be identifiable" requirement + band 3)*.
- **4** — the full complexity lands on one screen at once even though a familiar anchor opens it (no staged reveal yet) *(UP p.206, "revealed in stages" requirement unmet)*.
- **5 — THRESHOLD:** the flow opens with an unambiguously familiar, explicitly-labeled anchor (a recognizable example/template, inspectable/modifiable) before any abstract step, AND complexity is revealed across sequential stages *(UP p.206, band 5–6)*.
- **6** — as 5, AND at least the first stage-to-stage transition passes the removal test — deleting stage 1 makes stage 2 meaningfully harder *(UP p.206, stage-removal test)*.
- **8** — every later stage, not just the first, becomes unsolvable/confusing when its predecessor is hypothetically removed — the full scaffold chain verified *(UP p.206, band 7–8, "verified by literally removing the first stage")*.
- **10** — matches the book's crossword-puzzle-logic standard exactly: a fully scaffolded, stage-by-stage reveal where every solved layer is indispensable to the next, anchor unmistakably familiar and explicitly presented as the key *(UP p.206–207, band 9–10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Universal Principles rates Rosetta Stone medium.

### EMPTY-4 — Flows borrow story structure
**Rule.** Guided flows carry six elements: setting (orient up front), characters (name the actors/roles), plot (visible cause-effect between steps), invisibility (chrome recedes), mood (one deliberate tone), movement (no dead stalls) — elements are rarely subtractable without damage.
**Grounding.** Universal Principles (Storytelling), p.230 Two elements defined, p.230 Mechanism: the six elements are load-bearing, not decorative — the book's worked example annotates the Civil Rights Memorial against all six (p.231), and any missing element is a felt detriment, which is why the audit runs element-by-element rather than by overall impression.
**Objective test.** Audit a wizard/onboarding flow against all six, per the book's worked example: Setting — does the flow establish context up front? Characters — are the actors/roles named? Plot — is each step's "because" visible (cause-effect sequence, not just a list — "now that we know X, let's set Y")? Invisibility — does the chrome recede, or does it visually compete with content? Mood — one deliberate, consistent tone? Movement — continuous transitions, no dead stalls or loading voids? Each absent element is a documented gap.
**✗ WRONG.** An eight-step onboarding wizard of disconnected forms: no sense of why each step follows the last (no plot), no acknowledgment of who is involved (no characters), and progress bars/borders that visually compete with the content (no invisibility).
**✓ RIGHT.** The same eight steps re-framed with a visible thread — Step 3 of 8: now that we know your team size, let's set up permissions for them (explicit plot causality) — chrome receded to a minimal progress indicator, and continuous motion between steps instead of jarring reloads.
**Crop.** UP-22.
**Score (0–10).** Run the 6-element story audit (setting/characters/plot/invisibility/mood/movement) on the flow; count elements identifiably present, per rung's added qualifier.
- **0** — 0–1 of the 6 elements present: no causal plot (disconnected steps), no named characters/roles, chrome visually competes with content *(source: Universal Principles — Storytelling p.230–231, band 0)*.
- **2** — 2 of 6 elements present, others clearly absent or weak *(UP p.230, band 3, low end)*.
- **3** — 3 of 6 elements present, others clearly absent or weak *(UP p.230, band 3)*.
- **4** — 4 of 6 elements present, but at least one of the two omissions is plot or invisibility (the elements the rule treats as load-bearing: visible cause-effect, chrome recession) *([derived] — UP p.230 band 5–6 floor + rule's own emphasis on plot/invisibility as annotated in the book's worked example)*.
- **5 — THRESHOLD:** at least 4 of the 6 elements are identifiably present in the flow *(UP p.230, band 5–6)*.
- **6** — 5 of 6 elements present, but the still-missing element is not yet remedied *(UP p.230, band 7–8 floor)*.
- **8** — 5 of 6 elements present, AND the flow's chrome genuinely recedes with progress feeling continuous — no dead stalls *(UP p.230, band 7–8)*.
- **9** — all 6 elements present, but at least one is only weakly/inconsistently expressed across steps (e.g. mood held in copy but not visuals) *([derived] — UP p.230 band 9–10 requires independent verifiability of each element, treated as the gate between 8 and 10)*.
- **10** — all 6 elements present and each independently verifiable in the flow, matching the book's own Civil-Rights-Memorial standard *(UP p.230–231, band 9–10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** low (1) — Universal Principles rates Storytelling low.

### EMPTY-5 — A right is asked for at the moment of need
**Rule.** The question of the system for the camera, the place, the contacts or notices comes only after an act that needs it, and after one sentence that says what the person gains. A no leaves a way that works.
**Grounding.** Outside sources, no book:
- expo/skills (MIT): a screen of the app explains first, and the question never comes by itself at the start.
- Mechanism: the system asks once. A no given at the start, before the person knows the product, is hard to turn back.
**Objective test.** Start the product as a new person: no question of the system appears before the first act that needs it. At that act, one sentence says what it is for. Answer no: the task still has a way, such as typing the address by hand, and the way to change the answer is shown there.
**✗ WRONG.** Three questions of the system before the first screen.
**✓ RIGHT.** "Scan a receipt" is pressed; one sentence; then the question for the camera; after a no, "Add a photo" still works.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the system asks at the start, with no reason given `[derived]`.
- **5 — THRESHOLD:** each question follows the act that needs it and one sentence of reason `[derived]`.
- **10 — ✓** the product works without the right, and says what it would add `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): on phones, and for notices in a browser.
