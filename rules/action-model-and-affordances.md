# Action Model & Affordances

What looks interactive, what each control promises, how actions are ranked and reached. Covers view-vs-edit, context menus, primary/secondary, honest affordances. Pillars: 2, 3, 4.

---

### AFFORD-1 — Mental-model alignment: match what users learned everywhere else
**Rule.** Users transfer expectations from every other product onto yours; deviate from convention only with a stated reason, stage large changes with opt-in/preview/revert, and keep even novel designs recognizable as their category.
**Grounding.**
- *Laws of UX* (Jakob's Law), p.1 Mechanism: familiarity lets people apply an existing mental model — "what we think we know about a system" (p.3) — so zero effort goes to re-learning structure. Paired evidence: Snapchat's untested 2018 redesign cost it ad views, revenue and users (p.4), while YouTube's 2017 redesign of similar magnitude let users preview the new design, give feedback and revert to the old one (p.5) — same change size, no backlash, because the transition was staged.
- *Universal Principles* (Mental Model), p.154 Mechanism: the ABS-brakes case — despite measurable benefits in controlled tests, antilock brakes did not cut real-world accidents (p.155) because drivers kept the old pump-the-brakes reflex. (MAYA), p.162 — novelty wins only inside a recognizable category envelope for non-expert audiences.
- *Don't Make Me Think*, p.51 — a replacement must be self-evident with no learning curve, or add value worth the curve (p.47, 51). Search specifically must look like search, p.102 — no clever relabeling, no premature scope options.
- *About Face*, p.430 and "Consistency doesn't imply rigidity." (p.431) — diverge in the spirit, not the letter, of the established pattern.
**Objective test.** For any new/changed pattern: (a) does a platform convention or top-5-by-traffic competitor already use this pattern in this location — yes/no; (b) if no, a written rationale exists (not "we like it"); (c) a structural redesign of an existing product ships with an opt-in/preview/revert path for ≥1 release cycle. Any (a)+(b) double-no, or (c)-no on a structural change, fails. Pre-ship prediction test for model-violating behaviors: ask users to predict what the control will do BEFORE using it — most users predicting the OLD behavior = revert or add explicit onboarding/signifiers (UP p.155). (d) Where the platform supplies the menu, sheet, tab bar, header or navigator, the product uses the real one; rebuilding such chrome in script = flag unless a written rationale names what the native one cannot do. (e) A pattern carried to another platform is translated, never transplanted: a tab bar becomes a navigation bar, rail or drawer; an action sheet becomes a bottom sheet or dialog; an edge-swipe back becomes the predictive back of the target.
**✗ WRONG.** Settings search moved to a floating bottom-right icon with no rationale, shipped to 100% in one release; swipe-left silently remapped from delete to archive — trained users silently archive mail they meant to delete.
**✓ RIGHT.** Search stays in the top bar; the variant ships as an opt-in beta first; the remap either keeps the trained gesture or signposts the new mapping with a distinct color/icon during the gesture itself.
**Crop.** LU-01, UP-13, UP-24.
**Score (0–10).**
- **0** — ≥2 double-no pattern mismatches (no convention/competitor match, no rationale) AND a structural redesign shipped to 100% with no opt-in/preview/revert *(source: Laws of UX — Jakob's Law p.1,4 Snapchat case; About Face p.430)*.
- **2** — exactly 1 double-no pattern with no rationale; redesigns, if any, still shipped with no staged path *(DMMT p.51)*.
- **4** — no double-no patterns remain, but a structural redesign (if present) ships with no staged disclosure at all *(LU p.4-5 contrast case)*.
- **5 — THRESHOLD:** every new/changed pattern either matches a platform convention/top-5 competitor in that location, or carries a written specific rationale *(DMMT p.51; About Face p.430)*. A menu, sheet, tab bar or navigator that the platform supplies is the platform's own, or carries a written rationale *(source: expo/skills, vercel-labs/agent-skills, pbakaus/impeccable)*.
- **6** — + any structural redesign discloses the departure somewhere (release note, settings), even if only away from point of use *(LU p.5 YouTube case, partial)*.
- **7** — + structural redesigns ship with an opt-in/preview/revert path for ≥1 release cycle *(LU p.4-5, YouTube vs Snapchat)*.
- **8** — + trained-gesture/behavior remaps are signposted during the gesture itself (distinct color/icon/label) rather than only in a settings note *(UP — Mental Model p.155 mechanism)*.
- **9** — + core controls (search/cart/nav/home) render in fully canonical, recognizable form *(DMMT p.102)*.
- **10** — + a pre-ship prediction test on any model-violating behavior shows users correctly predicting the new behavior before use *(UP — ABS-brakes p.155; DMMT p.47,51)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — LU (Snapchat retention evidence) and UP (Mental Model) both rate high; DMMT rates conventions med (justified exceptions allowed), UP MAYA med — majority high, disagreement noted.

### AFFORD-2 — Clickable must look clickable; the affordance is honest both ways
**Rule.** Every interactive element carries a visible non-hover signal of interactivity (shape, fill, color, elevation), AND every element that looks interactive must actually respond — a false affordance is a broken contract in either direction.
**Grounding.**
- *Don't Make Me Think*, p.59 Mechanism: scanning users hunt for click cues, and hover cannot carry them — cursor-hover does not exist on touch screens, which have no cursor (p.59 fn.2).
- *About Face*, p.314 Underlying definition via Norman: affordance is what a thing visibly offers for use (p.312) — flattening trends remove the virtual cues and cost ease of use (p.313).
- *Universal Principles* (Mimicry), p.156 Mechanism: a mismatched mimic (a folder that doesn't contain, a checkbox that acts like a button) breaks the implication its own surface made (pp.156–157).
**Objective test.** Two-direction census: (a) list everything interactive — each carries ≥1 non-hover visual differentiator from inert text/decoration (border, fill, consistent link color+underline, button shape, elevation); a text action inside running text takes an underline `[derived]`; `elementFromPoint` at the visual target's centre returns the actual interactive control, not a decorative sibling. (b) List everything that LOOKS interactive (button/chip/pill/card styling, mimicked object icons) — each responds to click/tap and its behavior matches what the surface implies (a folder icon opens/contains); styled-but-inert or surface-mismatched elements are findings; the soft label of a state that COLOR-6 allows on a line to act on is a state mark, not control styling, as long as it does not take the look of the app's buttons (AFFORD-3) `[derived]`. Zero tolerance in either direction.
**✗ WRONG.** "View report" as plain body text identical to the paragraph around it; header status pills with borders and fills that invite clicks but do nothing; a folder icon that fires a flat "share" action.
**✓ RIGHT.** Actions carry the app's one clickable grammar (fill/border/link treatment); inert status renders as flat text, or on a line to act on as the soft label of its state; the folder icon opens its contents and a differently-shaped icon carries "share" — nothing lies in either direction.
**Crop.** KR-02, AF-12.
**Score (0–10).**
- **0** — ≥2 interactive elements with zero non-hover visual differentiator from inert text, AND ≥2 styled-but-inert (clickable-looking, does nothing) elements *(source: DMMT p.59; About Face p.314)*.
- **2** — exactly 1 miss in EITHER census (an interactive element with no differentiator, or a styled-but-inert element) *(DMMT p.59; About Face p.314)*.
- **4** — both censuses clean at the surface level, but ≥1 mimicry mismatch exists (icon whose surface implies a behavior it doesn't perform) *(UP — Mimicry p.156-157)*.
- **5 — THRESHOLD:** every interactive element carries ≥1 non-hover visual differentiator (border/fill/color+underline/shape/elevation) from inert text/decoration, AND zero styled-but-inert elements exist *(DMMT p.59; About Face p.314)*.
- **6** — + `elementFromPoint` at each visual target's centre returns the actual interactive control for all but ≤1 element (1 decorative-sibling hit tolerated) *(About Face p.312, actual-vs-perceived properties)*.
- **7** — + `elementFromPoint` hit-target integrity holds for every element, zero decorative-sibling hits *(About Face p.312)*.
- **8** — + every mimicked-object icon's behavior matches what its surface implies (folder opens/contains, trash deletes) *(UP — Mimicry p.156-157)*.
- **9** — + the differentiator used is consistent product-wide (one clickable grammar: e.g. always fill+border, never ad hoc per screen) *(About Face p.313, flattening-trend critique)*.
- **10** — + touch-only surfaces pass every check above without relying on any hover-only cue (fully non-hover-dependent affordance system) *(DMMT p.59 fn.2)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — DMMT #6 high ("one of the book's three central mechanisms"), AF #21 high (base discoverability gate); UP Mimicry med.

### AFFORD-3 — Element classes must be visually distinct
**Rule.** Buttons, headings, links, inputs, disabled items, and inert text must not share near-identical styling; each class differs from every other on ≥1 dimension.
**Grounding.**
- *Don't Make Me Think*, p.187 And on the flat-design tradeoff that produces the failure, p.188 Mechanism: the borders/bevels/fills ARE information — the book's "I'M A HEADING / I'M A BUTTON / I'M NOT" ambiguity demo (pp.186–188) shows heading, button, and plain text collapsing into one indistinguishable grey when the cues are stripped.
**Objective test.** Enumerate the control classes present on the screen (button / heading / link / input / disabled / plain text). For each pair of classes, verify ≥1 styling dimension (fill, border, shadow, color, weight, opacity, underline) differs; two classes visually identical at rest = stripped affordance, fail. Script proxy: compare computed style tuples {background, border, font-weight, text-decoration, opacity} across class exemplars — identical tuples across different classes = flag. A disabled control sits at about 50 percent of its strength `[derived]` and never looks as if it could be clicked; many disabled controls on one screen are a fault of the design = flag.
**✗ WRONG.** Buttons, section headings, and disabled controls all render as plain grey text after a flat redesign — no border, fill, or weight difference among three different classes.
**✓ RIGHT.** Buttons filled+rounded; headings bold+larger; disabled at reduced opacity — three classes, three distinct treatments, distinguishable at a glance.
**Crop.** KR-03.
**Score (0–10).**
- **0** — ≥2 pairs of control classes render with identical computed-style tuples {background, border, font-weight, text-decoration, opacity} — the "I'M A HEADING / I'M A BUTTON / I'M NOT" collapse *(source: DMMT p.186-188)*.
- **3** — exactly 1 pair identical *(DMMT p.187-188)*.
- **5 — THRESHOLD:** every pair of control classes present (button/heading/link/input/disabled/plain text) differs on ≥1 styling dimension *(DMMT p.187)*.
- **6** — every pair differs, but ≥1 pair only on a single dimension (thin margin of distinction) *(DMMT p.188)*.
- **8** — every class pair differs on ≥2 styling dimensions *(DMMT p.187-188)*.
- **9** — + few controls are disabled at once: a screen that holds many disabled controls is redesigned *([derived])*.
- **10** — + disabled controls are distinguishable from active ones at a glance in a grayscale screenshot (clear opacity/fill delta, no color dependency) *(DMMT p.188)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — DMMT #7 high ("directly gates whether clickability is even possible").

### AFFORD-4 — Every control has two duties: enable action AND show current state
**Rule.** A first-time viewer must read any control's CURRENT setting from its rendering alone — not just what clicking would do.
**Grounding.**
- *About Face*: state-switching controls must also show their current state (p.596) Mechanism: a control that only advertises its click-result forces trial interaction to discover state — the book extends the duty to "switches, checkboxes, radio groups, and any indicator" (p.596), with the standard iOS/Android switch (distinct on/off renderings, Fig. 21-9, p.598) as the passing form.
**Objective test.** Fresh screenshot of the control at rest, never interacted with: a reviewer must state its current value/status from that single frame. Failure = any control whose state is only learnable by operating it. Run per control class (toggles, checkboxes, segmented controls, mode buttons) across the screen; every miss is a finding.
**✗ WRONG.** A "Notifications" bell button with no on/off distinction — you tap to find out whether notifications were enabled.
**✓ RIGHT.** A switch with unambiguous states (filled + thumb-right = on; grey + thumb-left = off), instantly legible without interaction.
**Crop.** AF-02.
**Score (0–10).**
- **0** — ≥2 stateful controls whose current value is unreadable from a single at-rest screenshot (state only learnable by operating them) *(source: About Face p.596)*.
- **2** — exactly 1 such control *(About Face p.596)*.
- **4** — every control's state is readable at rest, but on ≥1 control the two states differ on only a subtle single channel (e.g. faint color shift, no position change) *(About Face p.598, Fig.21-9 contrast)*.
- **5 — THRESHOLD:** from a single at-rest screenshot, a fresh reviewer states the current value of every stateful control (toggle, checkbox, segmented control, mode button) *(About Face p.596)*.
- **7** — + every control's states differ on ≥2 visual channels (e.g. fill color + thumb position, matching the standard iOS/Android switch) *(About Face p.598)*.
- **8** — + in a region with ≥3 sibling stateful controls, mixed states are individually readable only by comparing rows *(About Face p.596, "any indicator")*.
- **10** — + in a region with ≥3 sibling stateful controls, mixed states are individually readable without row-to-row comparison (or fewer than 3 siblings exist) *(About Face p.596)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — AF #25 high (universal control-legibility gate).

### AFFORD-5 — State-switching toggles are ambiguous; pliancy feedback is mandatory
**Rule.** A single control flipping between opposite meanings (play/pause-style) reads as either current-state or click-result — two reasonable, contradictory readings; avoid the idiom or pair it with an independent state confirmation. Every imperative control shows visible idle/hover/pressed/active changes.
**Grounding.**
- *About Face* (state-switching), pp.595–596 Mechanism: the real-estate saving "comes at the cost of considerable user confusion" — a music player passes only because audibly-playing audio independently confirms state.
- *About Face* (pliancy), p.591 And the governing principle, p.315 — pliancy (visible pressability) is part of the button's affordance contract.
**Objective test.** (a) Single-icon toggles: an INDEPENDENT, always-visible confirmation of current state exists elsewhere (audible playback, a "Paused/Playing" status label, an advancing progress bar) — the icon as the ONLY state signal, showing the action-to-take, fails. (b) Pliancy: verify ≥3 distinguishable visual states (idle, hover/focus, pressed/active) per imperative control; automated check: programmatically trigger `:hover` and `:active`/`:focus` pseudo-states and diff screenshots against idle — any control with zero pixel difference across states fails.
**✗ WRONG.** A muted video's lone triangle icon (paused, or silently playing with a stuck icon?); a `<div>`-button with identical CSS across idle/hover/active that gives no confirmation the click registered.
**✓ RIGHT.** Icon plus an always-visible "Paused/Playing" label or advancing progress bar; the button darkens ~10% on hover and darkens one step further on press, confirming before any network response.
**Crop.** AF-03.
**Score (0–10).**
- **0** — any control with zero pixel delta across idle/hover/active states (no pliancy at all) *(source: About Face p.591)*.
- **2** — controls show only 2 distinguishable states (hover-only or active-only), no zero-delta controls *(About Face p.591)*.
- **4** — every imperative control shows ≥3 distinguishable states (idle/hover/pressed), but feedback is response-gated (renders only after the server responds) on some controls *(About Face p.591, p.315)*.
- **5 — THRESHOLD:** every imperative control shows ≥3 distinguishable states (idle, hover/focus, pressed/active) via programmatic pseudo-state diffing *(About Face p.591, p.315)*.
- **6** — + a single-icon state-switching toggle, if present, is paired with an independent state signal, even if tiny/low-contrast/intermittent *(About Face p.595-596)*.
- **7** — + pressed/active feedback renders synchronously (CSS state, before any network response) on every control *(About Face p.315, "rich visual feedback")*.
- **8** — + any single-icon state-switching toggle is paired with an always-visible, clearly legible independent state signal (audible playback, "Paused/Playing" label, advancing progress bar) — or no such toggle idiom is used at all *(About Face p.595-596)*.
- **10** — + one consistent feedback grammar (the same one step on hover and one step further on press) holds across all imperative controls *(About Face p.315)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — AF #22 pliancy high ("did that do something?" is a universal failure mode); AF #24 state-switching med-high (conditional on the idiom being present) — majority high, noted.

### AFFORD-6 — Targets: sized, separated, placed where the flow ends
**Rule.** Exceed the ~44px floor on the HIT AREA of a touch surface; with a pointer on a desktop the hit area of a dense control may be 32px, and no target is ever under 24px `[derived]`; separate adjacent interactive elements (≥8px; opposite-intent pairs ≥16px or a distinct zone); place terminal actions adjacent to the last input, in the reachable band on mobile; pin global controls to screen edges.
**Grounding.**
- *Laws of UX* (Fitts's Law), p.15 Size: the published minimums (Apple 44×44pt, Material 48×48dp, WCAG 44×44 CSS px, Table 2-1, p.18) are floors (p.18); undersized targets damage felt usability even at zero errors, p.18.
- Spacing: fingertips run 16–20mm (MIT Touch Lab, p.19), so Google's guidance is quoted, p.19 — LinkedIn's cramped accept/deny pair is the book's failure case (p.21).
- Placement: submit buttons belong close to the last form input (p.21); on mobile, the centre of the phone screen is where touch is most accurate (p.19). Edges, p.23 — reserve edges/corners for frequent global controls (p.24).
- Pointer reading `[derived]`: the published minimums above are TOUCH sizes, set by the width of a fingertip; a mouse pointer acquires a smaller target, so a dense desktop tool may hold 32px controls. 24 by 24 CSS px is the floor of any target (WCAG 2.2, success criterion 2.5.8).
**Objective test.** Scripted: `getBoundingClientRect()` width AND height ≥44 CSS px for every `<button>`/`role="button"`/`<a>`/`input[type=checkbox]` hit area (either axis failing = fail, even with a small glyph — pad the hit area). That is the touch reading. Pointer reading `[derived]`: on a desktop surface used with a mouse, a dense control (an icon button, a row action) passes at ≥32 CSS px on both axes; under 24 CSS px fails on every surface. Gap between bounding boxes of adjacent interactive elements ≥8px; a destructive/irreversible action opposite a benign one requires ≥16px gap OR a visually/positionally distinct grouping (different row, different color zone). Submit within one field-height of the last input with no unrelated content between; one-hand primary actions in the lower ⅔ of the mobile viewport, never the top corner opposite the holding hand; global/frequent desktop controls flush to an edge (computed margin = 0 on ≥1 side), not floating with margin all round.
**✗ WRONG.** Mobile checkout's Submit pinned in the top app bar, 600px from the last field; a 20×20px delete icon whose glyph IS the tap target; accept/deny circles 4px apart in identical styling; a global "new" action floating 40px from every edge.
**✓ RIGHT.** Submit directly below the last field and sticky at the viewport bottom; the icon inside a 44×44 invisible hit area on touch (32×32 in a dense desktop table); accept filled-primary and deny ghost-styled on the opposite side with ≥8dp between; the action in an edge-flush bar you can throw the cursor at.
**Crop.** LU-11, LU-12, LU-03.
**Score (0–10).**
- **0** — any primary or frequent action's hit area is <44 CSS px on either axis on touch (<32 CSS px with a pointer on a desktop), OR any target is under 24 CSS px, OR any adjacent interactive pair sits <8px apart *(source: Laws of UX — Fitts's Law, Table 2-1 p.18; Google 8dp spacing p.19)*.
- **2** — all hit areas meet their floor (44px on touch, 32px with a pointer on a desktop), and all adjacent gaps ≥8px, but a destructive/benign opposite pair sits at bare 8px in identical styling *(LU p.19,21, LinkedIn case)*.
- **4** — 1–2 non-primary/non-frequent targets under their floor remain (none primary, none under 24px), general spacing clean *(LU p.18)*.
- **5 — THRESHOLD:** every `<button>`/`role="button"`/`<a>`/checkbox hit area is ≥44×44 CSS px on a touch surface, or ≥32×32 CSS px with a pointer on a desktop (padding counts, glyph alone doesn't), none under 24, AND all adjacent interactive bounding boxes are ≥8px apart *(LU p.18-19)*.
- **6** — + destructive/irreversible-vs-benign opposite pairs get ≥16px gap OR a visually/positionally distinct grouping *(LU p.19,21)*.
- **7** — + terminal action (submit/primary CTA) sits on the same screen as the last input, though requiring scroll or with intervening content *(LU p.21)*.
- **8** — + terminal action sits within one field-height of the last input with no unrelated content between; on mobile, in the lower ⅔ of the viewport *(LU p.19,21)*.
- **9** — + desktop global/frequent controls are flush to a screen edge (computed margin 0 on ≥1 side), except the single most frequent action which floats *(LU p.23-24)*. Touch-only surface = this rung by default (LU scopes edges to pointer UIs).
- **10** — + every desktop global/frequent control, without exception, is edge-flush *(LU p.23-24)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — LU rates size and spacing high (felt-usability damage even at zero errors; opposite-intent mis-taps); placement med, edges low-med — the load-bearing majority is high, noted.

### AFFORD-7 — Mapping: position and behavior reveal effect
**Rule.** A control's placement/direction should make its effect inferable without labels — layout mirrors layout, direction mirrors direction, color carries learned meaning; one control driving many unrelated effects needs a visible mode indicator or a split.
**Grounding.**
- *Universal Principles*, p.152 On overloading, p.152 Mechanism: the book literally scores its stove-knob layouts (p.153) by spatial correspondence — poor (one row for a 2×2 grid), improved (knobs grouped with burners), good (knobs laid out like the burners).
**Objective test.** Place the control layout and the effect layout side by side: a straight line/rotation should map one onto the other without a 90°+ twist or an axis substitution. Unlabeled controls whose target cannot be guessed from position alone = fail. Any single control with >1 unrelated effect requires a visible mode indicator or gets split into per-effect controls.
**✗ WRONG.** Four knobs in a horizontal row controlling a 2×2 burner grid — which knob drives which burner is trial and error.
**✓ RIGHT.** Knobs arranged in the same 2×2 spatial layout as their burners — front-left knob under front-left burner.
**Crop.** UP-05.
**Score (0–10).**
- **0** — no spatial relationship between control layout and effect layout (e.g. a row of knobs for a 2×2 burner grid) AND ≥2 unlabeled controls require trial and error *(source: UP — Mapping p.152-153)*.
- **2** — controls grouped near their effects but not in matching spatial arrangement (UP's "improved" middle case) *(UP p.153)*.
- **4** — spatial layout correspondence achieved (straight translation/rotation, no 90°+ twist, no axis substitution), but ≥1 overloaded control exists with no mode indicator *(UP p.152)*.
- **5 — THRESHOLD:** placing the control layout beside the effect layout, a straight translation/rotation maps one onto the other with no 90°+ twist and no axis substitution *(UP p.152-153, "good" stove case)*.
- **7** — + every unlabeled control's target is inferable from position/direction alone, save ≤1 exception *(UP p.152)*.
- **8** — + every unlabeled control's target is inferable from position/direction alone with zero exceptions *(UP p.152)*.
- **9** — + any control driving >1 unrelated effect carries a visible mode indicator, though displaced from the control itself *(UP p.152)*.
- **10** — + no single control drives >1 unrelated effect, or any that does carries its mode indicator directly on/at the control *(UP p.152, "avoid a single control for multiple functions")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — UP Mapping high.

### AFFORD-8 — Links navigate, buttons act
**Rule.** A text link only navigates; a mutation/send/delete/purchase is only triggered by a button-styled control — and never weaponize the size/weight disparity to steer users away from their intended choice.
**Grounding.**
- *About Face*: "Use links for navigation and buttons for action." (p.593) Mechanism, p.593 On the manipulative variant — a big default button beside a small hyperlink for the disfavored choice, p.593
**Objective test.** Programmatically enumerate every `<a>`/link-styled element in a flow and inspect its handler: any firing a POST/mutation/delete/send rather than GET-style navigation = fail. Enumerate every button-styled element: any purely changing route with no side effect = should be a link. Choice pairs where one option is a large filled button and the rival a low-contrast text link, with no consequence asymmetry justifying the disparity = dark-pattern flag.
**✗ WRONG.** "Keep my plan" as a big blue button, "Cancel anyway" as a faint text link beside it — the disparity engineered to discourage the user's actual intent.
**✓ RIGHT.** Both choices as equally-weighted buttons ("Keep my plan" / "Cancel my plan"); only true navigation ("Learn about plans") styled as a link.
**Crop.** none.
**Score (0–10).**
- **0** — ≥2 link-styled elements fire a POST/mutation/delete/send, OR a large filled button sits beside a low-contrast text link for the user's likely intent (dark-pattern shape) *(source: About Face p.593)*.
- **2** — exactly 1 link-styled element fires a mutation, or a disparity exists but the disfavored option is still a clearly visible button *(About Face p.593)*.
- **4** — no link fires a mutation, but ≥1 button-styled element purely changes route with no side effect *(About Face p.593)*.
- **5 — THRESHOLD:** zero link-styled elements fire a mutation (POST/delete/send), and every choice pair of comparable consequence gets comparable visual weight *(About Face p.593)*.
- **7** — + zero button-styled elements purely change route with no side effect *(About Face p.593)*.
- **8** — + a single link treatment and a single button grammar hold product-wide, even if occasionally mixed non-manipulatively *(About Face p.593)*.
- **10** — + one consistent link/button grammar holds with no exceptions anywhere in the product *(About Face p.593)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — AF #23 high (dark-pattern risk and user trust).

### AFFORD-9 — Label actions specifically and minimally
**Rule.** Beyond a handful of universal glyphs, icon-only actions fail; and where the pending operation is knowable, the label states it ("Undo Typing", "Add [person] to Contacts") — specific, yet MINIMAL: verbose multi-clause labels are their own noise. A committing button reads as a verb and its object ("Save invoice", "Delete 3 files") `[derived]`; a label that says nothing about its act ("OK", "Submit", "Confirm", "Yes", "No", "Learn more", "Click here", "Read more", "Discover", "Explore", a bare "More") sends the reader back to the question to learn what the button does. A "More" menu that holds the overflow of named actions stays. A keyboard shortcut shown on screen is drawn as a keycap.
**Grounding.**
- *Laws of UX*, p.49 — the heart/star glyphs alone span favorite/like/bookmark/rate/featured; once an interface is abstracted this far, it no longer shows which actions are available (p.48). Label anything beyond home/search/back/close/menu (p.49).
- Counted blind `[derived]`: 2 of 5 dashboards picked by one demanding person, against 0 of 40 others. The main button names its object or its moment ("Send at nine", "Hold North Shore").
- *Designing Interfaces* (Smart Menu Items), p.402 On undo specifically, dynamic labels are critical here, since they say what will happen (p.421) — users have no mental model of the undo stack.
- *Don't Make Me Think*, p.77 — the minimality bound: extra label words are scanning noise.
- Outside sources for the added barred labels and the keycap drawing: taste-skill and unslop (credit: Damir Sokolovsky, unslop, CC BY 4.0).
**Objective test.** Icon-only controls outside the universal 5-set {home, search, back, close, menu}: visible text label or a discoverable tooltip required — an invisible `aria-label` alone fails sighted discovery. Context-dependent verbs (undo/delete/redo/apply/add): the label names the specific object/operation where knowable ("Undo Typing", not "Undo"); bulk operations name their scope. Word budget: a label restating context the surface already gives (multi-clause) = trim to verb+object. `[derived]` Committing buttons and dialog buttons: cover the dialog's text; each button still says what it does. "OK", "Submit", "Confirm", "Yes", "No", "Learn more" or "Click here" on a committing control = flag (the standard word of a standard function stays: "Search", COPY-4). "Read more", "Discover", "Explore" or a bare "More" on a committing control or on a link to content = flag. A "More" menu that holds overflow actions stays. A committing button reads as a verb and its object in 1 to 5 words. A shortcut shown on screen is a keycap: a radius of 4 to 6px, mono text, a hairline border and muted ink. A shortcut drawn as a pill = flag.
**✗ WRONG.** Eight unlabeled toolbar glyphs (share, duplicate, archive, flag, pin, mute, export, more); a bare "Undo" over a 17-record bulk change; "Remove this item from this photograph" as a button inside the item's own popover; a delete dialog that offers "Yes" and "No". "Discover more" on a pricing card; "⌘K" drawn as a pill.
**✓ RIGHT.** Labeled icons or a labeled "More" menu; "Undo Bulk Tag (17)"; "Remove"; the delete dialog offers "Delete file" and "Keep file". "Compare plans" on the pricing card; ⌘ and K as two keycaps.
**Crop.** LU-06, DI-15.
**Score (0–10).**
- **0** — ≥3 icon-only controls beyond {home, search, back, close, menu} have no visible label/tooltip *(source: Laws of UX p.48-49)*.
- **2** — 1–2 unlabeled non-universal icons remain *(LU p.49)*.
- **4** — all icons beyond the universal 5-set are labeled, but bare generic verbs are used on destructive/bulk/ambiguous targets (e.g. bare "Undo" over a bulk change) *(Designing Interfaces p.421)*.
- **5 — THRESHOLD:** every icon-only control beyond {home, search, back, close, menu} has a visible text label or a discoverable tooltip (invisible `aria-label` alone fails) *(LU p.48-49)*.
- **7** — + context-dependent verbs (undo/delete/redo/apply/add) name their operation, though scope/target is sometimes omitted where knowable *(DI p.402,421)*; no committing button carries a label that says nothing about its act ("OK", "Submit", "Yes") *([derived])*.
- **8** — + context-dependent verbs name their specific object/operation where knowable, and bulk operations name their scope ("Undo Bulk Tag (17)") *(DI p.402,421)*.
- **9** — + labels hold this specificity without restating context the surface already gives, save 1–2 multi-clause exceptions *(DMMT p.77)*.
- **10** — + no label restates context the surface already gives; every label is a minimal verb+object *(DMMT p.77, "get rid of half the words")*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — LU #10 high (unlabeled icons silently block completion), DMMT word-economy high; DI Smart Menu Items med — majority high, noted. (The DMMT-minimality vs DI-specificity pull is resolved by the verb+object bound, not a scoring conflict.)

### AFFORD-10 — Action pyramid: exactly one primary, subordinate everything else
**Rule.** Every screen/dialog/popover with multiple actions gets exactly ONE visually dominant primary (solid, high-contrast, at the end of eye travel); secondaries render as outline/lower-contrast, tertiaries as links. Style by pyramid position, not semantic drama — destructive ≠ big-red-bold unless it IS the surface's primary act (usually only its confirmation step); safe/reversible actions take the easy slot, irreversible ones deliberately less grabbable. One button look holds across the app `[derived]`: two button styles (the solid primary and one secondary) plus plain links make the three tiers; button heights come from one short scale (32, 40, 48px); a view with more than 3 secondary actions moves the rest behind a menu; no gradient and no shadow on a button of an app screen (CRAFT-5).
**Grounding.**
- *Refactoring UI*, p.60 On destructive styling, p.62
- *Designing Interfaces* (Prominent Done Button), p.396; place it where the eye's path ends (p.396). The graded airline comparison diagnoses the twin-button failure: Southwest gives two buttons the same design, so attention splits (p.399), vs. JetBlue's single high-contrast, generously-spaced CTA rated most effective.
**Objective test.** Count solid high-contrast fills per view: exactly 1 = pass; 0 (no clear CTA) or ≥2 of equal weight (split attention) = fail. The primary shares no accent+size tuple with any other control on the surface. Destructive actions off the primary path render secondary/tertiary; the solid red treatment appears only in the confirmation step where deletion IS primary. CTA position = end of the natural reading path, after the content that motivates it. `[derived]` Across the app: count the distinct button looks, links apart: more than two = fail; button heights outside one scale (32, 40, 48px) = flag; more than 3 secondary actions visible in one view = move the rest behind a menu; a shadow on a button of an app screen = flag, and a gradient on it is judged by CRAFT-5, which fails it.
**✗ WRONG.** "Delete Listing" (solid red) + "Edit" (solid blue) + "Publish" (solid green) on one card, three equally bold buttons competing; "Apply Promo" and "Place Order" twin-orange side by side; five outlined buttons in a row beside the primary, in two heights.
**✓ RIGHT.** Publish solid; Edit outlined; Delete a quiet link — whose confirm modal then makes "Delete" the solid red primary, exactly where it has become the primary act. A record page: the primary at 40px, two secondary actions beside it, the other three behind a "More" menu.
**Crop.** RU-02, DI-03, LU-08.
**Score (0–10).**
- **0** — ≥2 solid high-contrast fills of equal weight per view/dialog (split attention, twin-button failure), e.g. solid red beside the solid primary *(source: Refactoring UI p.60,62; Designing Interfaces p.399)*.
- **2** — 0 solid high-contrast fills present anywhere (no clear CTA) *(RU p.60)*.
- **4** — exactly 1 solid primary exists, but destructive actions off the primary path are still toned down only to outline (equal-weight, not tertiary) *(RU p.62)*.
- **5 — THRESHOLD:** exactly 1 solid high-contrast fill exists per view/dialog/popover *(RU p.60)*.
- **6** — + only 2 tiers exist (everything non-primary gets one same secondary treatment, no tertiary link tier) *(RU p.60)*.
- **7** — + three distinct tiers present (solid primary, outline secondary, link tertiary), primary shares its accent+size tuple with nothing else *(RU p.60)*; one primary look and one secondary look across the app, heights from one scale *([derived])*.
- **8** — + destructive actions off the primary path render secondary/tertiary, and solid-red appears only in the confirmation step where deletion IS primary *(RU p.62)*; no view shows more than 3 secondary actions outside a menu *([derived])*.
- **9** — + the primary CTA sits at the end of the natural reading path, though it may compete mid-page with unread content *(DI p.396,399)*.
- **10** — + the primary CTA sits after the content that motivates it, at the true end of eye travel through the layout *(DI p.396, JetBlue case)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — RU #7 high (error rate + task clarity) and DI #19 high (completion confidence on every committing screen); unanimous.

### AFFORD-11 — No redundant actions; leverage ambient idioms
**Rule.** Two controls doing overlapping jobs signal an undecided design; when a lighter idiom already provides an action (click-out/Esc dismisses a modeless surface, a selection implies scope), an explicit duplicate button is clutter.
**Grounding.**
- *About Face* (leverage), p.424 — leverage reduces surface area without reducing function, the chapter's definition of visual efficiency. And per modeless-surface convention, p.629 — modeless surfaces close via their own close idiom, never a duplicate button.
- *Designing Interfaces*: duplicate same-weight actions split attention (p.399)
- *Universal Principles*: "Excess is noise." (p.224) — every unnecessary element steals attention from relevant ones.
**Objective test.** Per surface, list actions and their effects: any two with indistinguishable outcomes = one goes. Any explicit button duplicating an ambient dismissal/commit idiom already active on that surface (a light-dismiss popover carrying a "Close" button; an instant-apply control paired with an "Apply" button) = remove. Candidate merge check per AF p.424: two single-purpose controls occupying adjacent semantic territory (identity + configuration of the SAME object), mergeable without first-time ambiguity = a leverage opportunity finding.
**✗ WRONG.** A light-dismiss popover carrying a full-width "Close" button beside its one real action; an instant-apply slider with a dead "Apply" button.
**✓ RIGHT.** The popover holds only the real action; click-out/Esc closes it, as everywhere else in the product.
**Crop.** RU-02 (pyramid framing).
**Score (0–10).**
- **0** — ≥2 pairs of controls with indistinguishable outcomes on the same surface *(source: About Face p.424; Universal Principles — Signal-to-Noise p.224)*.
- **2** — exactly 1 duplicate-outcome pair *(UP p.224)*.
- **4** — no duplicate-outcome pairs, but ≥2 explicit buttons duplicate an ambient dismissal/commit idiom already active on the surface (e.g. a light-dismiss popover with a full "Close" button) *(About Face p.629)*.
- **5 — THRESHOLD:** per surface, no two controls have indistinguishable outcomes *(UP p.224)*.
- **7** — + at most 1 explicit button duplicates an ambient idiom (click-out/Esc dismissal, instant-apply control) *(About Face p.629)*.
- **8** — + zero explicit buttons duplicate an ambient idiom already active on the surface *(About Face p.629)*.
- **9** — + at most 1 un-merged pair of single-purpose controls occupying adjacent semantic territory (identity + configuration of the same object) remains, where merging is possible without first-time ambiguity *(About Face p.424, leverage)*.
- **10** — + no such un-merged leverage opportunity remains anywhere on the surface *(About Face p.424)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — genuine cross-book disagreement: About Face rates leverage low-med while Universal Principles' "Excess is noise" (Signal-to-Noise) is high; the majority-of-scope resolution weights duplicates as real defects (C1/C2 = 7 pts) and un-taken leverage lighter (C3 = 3 pts), landing the principle at med.

### AFFORD-12 — View and edit are distinct modes with distinct surfaces [derived]
**Rule.** A reading surface shows the clean composed view (identity · description · key values) with zero mutation chrome at rest; editing affordances are earned by an explicit gesture (an Edit action, a context menu, inline click-to-edit per convention). Permanent edit controls on every viewable item are simultaneously excise (DENS-7) and a clarity failure (is this a document or a form?).
**Grounding.** Derived; each contributing book supplies one pole of the synthesis:
- *About Face* (frequent edits stay inline, rare chrome is excise): "Put primary interactions in the primary window." (p.625) — the inline-rename case (Omnigraffle, p.339) makes frequent edits one gesture in place, not a dialog; while excise doctrine bans permanent chrome serving rare paths, p.272
- *Designing Interfaces* (Moo.com, progressive disclosure into edit), p.224 — editing controls materialize only on the explicit gesture into the editable region.
- *Don't Make Me Think* (the mixed state is a comprehension tax): a screen must be "self-evident. Obvious. Self-explanatory." (p.29) — an object permanently wearing mutation chrome makes the viewer ask "is this a document or a form?", exactly the thought-balloon question mark Krug bans.
- Convergence: all three arrive at the same shape — the rest state is a clean readable document, the edit state is entered deliberately and exited back to the clean view; neither permanent chrome nor undiscoverable editing survives any of the three doctrines.
**Objective test.** Rest render of an object: mutation controls visible = flag (unless editing IS the surface's primary task). An explicit, discoverable route into edit exists (double meaning: no permanent chrome, AND no undiscoverable editing — DENS-8): click-into-region, Edit action, or context menu per platform convention. Post-edit, the object returns to the clean composed view. Frequency check (AF p.625): a task performed more than ~once per session must not require a modal round-trip.
**✗ WRONG.** Every item on a review canvas permanently wearing remove/update/move buttons; or the inverse — a display page with no route into editing at all, forcing a support ticket to fix a typo.
**✓ RIGHT.** Items render as clean documents; the context menu (or an Edit affordance on selection, or click-into-the-editable-region) opens mutation; done, the document view returns.
**Crop.** AF-10, DI-09.
**Score (0–10).**
- **0** — items permanently wear full edit chrome (remove/update/move on each) AND no route into editing exists anywhere (display-only, a typo needs a support ticket) *(source [derived]: About Face p.272 excise; DMMT p.29 self-evidence — convergence of both poles failing)*.
- **2** — one control class leaks onto rest state (e.g. a delete icon on every row), no discoverable edit route beyond that *(About Face p.272, excise)*.
- **4** — zero mutation controls at rest, but the route into edit is unconventional/hidden (undiscoverable without trial) *(DI p.224, progressive disclosure)*.
- **5 — THRESHOLD:** every viewable object renders at rest with zero mutation controls visible (unless editing IS the surface's primary task), and every editable object has an explicit conventional route in (Edit action, click-into-region, or context menu) *(About Face p.272,625; DI p.224)*.
- **7** — + tasks performed more than ~once per session require a modal, but it is single-field/prefilled rather than multi-step *(About Face p.625, frequency)*.
- **8** — + tasks performed more than ~once per session are editable in ≤1 gesture in place, no modal round-trip *(About Face p.625)*.
- **9** — + after committing/cancelling an edit, the object returns to the clean composed view, though minor lingering chrome may briefly persist *(DMMT p.29)*.
- **10** — + the object returns cleanly to the composed view with zero lingering edit chrome, on every edit *(DMMT p.29; DI p.224)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — [derived] no direct expert line; adjacent scored entries: AF #28 primary-window high, AF #17 excise high, DMMT #1 self-evidence high; DI progressive disclosure med — majority high.

### AFFORD-13 — Contextual actions live in contextual menus [derived]
**Rule.** Object-scoped actions (move/edit/remove/add-here) belong in an on-demand, object-anchored menu (right-click / long-press / kebab) following the platform's learned convention — not splattered on the object at rest, not buried in a distant toolbar. The menu itself obeys the pyramid and grouping (destructive separated), and touch surfaces get a visible-at-rest equivalent.
**Grounding.** Derived; component quotes:
- *About Face* (the object is its own action anchor): leverage (p.424) — applied at the file-row example: the row's own icon communicates content AND is the target for right-click/long-press actions, one element, two jobs.
- *Don't Make Me Think* (the touch equivalence bound): "No cursor = no hover = no clue." (p.187) — every hover/right-click behavior needs a visible-at-rest touch replacement (always-visible icons or a persistent "⋮" menu), never silently dropped.
- *Designing Interfaces* (rank inside the menu), p.432 — the frequent/important actions stay visible or first, the long tail subordinates into the menu's lower groups.
- Convergence: an object-anchored on-demand menu is the one idiom that satisfies all three at once — zero rest-state chrome (excise-free), actions discoverable exactly where the object is (leverage + trained convention per AFFORD-1's desktop right-click expectation), and a touch-visible fallback.
**Objective test.** Desktop data-object UIs: right-click on an object yields its action menu (or a kebab is visibly anchored to it); per-object actions rendered at rest = DENS-7/AFFORD-12 flag. The menu groups related actions and separates destructive ones (a divider or terminal position — never "Delete" adjacent to "Rename" in one undifferentiated dump). On touch viewports, audit every hover/right-click behavior: each has a persistent "⋮"/always-visible equivalent, zero hover-only actions.
**✗ WRONG.** No context-menu model anywhere in a desktop record-management app — actions only via inline buttons on every row; or a context menu that is one unordered dump ending in "Delete" directly beside "Rename".
**✓ RIGHT.** Right-click (or kebab) on any object opens a grouped menu — edit/move first, destructive isolated at the bottom behind a divider; touch gets the always-visible kebab.
**Crop.** none (convention synthesis).
**Score (0–10).**
- **0** — no context-menu model anywhere in a desktop data-object UI (actions only via inline per-row buttons or a distant toolbar) AND hover/right-click-only actions are silently dropped on touch *(source [derived]: About Face p.424 leverage; DMMT p.187 "no cursor = no clue")*.
- **2** — the menu exists for some object classes but not their siblings *(About Face p.424)*.
- **4** — a menu exists for every object class, but it is one unordered dump (no grouping, no destructive separation) *(DI p.432)*.
- **5 — THRESHOLD:** on a desktop data-object UI, right-click (or a visibly anchored kebab) on any object yields its action menu *(About Face p.424)*.
- **7** — + the menu groups related actions, but "Delete" sits directly adjacent to "Rename" with no separation *(DI p.432)*.
- **8** — + the menu groups related actions and isolates destructive ones behind a divider or terminal position *(DI p.432)*.
- **9** — + every hover/right-click behavior has a touch equivalent, but it is undiscoverable (bare long-press, no visible cue) *(DMMT p.187)*.
- **10** — + every hover/right-click behavior has a persistent, visible-at-rest touch equivalent ("⋮"/always-visible icons) *(DMMT p.187)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — [derived] no direct expert line; adjacent scored entries: DMMT #27 hover-compensation med, DI #26 smart-menu med, AF #3 leverage low-med — majority med.

### AFFORD-14 — Recognition over recall
**Rule.** Let users pick from visible/searchable sets rather than remember values, IDs, or syntax; a free-text field over a bounded value set is a recall trap.
**Grounding.**
- *Universal Principles* (Recognition Over Recall), p.200 The canonical case: command lines "required recall memory for hundreds of commands," while the GUI shows commands in menus the user can browse (p.200).
- *Universal Principles* (Performance Load), p.178 Mechanism, p.178
**Objective test.** For every input field, ask: are the valid values a bounded, enumerable set known to the system? If yes and the field renders as free text (forcing exact recall/retype where typos silently fail) = fail; render as searchable list/dropdown/type-ahead. Cognitive-load count: values the user must hold in memory across steps of a task — target: the system remembers/surfaces them (prior addresses, prior selections) instead of the user.
**✗ WRONG.** "Assign to" as a free-text username box — the agent must recall a teammate's exact handle; typos silently fail to match.
**✓ RIGHT.** A type-ahead dropdown of valid teammates — recognize in the list, never recall from memory.
**Crop.** UP-20.
**Score (0–10).**
- **0** — ≥2 free-text recall traps (fields with a bounded, system-known value set rendered as free text; typos silently fail) *(source: UP — Recognition Over Recall p.200)*.
- **2** — exactly 1 free-text recall trap *(UP p.200)*.
- **4** — all bounded-set fields render as recognition UIs, but at least one is a long unsearchable dropdown *(UP p.200)*.
- **5 — THRESHOLD:** every input field whose valid values are a bounded, system-known set renders as a searchable dropdown/autocomplete/type-ahead *(UP p.200)*.
- **7** — + matching is exact-prefix-only or slow/incomplete rather than forgiving *(UP p.200)*.
- **8** — + matching is fuzzy/type-ahead (mid-string, forgiving) with a browsable/complete list *(UP p.200)*.
- **9** — + values needed across steps of a task are partly remembered/surfaced by the system, though some still require blind re-entry of data the system holds *(UP — Performance Load p.178)*.
- **10** — + values needed across steps of a task are fully remembered/surfaced by the system (prefill, prior addresses, prior selections) — no cross-step recall burden anywhere *(UP p.178,200)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — UP rates both Recognition Over Recall and Performance Load high.

### AFFORD-15 — Escape hatch: always a visible way out
**Rule.** Every flow/overlay/wizard step keeps a clearly labeled exit to a known-safe place (cancel/back/home) above the fold; Home/reset stays exactly one click away from anywhere, always visible.
**Grounding.**
- *Designing Interfaces* (Escape Hatch / wayfinding, Ch.3), p.194 Mechanism: a deep or deep-linked state must expose a clickable ancestor chain — a nav element that doesn't answer "where am I / where can I go" is pure weight.
- *Don't Make Me Think*, p.101 Mechanism: the reset path is a standing safety guarantee, not a navigation feature — its value is the reassurance of its constant visibility.
**Objective test.** From the deepest reachable screen: clicks to a known-good home/reset state = exactly 1, via an always-visible control (logo-as-link or explicit Home item) — not scrolled off, not inside an overflow menu. Every multi-step or destructive flow shows a cancel/back control above the fold on every step. Screens at ≥3 levels of navigational depth (or reachable via search/deep-link) expose a wayfinding element resolving to a clickable ancestor chain; 0 such elements = fail (DI p.194–195).
**✗ WRONG.** A decorative non-clickable logo and no Home link — browser Back is the only escape; a wizard whose middle steps have no visible Cancel.
**✓ RIGHT.** The logo links Home on every page, always visible; every wizard step carries a visible Cancel; a deep settings page shows `Home / Settings / Notifications / Email` as clickable links.
**Crop.** DI-13.
**Score (0–10).**
- **0** — no functional Home path (decorative logo, browser Back only) AND ≥2 flow steps have no visible cancel/back control *(source: DMMT p.101; Designing Interfaces p.194)*.
- **2** — a Home path exists but takes >1 click or the control is intermittently hidden, or exactly 1 flow step is missing its exit *(DMMT p.101)*.
- **4** — Home is exactly 1 click away via an always-visible control, and every flow step has a cancel/back control, but no wayfinding element exists at navigation depth ≥3 *(DI p.194-195)*.
- **5 — THRESHOLD:** from the deepest reachable screen, a known-good home/reset state is exactly 1 click away via an always-visible control (logo-as-link or explicit Home), AND every multi-step or destructive flow shows a clearly labeled cancel/back control above the fold on every step *(DMMT p.101)*.
- **7** — + screens at ≥3 navigation levels (or reachable via search/deep-link) show a static ancestor-chain text path, but ancestors aren't clickable *(DI p.194)*.
- **8** — + screens at ≥3 navigation levels expose a wayfinding element resolving to a fully clickable ancestor chain (or no screen reaches that depth) *(DI p.194-195)*.
- **9** — + exit controls are occasionally scrolled off before a sticky header engages, or buried on some screens, but never fully hidden *(DMMT p.101)*.
- **10** — + exit controls never scroll off-screen and never live inside an overflow menu, anywhere in the product *(DMMT p.101)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — genuine cross-book disagreement: DMMT #13 high ("hard, binary, easily-verified safety net", universal) vs DI #1 med (breadcrumbs conditional on depth ≥3). Resolved: the depth-conditional criterion self-neutralizes on shallow surfaces (C3); the universal exit guarantee dominates the rule's scope → high, disagreement noted.

### AFFORD-16 — Direct manipulation follows the finger
**Rule.** A dragged element tracks the pointer one to one and settles by its release speed. It never fights the page or a second finger, and every gesture also works by click and keyboard.
**Grounding.** Outside sources, no book: Emil Kowalski's interface skills (drag, flick, spring and hold), impeccable, and Vercel's interface guidelines (touch action and cancel paths).
**Objective test.** (1) Drag slowly: the element never trails the pointer. (2) A flick faster than about 0.11px per ms dismisses a short drag. (3) Past an edge the element follows at about one fifth of the pointer's travel. (4) Release settles with a spring seeded by the release speed; two flicks land differently. (5) The backdrop of a dragged sheet follows its position. (6) A second finger is ignored; cancel, lost capture, release outside and window blur all end the drag cleanly. (7) A custom gesture declares its axis (`touch-action`). (8) A tap cancels when dragged off; a drag picks its direction after about 10px. (9) A hold-to-confirm fills linearly in about 2s and snaps back in about 200ms. (10) A snap target comes from the projected rest point. (11) A drag selects no text, and the content stays selectable at rest. (12) Every gesture also works by click and keyboard (DENS-8). (13) A gesture handler, and the touch-action that goes with it, applies to the surface that needs it and never to the page. A swipe along the scroll axis across a custom control scrolls the page and does not drive the control. A custom horizontal swipe over main content, which collides with system gestures = flag.
**✗ WRONG.** A sheet that lags the finger and jumps when a second finger lands.
**✓ RIGHT.** The sheet tracks the finger and flicks away on a short fast swipe.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the dragged element trails the pointer, or a gesture is the only way to do its action.
- **5 — THRESHOLD:** the element tracks the pointer one to one. A second finger and every cancel path end the drag cleanly. Every gesture also works by click and keyboard. Its gesture handler stands on its own surface only, and a swipe along the page's scroll axis scrolls the page *(source: jakubkrehel/skills, nextlevelbuilder/ui-ux-pro-max-skill, pbakaus/impeccable)*.
- **10 — ✓** every item of the test holds on every gesture of the product. A flick settles by its release speed, and a snap lands on the projected rest point.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): outside sources only (Emil Kowalski, impeccable, Vercel); no book weight line.

### AFFORD-17 — Shortcuts stay out of the way
**Rule.** A shortcut of one key does nothing while a person types, and it can be switched off. Each shortcut stands beside its command, in the signs of the keyboard of that person.
**Grounding.** Outside sources, no book:
- emilkowalski/skills (MIT): a single key is ignored while a field has the cursor or another key is held.
- addyosmani/web-quality-skills (MIT): a shortcut of one key can be switched off or changed.
- vercel-labs/web-interface-guidelines (MIT): shortcuts work on other key layouts and show the signs of the platform.
- Mechanism: a person who writes "archive" must not archive anything, and voice control types whole words at once.
**Objective test.** Put the cursor into each text field and press every shortcut key: only letters appear. Find the switch that turns them off. Each shortcut is shown in the menu line or in the note of its control. Press each one once: an act that cannot be undone still asks first (ERR-5).
**✗ WRONG.** The letter "e" archives a mail while the person writes the answer.
**✓ RIGHT.** The same key works on the list, stays silent in the answer, and stands beside "Archive" in the menu.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a key typed into a field starts an act `[derived]`.
- **5 — THRESHOLD:** no shortcut fires while a person types, and each one is shown beside its command `[derived]`.
- **10 — ✓** one key opens the list of all shortcuts, and a person may change them `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): for tools that people use all day.
