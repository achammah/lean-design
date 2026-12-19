# Navigation & Orientation

Where am I, what is this, where can I go. Pillars: 2, 3, 4.

---


### NAV-1 — Every screen answers the trunk-test questions at a glance
**Rule.** Any screen, reached from anywhere, instantly answers: what system is this (site ID)? what screen am I on (page name)? what are the main sections? what are my options here? where am I ("you are here")? how do I search? A home surface additionally answers what the thing IS and why be here.
**Grounding.**
- Krug, trunk test, pp.112–113. Mechanism — the test must run at a blur, not scrutiny, p.113.
- Krug, big picture, p.115, p.124. Mechanism: clarity has no internal champion, so insiders cannot grade it.
- Krug, self-evidence (first law), p.29; the neighbor test — a cold viewer could look at your Home page and say what kind of site it is (p.29). Mechanism: each unresolved "what is this?" fills a thought balloon; small hesitations compound into fatigue and abandonment.
**Objective test.** Perform the book's procedure: screenshot a page reached mid-flow (not home), view it blurred/at arm's length, and time locating each of: Site ID, Page name, Sections, Local nav, "You are here" indicator, Search — each must be locatable in ≤2 seconds of blurred viewing; failing items are the defects. Home: a zero-context viewer, shown only the above-the-fold hero, states what the product does within 5 seconds — any hedge, guess, or "I'm not sure" = fail.
**✗ WRONG.** A deep settings pane showing only a back arrow and controls — no product identity, no title, no breadcrumb — so a user arriving via deep link cannot tell what product they're in; a homepage hero reading only "Reimagine what's possible" over an abstract gradient.
**✓ RIGHT.** The pane keeps the persistent header (logo + name), titles itself "Settings > Notifications," and highlights "Notifications" in the settings nav; the hero names the product category in plain words.
**Crop.** KR-04, KR-06.
**Score (0–10).**
- **0** — zero trunk-test items locatable at a blur, AND a cold-viewer cannot state page identity even unblurred *(source: Krug #1 "0" p.29 self-evidence; Krug #11 "0" p.112–113 trunk test — the settings sub-page case)*.
- **1** — 1–2 trunk-test items locatable blurred; a lost user arriving mid-flow still can't orient *(Krug #11 "3")*.
- **2** — 3 items locatable, but Site ID or Page name itself is one of the missing/unlocatable ones *(Krug #11 "3"; #1 "3" — wrong/no-guess)*.
- **3** — Site ID + Page name locatable blurred; Local nav or "You are here" is weak/missing; home hero (if present) only vague/generic category *(Krug #11 "5–6"; #18 "3")*.
- **4** — 5 of 6 items locatable blurred (only Search or one minor item absent/slow); cold viewer names identity correctly but hesitantly *(Krug #11 "7–8"; #1 "5–6")*.
- **5 — THRESHOLD:** all applicable trunk-test items (Site ID, Page name, Sections, Local nav, "You are here", Search) locatable ≤2s blurred; home hero states product category and a 5s viewer answers, with some hesitation *(Krug #11 "9–10" floor; #18 "5–6")*.
- **6** — as 5 + cold-viewer states identity instantly, zero hedge *(Krug #1 "7–8")*.
- **7** — as 6 + big-picture hero states the specific function, not just category *(Krug #18 "7–8")*.
- **8** — as 7 + every located item was found from overall appearance alone (position/shape/size), no text legibility needed *(Krug #11 mechanism p.113 — "relying solely on the overall appearance of things")*.
- **9** — as 8 + cold-viewer states identity+purpose in one sentence, instantly, zero hesitation *(Krug #1 "9–10")*.
- **10** — ✓ full trunk test passes at blur with zero exceptions, AND home hero passes the 5s zero-hedge naming test *(Krug #1 "9–10"; #11 "9–10"; #18 "9–10")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Krug #1 "ultimate tie breaker", #11 trunk test, #18 big picture: all rated high; unanimous.


### NAV-2 — Nav elements must earn their place
**Rule.** A wayfinding element belongs only if it answers "where am I / where can I go" better than its absence; more nav chrome than destinations is clutter.
**Grounding.** Designing Interfaces, p.194. The pattern's own Use-When is the earn-your-place test: breadcrumbs matter because global navigation alone cannot show where you are when "the hierarchy is too deep or large" (p.194). Mechanism: each wayfinding pattern is justified by a condition (depth, abrupt entry) — absent the condition, the element is pure weight; DENS-3's subtraction audit applies to chrome.
**Objective test.** Count wayfinding affordances vs distinct reachable destinations/levels on the screen; remove-test each nav element — zero orientation loss = cut it. Conversely, any screen at ≥3 levels of navigational depth (or reached via search/filter/deep-link) must carry ≥1 wayfinding element resolving to a clickable ancestor chain — zero such elements on a ≥3-level-deep screen = fail (p.194–195).
**✗ WRONG.** A breadcrumb, a section tab bar, AND a sidebar all encoding the same two levels of a shallow app — three mechanisms doing one job; meanwhile a filter-reached detail page four levels deep shows only its own title.
**✓ RIGHT.** One mechanism per orientation job: the shallow app keeps only its tab bar; the deep detail page shows `Home / Settings / Notifications / Email` as clickable links.
**Crop.** DI-13.
**Score (0–10).**
- **0** — a ≥3-level-deep (or search/filter-reached) screen has zero wayfinding element, AND/OR ≥2 redundant mechanisms encode the same levels (breadcrumb + tab bar + sidebar for two levels) *(source: Designing Interfaces #1 "0" p.194 — the settings sub-page ✗)*.
- **2** — a wayfinding element exists on deep screens but doesn't resolve to a clickable ancestor chain (static text only, e.g. "Settings > Notifications" unlinked) *(DI #1 "3")*.
- **4** — breadcrumb/equivalent present + clickable at every ≥3-level-deep node, resolving to real ancestors, but the current level isn't visually distinguished from them; exactly one nav mechanism is still cuttable with zero orientation loss *(DI #1 "5–6" objective floor)*.
- **5 — THRESHOLD:** breadcrumb/equivalent present + clickable at every qualifying deep screen, resolving to real ancestors; zero remaining nav elements survive the remove-test as redundant *(DI #1 "5–6")*.
- **6** — as 5 + breadcrumb is prominent, not buried *(DI #1 "7–8")*.
- **7** — as 6 + current level visually distinguished from clickable ancestors (non-link styling, weight/color difference) *(DI #1 "7–8")*.
- **8** — as 7 + breadcrumb is a first-class, prominent component integrated with search/filter state, so search-reached deep pages still show the full ancestor slice *(DI #1 "9–10")*.
- **10** — ✓ matches the B&H Photo standard: prominent, clickable, distinguished breadcrumb on every qualifying screen including search-reached ones, zero redundant mechanisms anywhere *(DI #1 "9–10")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Designing Interfaces #1: med ("matters only once depth ≥3"); sole source.

### NAV-3 — Group destinations; structure choice
**Rule.** Many destinations → labeled clusters revealed progressively (fat menus/sections), never one flat run; overwhelming option sets get structuring facets. Mechanics in GEST-6, DENS-1/2; nudge framing (structured choices) in HIER-9. The navigation of an app `[derived]`: at most 5 top-level items; breadcrumbs from 3 levels down; one pattern per level (never tabs, a side bar and a bottom bar mixed at one level), in a placement that does not change by page type; a side bar only from 1024px of width; each item carries an icon AND a visible text label (the tooltip that DENS-8 accepts for an icon-only control is not enough for a navigation item), except on a bottom bar whose design record picks "current only" in the Bottom bar labels setting; a top-level label is one plain noun that never wraps, and a collapsed navigation keeps the main action in view; dangerous actions (delete, log out) sit away from the destinations.
**Grounding.**
- Laws of UX, progressive disclosure, p.116 — Stripe's hover-menus let users scan and find what matters without digging through a mountain of content (p.116).
- Laws of UX, chunking mechanism, p.36 — grouping cues, not item caps, make dense sets scannable (pp.36–37).
- Universal Principles, structured choices/nudge, p.170; a long undifferentiated option list must be filterable/browsable by a structuring facet rather than presented flat (the book's Netflix Structured Choices example, p.170).
**Objective test.** GEST-6's grouped-run check; top-level visible items materially fewer than total reachable items (DENS-1) — sub-items reached via a single additional interaction (hover/expand), ≤~7 top-level categories visible by default; every group of ≥5 related items carries a visible grouping cue (heading, divider, or ≥1.5× inter-group spacing vs within-group; an app screen is written at 2:1: SPACE-4 `[derived]`); long option sets expose a structuring facet, not one flat list. `[derived]` App reading: more than 5 top-level items in the navigation of an app = flag; a screen 3 or more levels deep with no breadcrumb = fail (NAV-9); two navigation patterns at one level, or a navigation that moves between page types = fail (NAV-4); an item with an icon and no label = fail, except on a bottom bar whose record picks "current only": there the current item always shows its label, and each icon shown without its label is one of the closed set DENS-8 names (home, search, back, close, hamburger), any other = flag; by default every item of a bottom bar shows its label; a destructive action or log out placed among the destinations = flag. `[derived]` Labels and widths: each top-level label is 1 word and stays on one line at 1024px; at 768 and 820px the header shows the logo, the main action and a menu button of 44px; at 375px no navigation or tab row scrolls sideways: the navigation becomes a menu, and tabs shrink and truncate, their full name on hover, focus and tap (TABLE-1).
**✗ WRONG.** 40 sub-pages flatly listed in the main nav across every category simultaneously, no grouping, no hover-reveal. An app with tabs, a side bar and a bottom bar at one level, nine icon-only items, and "Delete workspace" between two destinations. A tab row that scrolls sideways at 375; a tablet header with only the logo and the menu.
**✓ RIGHT.** 6 labeled categories, sub-items revealed on hover/expand — same 40 destinations, now staged and chunked. An app with a side bar of 5 items, each an icon with its label, breadcrumbs on the third level, and log out in the account menu. On the phone a menu grid; "Book" beside the menu button.
**Crop.** LU-05, LU-20.
**Score (0–10).**
- **0** — a primary nav/toolbar flatly lists all reachable items (e.g. 40 sub-pages) simultaneously with no grouping or hover-reveal, AND a dense region (≥5 related items) has zero grouping cue *(source: Laws of UX #26 "0" p.116; Laws of UX #6 "0" — "a genuine wall of controls")*.
- **2** — some grouping exists but top-level item count is still >10 always-visible with only partial deferral of sub-items; grouping cues inconsistent across sections *(Laws of UX #26 "3"; #6 "3")*.
- **4** — top-level exposes only ≤~7 categories by default, sub-items reached via one additional interaction, but ≥1 group cue is missing/weak, or a ≥15-item option set has only a search box, not a structuring facet *(Laws of UX #26 "5–6"; #6 "5–6"; Universal Principles Nudge "3")*.
- **5 — THRESHOLD:** ≤~7 top-level categories visible by default, deeper sub-items deferred via one interaction (hover/click-expand); every group of ≥5 related items carries a visible grouping cue (heading, divider, or ≥1.5× inter-group vs within-group spacing); any ≥15-item option set exposes a structuring facet *(Laws of UX #26 "5–6"; #6 "5–6"; Universal Principles Nudge "5–6")*.
- **6** — as 5 + the reveal interaction is low-friction (hover, not a full page nav or multi-click) *(Laws of UX #26 "7–8")*.
- **7** — as 6 + grouping cues are consistent and labeled across the whole surface, reflecting genuine semantic categories, not arbitrary chunks *(Laws of UX #6 "7–8")*; in an app: ≤5 top-level items, one navigation pattern per level, each item with its icon and its label (on a bottom bar whose record picks "current only", the current item's label), labels of one word on one line, and no navigation or tab row that scrolls sideways on a phone *([derived])*.
- **8** — as 7 + the structuring facet covers the entire long set (not a partial filter) and the choice remains genuinely unrestricted (easy to browse/change) *(Universal Principles Nudge "7–8")*; in an app: breadcrumbs from 3 levels down, and no destructive action among the destinations *([derived])*.
- **9** — as 8 + revealed sub-item menus are themselves organized/labeled, not a flat dump behind the trigger *(Laws of UX #26 "9–10")*.
- **10** — ✓ matches the Stripe/Netflix standard: a small top-level set, hover reveals well-organized sub-menus, zero flat runs anywhere, structuring facets on every long list *(Laws of UX #26 "9–10"; #6 "9–10"; Universal Principles Nudge "9–10")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — majority: Universal Principles Progressive Disclosure high, Universal Nudge (structured choices) high, Laws of UX Chunking high, vs Laws of UX #26 med and Designing Interfaces #11 med — noted disagreement, majority high.


### NAV-4 — Persistent chrome, stable promise
**Rule.** Global navigation recurs in the same place/style/item-set on every screen; ≤5 utilities; focused task flows (checkout/registration) are the stated exception. Full spec → XCON-7.
**Grounding.** Krug, p.97 — Site ID, Sections, Utilities, Search — with the hard cap, p.101. Mechanism: recurrence in the same place/style is a stability promise — each unexplained shift forces re-orientation and erodes trust in the frame itself.
**Objective test.** XCON-7's five-page diff: diff the nav's item set, position, and styling across ≥5 representative pages (excluding declared checkout/registration exceptions) — zero unexplained differences allowed; count of persistent utility items ≤5.
**✗ WRONG.** The main nav shows 8 utility links on the homepage but 5 different ones on the product page, with the logo moved from top-left to top-center.
**✓ RIGHT.** The same 5 utility links, same logo position, same section list appear identically on every non-checkout page.
**Crop.** KR-04.
**Score (0–10).**
- **0** — the nav's item set, position, or styling changes substantially across pages with no declared exception (logo moves, item count/set differs) *(source: Krug #12 "0" p.101 — the 8-vs-5 utility links case)*.
- **3** — nav is mostly stable, but ≥2 unexplained differences exist across a ≥5-page sample *(Krug #12 "3")*.
- **5 — THRESHOLD:** nav is stable in position and core sections, but 1 unexplained utility-item or styling difference remains; persistent utility items ≤5 *(Krug #12 "5–6")*.
- **7** — nav is identical across all sampled pages except declared exceptions (checkout/registration); utility count ≤5 *(Krug #12 "7–8")*.
- **10** — ✓ zero unexplained differences across any sampled page; utility items ≤5 and clearly the most-needed ones; focused flows (checkout/registration) either keep the full nav or a deliberately minimal variant retaining Site ID *(Krug #12 "9–10"; Krug #97/#101 persistent-nav spec p.97, p.101)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Krug #12: high ("high blast radius when violated"); sole source.

### NAV-5 — Location indicators must be unmissable
**Rule.** "You are here" needs ≥2 simultaneous visual distinctions (e.g., color AND bold AND fill) — designer instinct toward subtlety reliably fails hurried users; active tabs must visually connect to their content.
**Grounding.** Krug, p.109. And the calibration maxim, p.109. Mechanism: hurried, scanning users miss single-channel cues entirely — the designer's studio viewing conditions systematically overestimate salience; the tab-pop comparison shows the front-most affordance made or broken by contrast + connection to its panel.
**Objective test.** The current-location marker differs from the inactive baseline on ≥2 independent channels (of: color, weight, background fill, border, icon, size); a single-channel difference (e.g., only a slightly darker gray) = fail. Active tab must be visually continuous with its panel (shared fill/border, no separating line).
**✗ WRONG.** The active tab rendered 5% darker grey than inactive tabs — same weight, same size, no border.
**✓ RIGHT.** Bold text + colored underline + filled background — three simultaneous cues — with the tab fused to its content panel.
**Crop.** KR-01, KR-05.
**Score (0–10).**
- **0** — no distinguishable current-location indicator exists at all (active and inactive items render identically) *(source: Krug #15 "0")*.
- **2** — exactly 1 weak channel differs (e.g. ~5% darker gray) — the subtle-failure case Krug names explicitly *(Krug #15 "3")*.
- **4** — 1 clear channel differs (a distinct color OR bold, alone), identifiable only at full resolution, not survivable at a blur *(Krug #15 "5–6" — single-channel)*.
- **5 — THRESHOLD:** ≥2 independent channels differ (e.g. color + bold, or underline + fill), and the active item is identifiable in a blurred screenshot *(Krug #15 "7–8"; calibration maxim p.109)*.
- **6** — as 5 + the active tab (where a tab construct exists) is visually continuous with its content panel — shared fill/border, no separating line; where no tab/panel construct exists, the indicator adjoins the content it governs *(Krug p.109 tab-pop mechanism)*.
- **8** — as 6 + the same active-state treatment is used consistently at every nav level/surface *(Krug #15 "9–10" mechanism — consistency implied by "unmissable at a glance" everywhere)*.
- **10** — ✓ ≥3 simultaneous channels distinguish the active item (bold + colored underline + filled background), fused to its content panel, unmissable at a glance across every surface *(Krug #15 "9–10")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Krug #15: med (a specific instance of the broader hierarchy principle); sole source.


### NAV-6 — Name-match and deep-link contracts
**Rule.** Clicked label ≈ destination heading; deep entries land on the specific target. Full spec → XCON-6. The address holds the state `[derived]`: filters, sort, tab, page and the open item live in it, so a copied link, a reload and Back all return the same view.
**Grounding.** Krug, name-match, p.106. Krug, deep-link integrity, p.185. Mechanism: both are broken promises — the mismatch or the dumped landing forces the user to re-derive what the system promised to deliver.
**Objective test.** XCON-6's token-overlap and entry-point checks: click-test every primary nav/CTA label against the destination's H1/page title — flag any pair with <70% token overlap lacking an obviously-equivalent reason (Krug's tolerated case: "Gifts for Him" → "Gifts for Men," p.106). For every external entry point (email link, push notification, shared URL, search result), the resulting screen must be the specific referenced content — any entry landing on Home/generic feed instead of its target = fail, zero tolerance. `[derived]` Set a filter and copy the address into a new tab: the same view opens. A click on a bar, a cell or a row filters the screen and shows a removable chip; Back clears it. A Cmd or Ctrl click on a navigation item opens a new tab. Closing a detail or a lightbox returns the list to its scroll position within 8px. A filter or a transition never adds a hash that makes the page jump.
**✗ WRONG.** A nav link "Pricing" opens a page headed "Plans & Packages" with no echo of "Pricing" above the fold; a "Your order has shipped" notification opens the app's generic home feed. A filtered view lost on reload; closing a detail jumps the list to the top.
**✓ RIGHT.** "Pricing" leads to an H1 reading "Pricing"; the shipping notification opens that order's tracking detail screen. `?status=late&page=2` restores the view.
**Crop.** none.
**Score (0–10).** Deep-link's zero-tolerance framing caps the score: any entry point landing on a generic Home/feed holds the ladder at rung 0–1 regardless of name-match quality.
- **0** — any external entry point (email link, notification, shared URL, search result) lands on a generic Home/feed instead of the referenced content, OR a nav/CTA label and its destination H1 share no discernible relationship with no echo anywhere above the fold *(source: Krug #28 "0" p.185 — shipping-notification-to-home-feed; Krug #14 "0" p.106 — "Pricing"→"Plans & Packages")*.
- **2** — deep-link entry lands closer to the target (right section) but not the specific item; name-match overlap is <70% with no equivalence *(Krug #28 "3"; #14 "3")*.
- **4** — deep-link lands on the correct content but drops context (e.g. right order, wrong tab); name-match overlap is borderline ~60–70% *(Krug #28 "5–6"; #14 "5–6")*.
- **5 — THRESHOLD:** deep-link lands on the exact referenced content with only cosmetic context loss; name-match overlap is ≥70% or an obviously-equivalent phrasing ("Gifts for Him"→"Gifts for Men"); clicked words echoed somewhere on the destination *(Krug #28 "7–8"; #14 "7–8")*.
- **7** — as 5 + the echo is above the fold, and deep-linked context (item + sub-state/tab) both arrive correct *(Krug #14 mechanism p.106; #28 "9–10" context clause)*.; filters, sort, tab, page and open item live in the address and survive a reload and Back *([derived])*
- **10** — ✓ every deep-link entry point lands precisely on the referenced content in full context with zero extra navigation, AND label/H1 match exactly or near-exactly *(Krug #28 "9–10" — direct-to-order-tracking; #14 "9–10" — "Pricing"→"Pricing")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — split source: Krug #14 name-match med vs Krug #28 deep-link high ("zero tolerance", binary); deep-link's zero-tolerance framing carries the majority of the principle's risk — noted, resolved high.

### NAV-7 — Depth doesn't decay
**Rule.** Level-2/3+ navigation keeps level-1's visual system, spacing, and indicator logic — the ad-hoc decay zone is where users actually spend their time. Full spec → XCON-8.
**Grounding.** Krug, p.104. Mechanism: designers run out of time on levels 1–2 and stakeholders under-invest because "it's not primary... it's not even secondary" — yet users spend as much time on lower-level pages as at the top (p.104), so the neglected zone carries the real traffic.
**Objective test.** Token diff level 1 vs deepest level: compare the nav's spacing unit, indicator style, and grouping logic at level 1 against level 3 (or deepest available) — they must resolve to the same design tokens; any level introducing a one-off pattern not used elsewhere in the nav system fails.
**✗ WRONG.** Level-1 nav is a clean horizontal tab bar with a consistent "you are here" underline; by level 3, sub-items are an unstyled bullet list with no active-state indicator at all.
**✓ RIGHT.** Level-3 sub-items use the same active-state underline/bold treatment and spacing rhythm as level 1, just nested one indent deeper.
**Crop.** none.
**Score (0–10).**
- **0** — deepest level abandons the level-1 system entirely — unstyled bullet list, no active-state indicator at all *(source: Krug #16 "0" p.104 — the level-3-bullet-list case)*.
- **2** — deepest level uses some structure but a materially different visual language (different spacing unit, no active-state at all) *(Krug #16 "3")*.
- **4** — deepest level has an active-state indicator and consistent spacing, but introduces ≥1 one-off pattern not used at level 1, and/or sub-items are grouped by ad-hoc logic *(Krug #16 "5–6")*.
- **5 — THRESHOLD:** deepest level matches level-1 tokens (spacing unit, indicator style) with only minor cosmetic drift; grouping logic at depth matches level 1 *(Krug #16 "7–8")*.
- **7** — as 5 + zero one-off patterns anywhere in the nav system below level 1 *(Krug #16 mechanism — no materially different visual language, p.104)*.
- **10** — ✓ deepest level uses identical design tokens (spacing, indicator style, grouping logic) as level 1, just nested one indent deeper *(Krug #16 "9–10")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface (fewer than 3 nav levels).
**Weight.** med (2) — Krug #16: med ("only applicable to ≥3 nav levels"); sole source.

### NAV-8 — Linear flows carry a progress map
**Rule.** Any ≥3-step linear flow (wizard, checkout) shows total steps, current position, and completed steps as navigable (future steps disabled until unlocked); a bare page-count suffices only where navigation isn't the point.
**Grounding.** Designing Interfaces, "Progress Indicator", p.189. They also "serve as navigational devices," letting a user return to a completed step by clicking it in the map of steps (p.189). Boundary cases: the National Geographic Kids slideshow's bare page count, which cannot be used to move through the sequence (p.190) is valid only when navigation isn't the point; transactional flows gate the future — B&H Photo's checkout steps stay disabled until the earlier required step is done (p.193). Mechanism: knowing remaining effort is what lets users decide to continue at all — an unmapped flow forces a blind commitment.
**Objective test.** ≥3-step flows expose (a) total step count, (b) current position, (c) completed steps as clickable/navigable; absence of (a) or (b) = fail; transactional flows (checkout, application) must also supply (c) and disable not-yet-reachable steps.
**✗ WRONG.** A 5-screen onboarding wizard with no step count or position indication at all — the user cannot estimate remaining effort or return to a prior step.
**✓ RIGHT.** Three linked steps "1 Shipping", "2 Payment", "3 Review": current step highlighted, completed steps clickable back, future steps visibly disabled until unlocked.
**Crop.** DI-13.
**Score (0–10).**
- **0** — a ≥3-step flow shows no count, no position at all *(source: Designing Interfaces #2 "0" p.189 — the onboarding-wizard ✗)*.
- **3** — shows a bare page count ("3 of 5") with no navigability — acceptable ONLY per the book's own carve-out when navigation isn't the point (narrative/slideshow); a transactional flow (checkout, application) at this level still fails, since completed-step navigability is required for that class *(DI #2 "3")*.
- **5 — THRESHOLD:** total steps + current position exposed; for transactional flows, completed steps are clickable and future/disabled steps are clearly inert (B&H Photo pattern) *(DI #2 "5–6")*.
- **7** — as 5 + disabled-state and labels make clear WHY a step is unreachable (dependency, not just greyed), and steps carry names (Shipping/Payment/Review), not bare numbers *(DI #2 "7–8")*.
- **10** — ✓ full back-and-forth progress map (Mini Cooper configurator pattern) — freely navigable in both directions, current step highlighted, no dead ends *(DI #2 "9–10")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no ≥3-step linear flow).
**Weight.** high (3) — Designing Interfaces #2: "high for checkout/application flows; low for narrative/slideshow flows" — conditional weight noted; scored surfaces with only narrative flows are usually N/A here, so the transactional high governs.

### NAV-9 — Focus plus context on drill-down
**Rule.** Zooming/drilling retains an echo of the whole — an overview inset with a viewport rectangle, a breadcrumb, dimmed-but-visible surroundings — so precision never costs bearings; a detail view with no position indicator and no one-action return is orphaned.
**Grounding.** Designing Interfaces, p.439. The concrete mechanism, p.440; breadcrumbs are "a single linear 'slice' of the overall map" (p.194). Universal Principles, layering, p.146 — drill-down is a layer switch, and the layer type must match the data's relationship structure (hierarchical data → nested/collapsible layers, not a flat cut).
**Objective test.** After any drill/zoom action, the interface still exposes (a) an indicator of the zoomed region's position within the whole (inset, viewport rectangle, breadcrumb, dimmed surroundings), or (b) a one-action path back to the prior overview; neither = fail (orphaned drill-down). Layer-type check: hierarchical data presented without nesting/collapse (or sequential data without a linear map) is a layering-type mismatch.
**✗ WRONG.** Clicking a data point on a dense scatter plot navigates to a full-screen detail with no back button, no breadcrumb, and no mini-map showing where that point sat in the original plot.
**✓ RIGHT.** The detail keeps a small inset of the full plot with the selected point highlighted — or a one-click "back to overview" affordance — per the overview-plus-viewport-rectangle technique.
**Crop.** DI-13.
**Score (0–10).**
- **0** — a drill-down/zoom navigates away with no indicator of position-in-whole and no one-click return, AND/OR content with a clear structural relationship (hierarchical/sequential) is presented in a mismatched layering type (a hierarchy forced flat) *(source: Designing Interfaces #14 "0" p.439–440 — full-screen-detail-with-no-way-back; Universal Principles Layering "0")*.
- **2** — a return path exists (browser-back/generic escape) but no position-in-whole indicator is ever shown; layering type is a poor fit, losing some structure *(DI #14 "3"; Universal Principles Layering "3")*.
- **4** — either (a) a position indicator (mini-map/viewport rectangle/breadcrumb) OR (b) a one-action path back is present, not both; the drilled item is unmarked within any context indicator that does exist *(DI #14 "5–6")*.
- **5 — THRESHOLD:** both (a) a position-in-whole indicator and (b) a one-action return control are present; the layering type used matches the content's actual relationship type (hierarchical → nested/collapsible; sequential → linear map) *(DI #14 "7–8"; Universal Principles Layering "5–6")*.
- **7** — as 5 + the drilled item is highlighted within the context indicator (selected point marked in the inset/breadcrumb leaf), and layer transitions (expand/collapse, popup, overlay) are smooth without losing context *(DI #14 mechanism; Universal Principles Layering "7–8")*.
- **10** — ✓ a live overview-plus-viewport inset stays visible DURING the detail view (not just reachable via a button) with the focus marked, matching the layering type a reviewer couldn't swap without degrading the content's structure *(DI #14 "9–10"; Universal Principles Layering "9–10")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no drill-down/zoom interaction).
**Weight.** med (2) — Designing Interfaces #14 med and Universal Principles Layering med; unanimous.

### NAV-10 — The title of the window names the place
**Rule.** The title of the window names the item first, then its place, then the product. It changes with every page, also where the page changes without a reload, and the focus then goes to the new heading.
**Grounding.** Outside sources, no book:
- jakubkrehel/skills (MIT): the title goes from the most exact to the least, and a change of page moves the focus to the new heading.
- vercel-labs/web-interface-guidelines (MIT): each page names its own item, never one title for the whole product.
- Mechanism: a person with twelve tabs sees only the first two words of each.
**Objective test.** Open five pages of the product in five tabs: each is told apart by its first two words. Go from page to page by the menu: the title changes each time. The history of the browser reads as a list of places. A count of what waits may stand in front.
**✗ WRONG.** Five tabs that all read "Atlas, the platform for modern teams".
**✓ RIGHT.** "North Shop, Customers, Atlas".
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** all pages share one title `[derived]`.
- **5 — THRESHOLD:** each page names its item first, and the title changes with the page `[derived]`.
- **10 — ✓** the history of the browser alone leads back to any item by its name `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** low (1): small, and met by everyone who works in tabs.

### NAV-11 — Document title
**Rule.** Each page has its own descriptive document title that names the current context, so tabs, history entries and assistive tools tell pages apart.
**Grounding.** Derived: no book states it; three outside sources state it (addyosmani/agent-skills, addyosmani/web-quality-skills, vercel-labs/agent-skills). `[derived]` Mechanism: the title is the first thing a screen reader speaks on arrival and the only label of a tab or history entry; a shared title makes pages indistinguishable there.
**Objective test.** Read the title of every page of the flow: count the pages that share a title with another page, target 0. Each title names the page and, where it helps, the product or section; a title of the product name alone = flag. Not measured on graded screens: each graded screen is one page, so no two titles can be compared.
**✗ WRONG.** Every page titled with the product name; a tab strip of identical labels.
**✓ RIGHT.** Titles such as Billing settings, then the product name; each tab reads differently.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** every page carries the same title, or none `[derived]`.
- **5 — THRESHOLD:** no two pages share a title `[derived]`.
- **10 — ✓** + each title names the page and its context, and it changes with the state that changes the page `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived from outside sources; the title is the label of every tab and history entry.

### NAV-12 — The top bar stands at the top of the screen
**Rule.** A top bar stands at the top edge of the screen, above the page. It carries the place the person is in and the way to the rest of the product, and nothing else takes its position.
**Grounding.** Measured, not derived from a book: a top bar stands at the top on 1071 of 1096 (98%) of the top bars read. *(source: the real screens read for this library, counted by kind of part and by job of the screen)* Per job of the screen:
- overview 94 of 94; showcase 85 of 87; table 55 of 55; record 43 of 43; editor 42 of 42; gallery 41 of 41; conversation 39 of 39; steps 28 of 28; analysis 26 of 26; layers 26 of 26; feed 23 of 23; form 21 of 21
**Objective test.** Find the top bar. It touches the top edge, with no band of content above it. Count the top bars that stand lower or at a side: there should be none.
**✗ WRONG.** A top bar placed under the page title, or at the foot of the screen.
**✓ RIGHT.** The top bar is the first band, at the top edge, on every job of the screen.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the bar stands under other content or at the foot.
- **5 — THRESHOLD:** the bar stands at the top edge.
- **10 — ✓** + the same bar and the same place on every screen of the flow.
**Weight.** low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit.

### NAV-13 — A side menu stands at the left edge
**Rule.** A side menu stands at the left edge of the screen, full height beside the page.
**Grounding.** Measured, not derived from a book: a side menu stands at the left on 467 of 512 (91%) of the side menus read. *(source: the real screens read for this library, counted by kind of part and by job of the screen)* Per job of the screen:
- overview 86 of 88; table 33 of 34; editor 25 of 28; analysis 24 of 24
**Objective test.** Find the side menu. It touches the left edge and spans the height of the page. Count the side menus that stand at the right or inside the page: there should be none.
**✗ WRONG.** A side menu in the middle of the page, or at the right edge, with no reason.
**✓ RIGHT.** The side menu at the left edge, full height.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the menu stands inside the page or at the right.
- **5 — THRESHOLD:** the menu stands at the left edge.
- **10 — ✓** + the menu has the same width and place on every screen of the flow.
**Weight.** low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit.

### NAV-14 — A bottom menu stands at the foot of the screen
**Rule.** A bar of main places used on a phone stands at the foot of the screen, within reach of the thumb.
**Grounding.** Measured, not derived from a book: a bottom menu stands at the foot on 112 of 124 (90%) of the bottom menus read. *(source: the real screens read for this library, counted by kind of part and by job of the screen)*
**Objective test.** Find the bottom menu. It touches the bottom edge. Count the bottom menus that stand higher: there should be none.
**✗ WRONG.** The main places of a phone app set in a bar at the top.
**✓ RIGHT.** Three to five main places in a bar at the foot.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the main places of a phone stand at the top or in the middle.
- **5 — THRESHOLD:** the bar stands at the foot edge.
- **10 — ✓** + it stays in place when the page scrolls.
**Weight.** low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit.

### NAV-15 — The path to the place stands at the top
**Rule.** A path of places (breadcrumb) stands near the top of the screen, above the page title.
**Grounding.** Measured, not derived from a book: a path stands at the top on 43 of 47 (91%) of the paths read. *(source: the real screens read for this library, counted by kind of part and by job of the screen)*
**Objective test.** Find the path. It stands in the top third of the screen and above the page title. Count the paths that stand lower: there should be none.
**✗ WRONG.** A path set under the content.
**✓ RIGHT.** The path above the page title.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the path stands under the content.
- **5 — THRESHOLD:** the path stands at the top.
- **10 — ✓** + each place of the path leads back to it.
**Weight.** low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit.

### NAV-16 — The search field stands at the top
**Rule.** A search field stands in the top third of the screen, in the top bar or just under it.
**Grounding.** Measured, not derived from a book: a search field stands at the top on 72 of 86 (84%) of the search fields read. *(source: the real screens read for this library, counted by kind of part and by job of the screen)*
**Objective test.** Find the search field. It stands in the top third of the screen. Count the search fields that stand lower: there should be none.
**✗ WRONG.** A search field at the foot of a long page.
**✓ RIGHT.** A search field in the top bar.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the search field stands low on the page.
- **5 — THRESHOLD:** the search field stands at the top.
- **10 — ✓** + the same place on every screen of the flow.
**Weight.** low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit.

### NAV-17 — The logo stands at the left end of the top bar
**Rule.** On a site, the logo stands at the left end of the top bar, before the links.
**Grounding.** Measured, not derived from a book: the logo stands at the left end on 71 of 87 (82%) of the top bars of showcase pages read. *(source: the real screens read for this library, counted by kind of part and by job of the screen)*
**Objective test.** On a showcase page read the top bar from the left. The logo is the first piece. Count the top bars with the logo elsewhere: there should be none.
**✗ WRONG.** A logo in the middle with links at both sides, on a page with no reason for it.
**✓ RIGHT.** Logo at the left, links in the middle, one act at the right.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the logo stands in the middle or at the right with no reason.
- **5 — THRESHOLD:** the logo is the first piece at the left.
- **10 — ✓** + the logo leads to the home page.
**Weight.** low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit.
