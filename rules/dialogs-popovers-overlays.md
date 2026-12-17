# Dialogs, Popovers & Overlays

Secondary surfaces: when to use them, how they behave, and what they must never do. Pillars: 2, 3, 4.

---

### DLG-1 — Primary interactions live in the primary surface
**Rule.** Dialogs/modals are supporting rooms for the confusing, dangerous, or rare — never the main stage; frequent everyday tasks live inline in the main view. Before a modal, try the two lighter places `[derived]`: in place, or a panel beside the list that keeps the list in view; a modal is for a task that needs the interruption.
**Grounding.**
- *About Face* (p.625): "Put primary interactions in the primary window." And: the application is the kitchen and a dialog is the pantry, a supporting role rather than the lead. Also, p.625
  - Mechanism: a maze of pop-up dialogs makes fluid interaction hard — every modal detour breaks the flow state the main surface exists to sustain; the pantry metaphor assigns dialogs a structurally secondary role.
- *About Face* (p.339): the Omnigraffle inline-rename example (Fig. 14-5) replaces a Properties dialog for a frequent task — the positive form of "primary interactions in the primary window."
  - Mechanism: the harmonious-interaction list (p.251) — "Keep necessary tools close at hand" — and it is better to make users ask for configuration now and then than to make them reject the configuration interface nearly every time (pp.263–264): frequency decides where an interaction lives.
**Objective test.** For each task a persona performs more than ~once per session, count whether completing it requires opening a modal dialog: any such HIGH-frequency task gated behind a modal = flag; a genuinely rare/dangerous/confusing task gated behind a modal = pass. Target: 0 more-than-once-per-session tasks requiring a modal. `[derived]` For each modal of the surface: could the task complete in place, or in a side panel with its list still visible? Yes = flag (a modal by reflex). Each layer type has one job: a push to go deeper in a hierarchy; a modal for a self-contained task that can be abandoned; a form sheet with detents for a short interruption; nothing between tabs; a side sheet for details, filters, settings and navigation; a dialog for a focused task or a short form; an alert dialog (the native alert) to confirm destruction or any consequential act; a bottom drawer on phones; a hover card for quick information; an anchored menu or popover for content opened by a click. A custom centred dialog used to compose or to pick = flag; a sheet or an anchored menu takes that job.
**✗ WRONG.** Renaming a record — a task users do many times a day — requires opening a modal Properties dialog, clicking into a text field inside it, and clicking OK to close it. Opening a record from a list throws a centered modal over the list the user was comparing.
**✓ RIGHT.** Clicking the record's name in its normal location makes it editable in place; typing and committing happens inline, no dialog involved for this frequent action. The record opens in a panel beside the list; the list stays readable and the next record is one click away.
**Crop.** AF-10 (Fig. 14-5, Omnigraffle inline rename, p.339 — positive; Fig. 21-30, stacked-tabs Options dialog, p.638 — the over-reliance-on-dialogs negative).
**Score (0–10).**
- **0** — a high-frequency task (done more than once per session) requires opening a modal dialog demanding several settings every single time, with no inline path at all *(source: About Face p.625, p.339, p.251, pp.263-264; scoring #28 rung 0)*.
- **2** — the task is inline for the common case, but a fairly common variant still opens a dialog *(About Face p.625; scoring #28 rung 3)*.
- **4** — inline editing exists for the frequent case but with no visible affordance (hover cue/pencil) — must be known to be found *(About Face p.339, Fig.14-5 mechanism)*.
- **5 — THRESHOLD:** no high-frequency task is gated behind a modal; only genuinely rare/dangerous/confusing tasks use dialogs *(About Face p.625; scoring #28 rung 5-6 — the book's stated target)*.
- **6** — + each frequently-edited value is editable in place with a visible affordance *(About Face p.339 mechanism — discoverability of the inline path)*.
- **8** — + common variants of frequent tasks also complete inline, not just the trivial case *(About Face pp.263-264 — "ask explicitly one time in ten" frequency principle, applied to variant coverage)*; a detail or an edit that needs its list opens in place or in a panel beside it, not in a modal *([derived])*. each overlay does the one job of its type *(source: expo/skills, nextlevelbuilder/ui-ux-pro-max-skill, shadcn-ui/ui)*.
- **10** — frequent tasks are fully inline with zero dialog involvement for the task class, as in the Omnigraffle inline rename *(About Face p.339, Fig.14-5; scoring #28 rung 9-10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — per About Face's weight line (directly measures interaction friction for the most common flows).

### DLG-2 — One dialog, one coherent subject, one specific title
**Rule.** A dialog organizes controls/info about ONE object or ONE function; every section shares a statable reason for being together; the title is the function's verb ("Export Report") or the object's name ("Jane Doe — Details"), never a generic noun alone.
**Grounding.**
- *About Face* (p.626).
  - Mechanism: the negative case study is the defunct Word Options dialog cramming 10 unrelated tabs (Security, Spelling & Grammar, Track Changes, User Information…) with "little connection among the 12 panes" (p.639) — no single subject means the user can never predict what lives inside.
- *About Face* (p.627): "Use verbs in function dialog title bars" / "Use object names in property dialog title bars." Example: the Properties dialog of a folder named Backup is titled Backup Properties.
  - Mechanism: the title is the user's only pre-reading cue about scope — a verb names the action being configured, an object name tells them WHICH thing they are editing without reading the body.
**Objective test.** Per dialog tab/section: write one sentence connecting it to the dialog's stated single subject — no coherent one-sentence rationale possible = extract that section into its own dialog. Titles: (a) function dialogs contain the action's verb; (b) property dialogs contain the specific object's name/identifier; a bare generic noun ("Settings"/"Details"/"Properties" alone) when specificity is available = fail.
**✗ WRONG.** One "Options" dialog holding Spelling, Printer Settings, and Account tabs — three subjects with no statable common reason; an export dialog titled simply "Settings"; a customer record's dialog titled "Details" with no name.
**✓ RIGHT.** A song-properties dialog whose tabs (Info, Sorting, Lyrics, Artwork) are all facets of the ONE song; "Export Report"; "Jane Doe: customer details".
**Crop.** AF-14 (Fig. 21-29, iTunes tabbed song-properties dialog, p.637 — positive; Fig. 21-30, Word Options dialog, p.638 — negative).
**Score (0–10).**
- **0** — a dialog crams unrelated subjects into one container with no coherent one-sentence rationale connecting ≥2 sections, AND its title (function or property) is a bare generic noun *(source: About Face p.626, p.639 Word-Options case; p.627; scoring #29 rung 0, #30 rung 0)*.
- **2** — one of the two dialog title classes (function/property) is titled correctly, the other isn't, in the same product *(About Face p.627; scoring #30 rung 3)*.
- **4** — every tab/section has a statable one-sentence rationale connecting it to the dialog's single subject, but titling is still inconsistent across the product *(About Face p.626; scoring #29 rungs 3→5-6 blended with #30 rung 3)*.
- **5 — THRESHOLD:** every section has a coherent one-sentence rationale AND function dialogs are titled with the performing verb, property dialogs with the specific object's name *(About Face p.626, p.627; scoring #29 rung 5-6, #30 rung 5-6 — both objective-test floors)*.
- **7** — threshold met, consistently across every dialog in the product (not just a sample) *(About Face p.627; scoring #30 rung 7-8)*.
- **8** — + the dialog's scope is narrow enough that removing any one section would clearly break the why-together logic (tight cohesion, not just defensible) *(About Face p.626; scoring #29 rung 7-8)*.
- **10** — every tab is a distinct facet of the exact same domain object, titles fully specific throughout — the iTunes Song Properties state (Info/Sorting/Lyrics/Artwork) *(About Face p.626-627, Fig.21-29; scoring #29 rung 9-10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — About Face weights subject-coherence med and titles low-med; med carries the majority.

### DLG-3 — Modal vs modeless conventions are strict
**Rule.** Modal → terminating buttons (OK/Cancel) at the bottom, no title-bar close (ambiguous cancel-vs-commit). Modeless (popover, panel, light-dismiss) → NO terminating command buttons; closes via its own close idiom. Terminating labels never change dynamically.
**Grounding.**
- *About Face* (p.629). Modeless dialogs take no terminating buttons.
  - Mechanism: the two types must be visually AND behaviorally distinguishable — a terminating button on a modeless surface implies a commit/discard semantics that surface doesn't have.
- *About Face* (p.629).
  - Mechanism: an X on a modal is ambiguous — does it cancel or commit? Only explicit terminating buttons carry unambiguous meaning.
- *About Face* (p.629). Design principle: "Don't dynamically change the labels of terminating buttons."
  - Mechanism: a returning user who paused mid-task clicks what they remember as "Cancel" and instead commits — the dynamic label betrays them.
**Objective test.** Modals: (1) ≥1 bottom terminating pushbutton; (2) no independent title-bar X; (3) script a UI test asserting each terminating button's accessible label is EQUAL before and after any state-changing interaction inside the dialog. Modeless surfaces: zero terminating command buttons (a "Close" on a light-dismiss popover doubles as an AFFORD-11 redundancy); close only via the surface's own close idiom (click-out/Esc/window control).
**✗ WRONG.** A button reading "Cancel" until the user makes an edit, then silently relabeling to "Apply"; a light-dismiss popover with a full-width Close button.
**✓ RIGHT.** A static Cancel (dismiss without saving) plus a separate, always-present static OK/Apply — neither label ever changes; the popover holds only its real action and closes on click-out/Esc.
**Crop.** AF-05 (Fig. 21-32, Vista cascading dialogs, p.640 — adjacent evidence of the breakdown).
**Score (0–10).**
- **0** — a terminating button's label dynamically changes (Cancel→Apply) based on interaction state *(source: About Face p.629 "these labels should never change"; scoring #31 rung 0)*.
- **2** — labels are static, but a modal either lacks a terminating button OR carries a title-bar close control (one of the two structural requirements missing) *(About Face p.629; scoring #31 rung 3)*.
- **4** — modals meet the terminating-button + no-title-bar-close requirements, but a modeless surface still carries a terminating command button (e.g. a full-width Close) *(About Face p.629)*.
- **5 — THRESHOLD:** modal dialogs have ≥1 static terminating pushbutton, no title-bar close, and modeless dialogs have no terminating buttons (close via window control/click-out/Esc only) *(About Face p.629; scoring #31 rung 5-6 — meets all three checks)*.
- **7** — same, verified via an automated pre/post state-change label-equality test across every modal in the product *(About Face p.629; scoring #31 rung 7-8)*.
- **9** — full, product-wide discipline: every modal unambiguously modal (static OK/Cancel, no X), every modeless panel unambiguously modeless, zero dynamic-label instances anywhere *(About Face p.629; scoring #31 rung 9-10)*.
- **10** — as 9, plus every modeless surface's close idiom is independently confirmed reachable without any command button in every sampled instance *(About Face p.629 mechanism — modal/modeless must be visually AND behaviorally distinguishable)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — About Face's weight line reads med-high (a correctness/trust issue risking real data loss); rounded up, noted.

### DLG-4 — Popover payloads obey full layout law
**Rule.** A compact trigger doesn't excuse a disorganized panel: the expanded popover passes the same hierarchy/grouping/action-pyramid audits as any screen — one primary at most, quiet secondaries, grouped content, no oversized equal-weight button stacks, no cramped scroll-dump.
**Grounding.**
- *Refactoring UI* (pp.241–243). And: a familiar component can be designed another way.
  - Mechanism: the book's worked redesign turns a plain 9-link single-column dropdown into a two-column icon+description mega-menu with a visually separated docs/API section — the panel is a full design surface, not a degenerate list.
- *Designing Interfaces* (Ch.10, "Drop-down Chooser"): collapse rich pickers behind a compact closed state, but the expanded panel itself is a designed surface with the same grouping and hierarchy obligations as any other.
  - Mechanism: the closed state buys screen economy; the open state re-enters normal layout law — nothing about being summoned exempts it.
- Convergence: AFFORD-10's action pyramid (≤1 solid primary, quiet secondaries) binds INSIDE the panel exactly as on a page.
**Objective test.** Run the screen-level audits on the expanded panel: (1) exactly ≤1 solid/primary-weight action; (2) intra-group spacing < inter-group spacing (grouping is measurable); (3) payload navigable within the panel's rendered size — no unstructured ≥50-item scroll-dump; (4) for feature-rich menus, count columns and icon/subtext presence — a single-column plain-link list with zero differentiators is the default to challenge.
**✗ WRONG.** A popover stacking two full-width equal-weight buttons over an ungrouped 30-option dump the user must scroll blindly.
**✓ RIGHT.** A sectioned panel — content grouped with visible section boundaries, one quiet action row with a single emphasized action, destructive action isolated.
**Crop.** RU-11 (pp.241–243, dropdown-to-mega-menu redesign series).
**Score (0–10).**
- **0** — the panel holds ≥2 equal-weight prominent actions (e.g., two full-width filled buttons stacked) over an ungrouped flat dump, AND — if feature-rich (≥6 heterogeneous items) — defaults to a single-column plain-link list with zero differentiators *(source: Refactoring UI pp.241-243; scoring RU#… richness rung 0; AFFORD-10 pyramid)*.
- **2** — a partial richness attempt exists (e.g. icons added but still single-column) OR grouping is present but ≥1 boundary is ambiguous (intra- and inter-group spacing equal) *(Refactoring UI pp.241-243; scoring richness rung 3)*.
- **4** — the payload is navigable within the panel's rendered size (no unstructured ≥50-item blind scroll) and holds ≤1 solid/primary-weight action, but section boundaries still aren't crisply visible *(Refactoring UI pp.241-243 — floating-box-as-design-surface mechanism; Designing Interfaces Ch.10)*.
- **5 — THRESHOLD:** ≤1 solid/primary-weight action; intra-group spacing measurably < inter-group spacing with visible section boundaries; no scroll-dump *(Refactoring UI pp.241-243; Designing Interfaces Ch.10 — the panel re-enters normal layout law on open)*.
- **7** — threshold met, plus for feature-rich menus (≥6 heterogeneous items) columns and/or icons+subtext and/or separated sections are used *(Refactoring UI pp.241-243, dropdown-to-mega-menu redesign)*.
- **8** — + any destructive action in the panel is visually separated from routine actions *(convergence: AFFORD-10 pyramid applied inside the panel)*.
- **10** — the full mega-menu redesign state: two-column icon+description layout with a visually separated docs/API-equivalent section, single primary action, destructive isolation, zero scroll-dump *(Refactoring UI pp.241-243, worked redesign)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — blend, noted: Refactoring UI weights the richer-treatment opportunity low (polish), but the panel's hierarchy/grouping obligations inherit the high-weight screen-level audits (AFFORD-10 pyramid); med splits the difference.

### DLG-5 — Idioms have practical limits: never stack tabs
**Rule.** Tabs that wrap to a second row — or reflow when clicked — are a broken idiom; five or six tabs is fine, more means restructuring (split dialogs, sidebar), not squeezing.
**Grounding.**
- *About Face* (pp.638–639): "All interaction idioms have practical limits." Design principle: "Don't stack tabs." five or six tabs work; fifty do not.
  - Mechanism: the worked failure is Word's 10-tab Options dialog stacked tabs: clicking a back-row tab moves the row forward and the tab shifts from under the mouse (p.638) — the idiom breaks the moment the control the user just clicked relocates itself.
**Objective test.** Render the tab bar at the minimum supported viewport width and assert its rendered height equals exactly one tab-row height (no wrap); additionally assert that clicking any tab causes zero repositioning of other tabs. Count check: tab count exceeding what fits one row at target width = fail.
**✗ WRONG.** A properties dialog with 12 tabs wrapping into 2 rows at standard window width, back-row tabs visibly repositioning on click.
**✓ RIGHT.** The same functionality split into two well-titled dialogs (e.g., "Formatting Options" and "Security Options"), each ≤6 tabs, single-row always, no reflow ever.
**Crop.** AF-04 (Fig. 21-30, Word's stacked-tabs Options dialog, p.638 — the canonical negative).
**Score (0–10).**
- **0** — the tab bar's tab count causes wrapping to ≥2 rows, AND clicking a back-row tab repositions the whole tab bar *(source: About Face pp.638-639, Word's stacked-tabs Options dialog; scoring #32 rung 0)*.
- **3** — tabs wrap to 2 rows but clicking doesn't reposition rows (partial mitigation) *(About Face p.638; scoring #32 rung 3)*.
- **5 — THRESHOLD:** tab count fits a single row at the target viewport width with no wrapping (rendered height equals exactly one tab-row height) *(About Face pp.638-639; scoring #32 rung 5-6)*.
- **7** — threshold met, plus clicking any tab causes zero repositioning of other tabs (confirmed, not merely absent because it never wraps) *(About Face p.638 mechanism)*.
- **8** — threshold + no-reposition met, with headroom — tab count comfortably ≤6, the book's "five or six is fine" ceiling *(About Face p.639 five or six tabs work; fifty do not.; scoring #32 rung 7-8)*.
- **10** — functionality is cleanly split into separate, well-titled dialogs/screens so no single tab bar ever approaches the wrap limit *(About Face p.639, split into "Formatting Options"/"Security Options"; scoring #32 rung 9-10)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — per About Face's weight line (a specific, easily-automated structural check; N/A where no tabbed panels exist).

### DLG-6 — Cascading dialogs signal structural failure
**Rule.** A modal opening another modal with its own OK/Cancel makes termination scope ambiguous (what does THIS Cancel cancel?); treat any need for it as a sign the interaction framework needs restructuring.
**Grounding.**
- *About Face* (pp.639–640).
  - Mechanism: each nested terminating pair multiplies ambiguity — the user at the innermost level cannot know whether Cancel discards just that dialog or the whole chain.
- *About Face* (p.641).
  - Mechanism: the need to nest is diagnostic — the fix is restructuring the framework, never a third layer.
**Objective test.** Trace every dialog-launch path in the product: flag any path where a modal, while open, launches a SECOND modal with its own independent OK/Cancel pair; count nesting-depth-≥2 occurrences; target 0 outside truly obscure, rarely-touched configuration.
**✗ WRONG.** Settings → sub-dialog → sub-sub-dialog (e.g., Region and Language → Text Services → Add Input Language), three Cancel buttons of unknowable scope.
**✓ RIGHT.** The whole flow redesigned as ONE dialog with an inline searchable list and a direct Add button that appends to a list in the same view — no nesting at all.
**Crop.** AF-05 (Fig. 21-32, Windows Vista cascading dialogs, p.640).
**Score (0–10).**
- **0** — a modal dialog, while open, launches a second modal with its OWN independent OK/Cancel — nesting depth ≥2 — on a mainline path *(source: About Face pp.639-640, Region and Language → Text Services → Add Input Language; scoring #33 rung 0)*.
- **2** — nested modals exist but are confined to genuinely obscure, rarely-touched configuration *(About Face p.641 "obscure stuff your users generally won't need"; scoring #33 rung 3)*.
- **4** — no nested modals with independent terminating pairs, but a mostly single-surface design still uses one child picker as a leftover pattern (even though it carries no OK/Cancel of its own) *(About Face p.641 mechanism)*.
- **5 — THRESHOLD:** at no moment are two OK/Cancel pairs with different scopes simultaneously on screen; no depth-≥2 nesting anywhere *(About Face pp.639-640; scoring #33 — the "what is the scope of each Cancel" test resolved)*.
- **7** — no nested modals anywhere; any multi-facet configuration uses tabs/sidebars instead *(About Face p.641; scoring #33 rung 7-8)*.
- **9** — the entire flow is redesigned as a single dialog with inline searchable list and direct Add, no nested dialog needed at all *(About Face p.641, language-selection flow collapsed to one view; scoring #33 rung 9-10)*.
- **10** — as 9, verified across every dialog-launch path traced in the product with zero exceptions found *(About Face pp.639-641, full trace discipline)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — per About Face's weight line (high wherever multi-step configuration exists; N/A for single-dialog products).

### DLG-7 — An overlay must never occlude its own subject [derived]
**Rule.** A detail surface opened FROM an object (annotation popover, finding card, datatip) exists to elaborate that object — covering the object, its anchor, or a sibling annotation destroys the very context that justified the overlay. Position dynamically (flip/shift to the free side), keep the anchor visible and visually connected, dim competitors rather than covering them, and guarantee non-collision between simultaneously-pinned overlays. A menu, tooltip or popover is never clipped by an ancestor that scrolls or hides its overflow. It renders in the top layer or at a fixed position.
**Grounding.** Derived — no book states the collision rule; feedback from the person who picked the look named it, and three sources entail it:
- *Designing Interfaces* (p.439).
  - Mechanism: "focus plus context" — the elaboration is only intelligible while its surroundings stay visible; an overlay covering its own anchor deletes the context half of the mantra. The book's Ch.9 spotlight technique dims competing content rather than covering it.
- *About Face* (pp.266–267).; transitions should keep context between views and object states
  - Mechanism: an overlay is a view change — it must preserve the mental map of where things are, which fails the instant the subject it describes disappears beneath it.
- *Universal Principles* (p.146, "Layering").; opaque layers suit information wanted "without contexts."
  - Mechanism: an elaborating overlay is by definition a WITH-context layer — choosing occluding (opaque, covering) behavior for it is a layering-type mismatch.
- Convergence: all three books require the elaborated object and its neighborhood to remain visible while the elaboration shows; simultaneous overlays occluding each other or their anchors violates every one of them at once.
**Objective test.** Scripted: open the detail for EVERY object instance (including edge-of-canvas and dense clusters): (a) the clicked anchor's bounding box remains ≥~80% visible; (b) the overlay's box intersects no sibling annotation/marker; (c) an anchor connection (pointer, highlight) is rendered; (d) with N pinned overlays, pairwise intersection = 0 or later ones reflow. (e) Open every popover inside a scroll container: any clipped edge = fail.
**✗ WRONG.** Clicking an annotated item opens a card that lands on top of the annotation it describes; two open cards overlapping each other so neither is fully readable. A row menu cut off by the scroll box of its table.
**✓ RIGHT.** The card flips to the free side of its anchor, the anchor stays highlighted and visibly connected, competing content dims rather than being covered, and additional pinned cards reflow so no two intersect. The row menu opens in the top layer, fully visible.
**Crop.** DI-11 (in-context elaboration), UP-21 (p.147, opaque vs. transparent layering diagram).
**Score (0–10).** [derived — rungs built from this principle's own Objective test, cross-read against the three entailing books' own band language]
- **0** — the default overlay placement covers its own anchor, with no dynamic repositioning attempted *(source: Designing Interfaces p.439 focus-plus-context — the context half is deleted; About Face pp.266-267 — the view-change loses the mental map; [derived] convergence)*.
- **2** — anchor visibility holds for typical placements, but ≥1 edge-of-canvas or dense-cluster case covers its anchor below ~80% *(Designing Interfaces p.439; [derived])*.
- **4** — anchor stays ≥80% visible in every tested case (including edge/dense clusters), but the overlay's box still intersects a sibling annotation/marker in at least one placement *(Universal Principles p.146 Layering — opaque/with-context mismatch; [derived])*.
- **5 — THRESHOLD:** clicked anchor's bounding box remains ≥~80% visible AND the overlay intersects no sibling annotation/marker, across every tested instance *(Designing Interfaces p.439; Universal Principles p.146; [derived] — both entailing sources' own objective-test floor)*. No overlay is clipped by an ancestor that scrolls or hides its overflow.
- **7** — threshold met, plus a visible pointer/highlight connects the overlay to its anchor in every case *(About Face pp.266-267 — transitions must "maintain context"; [derived])*.
- **9** — threshold + anchor connection met, plus with N overlays pinned simultaneously, pairwise intersection = 0 except exactly one remaining intersecting pair after reflow *(Universal Principles p.146 — transparent/with-context layering; [derived])*.
- **10** — full non-collision: with N overlays pinned, pairwise intersection = 0 (later ones reflow), competing content dims rather than being covered, anchor connected and ≥80% visible in every case *(all three sources converge; [derived])*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — derived (no book weight line); the entailing sources both carry med (Designing Interfaces' Focus-plus-Context, Universal Principles' Layering).

### DLG-8 — Escape and safety in every overlay
**Rule.** Every overlay/flow step keeps a visible way out and never traps; operations launched from it stay cancelable; deep states keep their wayfinding (breadcrumb/progress map) so the user knows where the overlay sits in the whole. Scrolling inside a modal, drawer or sheet never scrolls the page behind it.
**Grounding.**
- *Designing Interfaces* (Ch.3, Escape Hatch; p.194).
  - Mechanism: global navigation alone does not show a 'You are here' sign when "the hierarchy is too deep or large" (p.194) — a deep or jumped-into overlay state needs its own clickable ancestor slice.
- *Designing Interfaces* (pp.415–416, Cancelability). Cancel works at once; a cancel that lags makes the user doubt it worked.
  - Mechanism: an overlay that launches work but offers no immediate-effect cancel converts a secondary surface into a trap the user must wait out.
- *Krug* (p.101): Home one click away — the whole-app form of the same guarantee: from anywhere, one visible action returns the user to safe ground.
**Objective test.** (1) Cancel/back/close visible above the fold in every overlay/wizard step — 0 steps without one. (2) Any operation running >2s or blocking interaction has a Cancel adjacent to its progress indicator that takes effect within ≤2 seconds with a visible confirming status change (per ERR-6). (3) Any overlay state reachable at ≥3 levels of depth (or via deep-link/search) carries a clickable ancestor chain — 0 wayfinding elements on such a state = fail. (4) Scroll to the end of a modal, drawer or sheet and keep scrolling: the page behind does not move (`overscroll-behavior: contain`). An app shell under a desktop pointer does not rubber-band. (5) A modal sends focus to a control inside on open (the safest action for a destructive confirmation), keeps Tab cycling within itself (Shift reverses), closes on Escape, leaves the page behind inert, and on close gives focus back to whatever opened it, or to its nearest container.
**✗ WRONG.** A wizard step with no cancel or back, so the only exit is completing the flow; a deep-linked settings pane showing only its own title with no path up; a 10-second operation launched from a modal with no cancel at all. A drawer whose last scroll drags the page behind it.
**✓ RIGHT.** Every step shows a visible Cancel; `Home / Settings / Notifications / Email` renders as clickable links each jumping to that level; the in-flight operation shows a Cancel beside its progress bar that halts it instantly. At the end of the drawer the page behind stays put.
**Crop.** DI-13 (Fig. 3-55/3-57 breadcrumbs, pp.194–197; Fig. 8-24/8-25 cancelability, pp.416–417).
**Score (0–10).**
- **0** — a wizard/overlay step has no cancel or back control at all (the only exit is completing the flow), OR an operation >2s launched from an overlay has no Cancel/Stop control at all *(source: Designing Interfaces pp.415-416 Cancelability rung 0, p.194 Escape Hatch rung 0; scoring #22 rung 0, #1 rung 0)*.
- **2** — a Cancel control exists on the operation but takes noticeably >2s to take visible effect, or leaves ambiguous side effects; deep states show wayfinding text but it isn't clickable *(Designing Interfaces p.416; scoring #22 rung 3, #1 rung — degraded wayfinding)*.
- **4** — a Cancel/back/close control is visible above the fold in every step, and the ≥3-level-deep state has SOME clickable ancestor chain, but at least one link doesn't resolve to its real ancestor *(Designing Interfaces p.194 mechanism; Krug p.101)*.
- **5 — THRESHOLD:** Cancel/back/close visible above the fold in every overlay/wizard step; every operation >2s has a Cancel adjacent to its progress indicator halting within ≤2s with a visible confirming status change; every ≥3-level-deep or deep-linked state carries a clickable, correctly-resolving ancestor chain; zero trap states *(Designing Interfaces pp.194, 415-416; Krug p.101; scoring #22 rung 5-6, #1 rung 5-6 — both objective-test floors)*. Scrolling past the end of an overlay moves nothing behind it. A modal takes focus inside on open, cycles Tab within itself, leaves the background inert and hands focus back on close *(source: addyosmani/agent-skills, addyosmani/web-quality-skills, ibelick/skills, jakubkrehel/skills, nextlevelbuilder/ui-ux-pro-max-skill)*.
- **7** — threshold met, plus multiple concurrent cancelable operations each expose an unambiguous, specifically-labeled per-operation cancel *(Designing Interfaces p.416; scoring #22 rung 7-8)*.
- **9** — threshold + concurrent-cancel met, plus the breadcrumb/ancestor chain is a prominent, first-class component (not buried) integrated with search/filter state *(Designing Interfaces p.194, Fig.3-57; scoring #1 rung 9-10)*.
- **10** — full discipline: instant zero-side-effect cancellation demonstrated across all concurrent operations (per Google Play/Adobe CC), first-class integrated wayfinding, and zero trap states anywhere in the product *(Designing Interfaces pp.194, 416-417, Fig.8-24/25; Krug p.101)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — majority: Designing Interfaces' Cancelability high + Krug's home-one-click high, vs. Designing Interfaces' breadcrumbs med (noted).

### DLG-9 — Tooltips, hover previews and toasts keep time
**Rule.** A tooltip waits once, then its neighbours open at once. A hover preview waits for the pointer to rest. A toast leaves on its own.
**Grounding.** Outside sources, no book: Emil Kowalski's interface skills (tooltip delay, toast timing) and impeccable (hover intent). The toast values follow a common library default.
**Objective test.** (1) Hover three toolbar icons in turn: the second and third tooltips show in the first frame. (2) A hover preview opens only after the pointer rests on its trigger; leaving closes it with no delay. (3) A toast with no action leaves after about 4 seconds. A toast stays longer only while it carries an action, such as Undo (ERR-4). At most 3 toasts stack. (4) A toast timer pauses while the pointer rests on it, while it holds focus and while the tab is hidden; the gaps between stacked toasts are filled so a hover holds across them. A toast with an action and an error toast stay until dismissed or until the cause is fixed, and no critical information lives only in a timed toast.
**✗ WRONG.** A preview that pops open as the pointer crosses a list; every toolbar tooltip waits again; five toasts pile up and none leaves.
**✓ RIGHT.** The preview opens after a short rest; the next tooltip shows at once; a "Saved" toast leaves on its own after a few seconds.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a hover preview opens as the pointer crosses its trigger, or a toast with no action never leaves on its own.
- **5 — THRESHOLD:** tooltips after the first open at once. A hover preview waits for a rest and closes with no delay. A toast with no action leaves after about 4 seconds.
- **10 — ✓** the threshold holds on every surface, at most 3 toasts stack, and a toast stays past its time only while it carries an action. its timer pauses on hover, focus and a hidden tab, and an action or error toast stays *(source: emilkowalski/skills, jakubkrehel/skills, nextlevelbuilder/ui-ux-pro-max-skill)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): outside sources only (Emil Kowalski, impeccable); no book weight line.

### DLG-10 — A dialog takes the keyboard and gives it back
**Rule.** An open dialog holds the keyboard: the focus moves in, Tab stays in, Escape closes the top layer alone, and the focus goes back to the control that opened it. The page behind stays where it was.
**Grounding.** Outside sources, no book:
- jakubkrehel/skills (MIT): the focus starts inside, on the safe act where something is destroyed, and returns at the end.
- ibelick/skills (MIT): the page behind keeps its place.
- nextlevelbuilder/ui-ux-pro-max-skill (MIT): Tab stays inside and Escape closes.
- addyosmani/agent-skills (MIT): the focus moves in and goes back.
- Mechanism: a person on the keyboard whose focus stays behind acts on a page that they cannot see.
**Objective test.** With the keyboard alone, open each dialog. The focus stands inside at once: on the first field, or on the safe act of a dialog that destroys something. Tab never reaches the page behind. With a menu open inside, Escape closes the menu first and the dialog at the next press. After that the focus stands on the control that opened it, or on its neighbour when it is gone. The page behind has not moved. A dialog taller than the window scrolls its body, and its acts stay in view.
**✗ WRONG.** A dialog opens, Tab walks through the menu of the page under it, and after Escape the page stands at its top.
**✓ RIGHT.** The cursor waits in the first field; Escape leads back to the button that opened the dialog.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the focus stays on the page behind, or is lost after the dialog `[derived]`.
- **5 — THRESHOLD:** the whole path works with the keyboard alone on every dialog and sheet `[derived]`.
- **10 — ✓** stacked layers close one by one in the order in which they opened `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3): without it a person on the keyboard is lost.
