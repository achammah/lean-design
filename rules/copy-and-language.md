# Copy & Language

Words on the interface. Pillars: 2, 3.

---

### COPY-1 — Omit needless words; instructions must die
**Rule.** Cut instructional text, welcome blurbs, and promotional filler ruthlessly (halve, then halve again); the goal for instructions is elimination via self-evidence, with survivors at ≤1 short sentence. Applies to button labels, headers, hints, and status text alike. On a working screen the words do three jobs only `[derived]`: they orient, report a state and enable an action. A section title, a column head, a field label or a cell names its thing in a few words; a full sentence where a label belongs, and a marketing voice on a dashboard (a banner of hero numbers, a motivational sub-heading), are needless words. A heading and the line under it never say the same thing, and one label appears once per container `[derived]`.
**Grounding.**
- Krug's Third Law, p.77. Mechanism — the payoff is triple, p.77; default stance, p.62
- Krug on instructions, p.78. His worked rewrite cuts 103 words to 34 with zero loss (pp.78–79).
- Universal Principles: "Excess is noise." (p.224); mechanism (p.224)
**Objective test.** Remove any sentence/paragraph and check whether task completion or comprehension changes — unchanged = it goes. A first audit pass must achieve ≥50% word-count reduction on instructional blocks without losing a fact the user needs; if it can't, the block wasn't audited hard enough. Remove ALL helper text from a control: if a first-time user still operates it correctly (labeling, placeholder convention, affordance), the instruction was unnecessary; any surviving instruction is ≤1 short sentence. `[derived]` Labels: every section title, column head, field label and cell reads as a name, not as a sentence with a subject and a verb; count the sentence-shaped labels: target 0. `[derived]` Say it once: delete the line under each heading, and when nothing is lost it goes; the same visible string 3 times in one card = fail; on a dashboard no sentence stands outside a tooltip, an empty state or an error note (ERR-3), and no generated paragraph of insights sits on the page.
**✗ WRONG.** A settings page opens with Welcome to your account settings page! Here you can manage all aspects of your account, including your profile, security, and notification preferences. Feel free to explore the options below… — and the search box above it carries a paragraph explaining how to type keywords and click Search. A section titled "What our customers are saying about delivery"; a table cell "Depot North can spare 8"; a dashboard under the banner Your business at a glance, and it is looking great. "Invoices" over "Here are your invoices"; a generated summary paragraph of insights above the figures.
**✓ RIGHT.** The page opens directly with the "Profile / Security / Notifications" section headers and their controls; the search control is a box + magnifier + "Search", nothing else. "Delivery feedback"; "Depot North · 8"; the dashboard opens on its first figures. "Invoices" over the table; a suggested question in the assistant panel.
**Crop.** KR-08 (Krug Ch.5 "Before: 103 Words / After: 34 Words" figure, pp.78–79).
**Score (0–10).**
- **0** — a full welcome-blurb/promotional paragraph precedes the actual content with zero functional information, AND a control requires a full instructional paragraph to operate *(source: Don't Make Me Think Krug Third Law p.77 + instructions p.78, "Welcome to your account settings page" case)*.
- **2** — filler paragraph gone, but ≥2 sentences in the block are removable by the deletion test (unchanged task completion/comprehension without them) *(Krug — deletion test, p.77)*.
- **4** — exactly 1 removable sentence remains; maximal-cut attempt still recovers 20–40% of the block's words *(Krug Third Law, p.77)*.
- **5 — THRESHOLD:** 0 removable sentences; maximal-cut attempt recovers ≤20% further words; no control requires a full paragraph to operate *(Krug — "get rid of half... then half again" p.77; instructions p.78)*.
- **6** — + every control operable without its helper text, but ≥1 surviving instruction is multi-sentence *(Krug — instructions, p.78)*.
- **7** — + every surviving instruction ≤1 short sentence *(Krug p.78)*; 0 sentence-shaped labels (a section title, a column head or a cell that reads as a sentence) *([derived])*.; no line under a heading repeats it, and no string stands 3 times in one card *([derived])*
- **8** — + 0 instructional text of any kind; labeling/placeholder/affordance alone suffice (at most a one-word microcopy hint) *(Krug — instructions p.78)*.
- **9** — + 0 filler blocks of any size (no welcome text, self-promotion, or restated-page-purpose text) anywhere on the surface *(Krug — "presumed guilty until proven innocent" p.62; Universal Principles — Signal-to-Noise/Excess-is-noise p.224)*.
- **10** — zero removable words remain anywhere in the block; every word carries a fact the user needs, matching the 103→34-word rewrite *(Krug — worked rewrite pp.78–79; Universal Principles p.224)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Krug (Third Law + instructions, both weighted high) and Universal Principles (Signal-to-Noise, high) agree.

### COPY-2 — Write for scanning
**Rule.** Users scan and satisfice — design copy as billboard, not literature: front-loaded keywords, headings, bolded anchor fragments that alone carry the task-critical path.
**Grounding.**
- Krug, p.39
- Krug, p.40. Mechanism — users are "usually on a mission" and "know they don't need to read everything," so scanning, not reading, is how they find the relevant bits (p.40).
**Objective test.** Strip the page's body copy of everything except headings/bold/links: a reader following ONLY the emphasized fragments must still complete the primary task. An incomplete or misleading emphasized-only path = the copy relies on reading, not scanning — fail.
**✗ WRONG.** "No setup fee, cancel anytime" buried mid-paragraph under a generic "Details" heading, indistinguishable from surrounding prose.
**✓ RIGHT.** "No setup fee · cancel anytime" bolded directly under the price; the paragraph, if kept, only elaborates.
**Crop.** none.
**Score (0–10).**
- **0** — the single most important fact (differentiator, price, CTA condition) is buried in unstyled prose with no scannable echo anywhere *(source: Don't Make Me Think Krug p.40, buried "no setup fee" case)*.
- **2** — some facts are scannable but the primary task-critical fact is not; the emphasized-only path is misleading or incomplete *(Krug — scanning behavior, p.40)*.
- **4** — the primary task-critical fact is emphasized and the task is completable from the emphasized-only path, but ≥2 secondary task-relevant facts (price condition, differentiator, CTA condition) still require reading unstyled prose *(Krug p.40)*.
- **5 — THRESHOLD:** task completable from headings/bold/links alone; ≤1 secondary task-relevant fact has no heading/bold/link echo *(Krug — "billboard going by at 60 miles an hour" p.39)*.
- **6** — + 0 unechoed task-relevant facts remain; only nice-to-know detail requires reading prose *(Krug p.40)*.
- **7** — + all headings/links front-load their differentiating keyword in the first two words, with ≤1 exception *(Krug — scanning/keyword prominence, p.40)*.
- **8** — + zero front-loading exceptions across every heading/link on the surface *(Krug p.40)*.
- **9** — + body prose, where kept, is verified optional enrichment only — removing it changes nothing about task completion *(Krug — scanning vs. reading, p.40)*.
- **10** — matches the ✓ case exactly: bolded "No setup fee · cancel anytime" directly under price, prose (if any) purely elaborates *(Krug — billboard principle pp.39–40)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Krug weights scanning high ("foundational... underlies almost every other principle").

### COPY-3 — Plain, active, precise — in the user's vocabulary
**Rule.** Simple language, active voice, audience-matched precision; task vocabulary, never system vocabulary (no raw statuses, codes, internal nouns) — and never over-simplified into imprecision. Interface text is written, not spoken `[derived]`: a label names the thing ("Changes", "This depot") where a spoken line would address the reader ("Here is what changed", "Your depot"); a spoken register is a choice of the product's voice (COPY-4), never the default. A status string states its form: in progress, done, failed, unavailable or partial, a partial one with both counts ("7 of 10 rows imported. 3 failed: retry"). A working label ends in an ellipsis ("Saving…"), a count beside its noun is a digit, and a section heading names a thing or makes a plain claim `[derived]`.
**Grounding.**
- Universal Principles, p.198; the explicit caution (p.198); and "do not write for the formula" — readability formulas are only rough guides that should not outweigh other considerations (p.198).
- About Face (unified file model, Ch14): Save/Save As/Close dialogs mirror how the machine stores data rather than how users think (p.325); the fix removes any user-facing sign of the two copies (p.338), design principle "Save documents and settings automatically." (p.337). Mechanism — copy exposing the implementation model is excise: work serving the system's internal bookkeeping, not the user's goal (pp.283–285).
**Objective test.** Run the copy through a readability formula (the book cites Fry's Graph): the estimated grade level must MATCH the intended audience's reading level, not merely be minimized. Zero internal-concept leaks (temp filenames, status codes, table names, implementation nouns) outside debug surfaces. Each term is one the target user would themselves use for the thing. `[derived]` Spoken style: count the labels and headings that address the reader or narrate (a pronoun, "here is", "let's") where the product's voice does not call for it (COPY-4): target 0. Status strings: each one shows which of the five forms it is, and a partial result gives both counts. `[derived]` Working labels, counts and headings: a loading label ends in the ellipsis character ("Loading…", never three dots); a count next to a noun is a digit ("8 invoices"); "&" stands only in labels under 20 characters; a section heading names a thing or makes a plain claim in 1 to 6 words, with no bare command, no question outside an FAQ and no colon heading; an FAQ question is in the buyer's words, 60 characters at most, and its answer starts with the answer.
**✗ WRONG.** "Oopsie, something went wonky!" in a developer API error; "Do you want to save changes to Untitled-4.tmp?" exposing the memory-vs-disk distinction the user never asked to think about; a stock tool that labels its panels "Here is what changed" and "Pick one from", and reports an import as "Done" when 3 of 10 rows failed. "Loading..." with three dots over "eight invoices"; a section heading "Why choose us?".
**✓ RIGHT.** "Request failed: missing required field `apiKey`. See docs/auth."; silent autosave with rename-in-place — no save dialog at all; the panels read "Changes" and "Available at", and the import reports "7 of 10 rows imported. 3 failed: retry". "Loading…"; "8 invoices"; a section heading "Same-day payouts".
**Crop.** none.
**Score (0–10).**
- **0** — register mismatched to audience in a way that obscures meaning (childish for a technical audience, or jargon-heavy for a general one), AND a user-facing internal concept (temp filename, storage-model exposure) leaks with an equivalent user-goal phrasing available and unused *(source: Universal Principles p.198; About Face #19 p.… "save changes to Untitled-4.tmp" case)*.
- **2** — register roughly appropriate but inconsistent across copy, and ≥2 internal-concept leaks remain *(Universal Principles p.198; About Face #19)*.
- **4** — register mostly consistent, exactly 1 internal-concept leak remains after most have been translated to user-goal language *(About Face #19)*.
- **5 — THRESHOLD:** estimated grade level (Fry's-graph style: sentence length + syllable count) matches the intended audience's reading level — not merely minimized — on the sampled passage; 0 internal-concept leaks outside true debug surfaces *(Universal Principles p.198; About Face #19)*.
- **6** — + the grade-level match holds across ≥2 sampled passages, each within the audience's level *(Universal Principles — Fry's-graph measure, p.198)*; every status string states its form, a partial one with both counts *([derived])*.; working labels end in "…", counts are digits, and every section heading names a thing or makes a plain claim *([derived])*
- **7** — + 0 passive-voice sentences in the sampled instructional/status copy *(Universal Principles — readability factors, p.198; [derived])*; 0 labels in a spoken style that the product's voice did not choose *([derived])*.
- **8** — + the underlying mechanism a leak would expose (save/sync state) is handled automatically rather than merely relabeled *(About Face #19)*.
- **9** — + 0 phrasings where simplification/cuteness removed a detail the user needs to act (no vague term where the audience's own precise term exists) *(Universal Principles — "overly simple language obscures meaning" p.198)*.
- **10** — matches the ✓ case: plain, active, fully precise for its technical audience with no meaning lost to simplification, and the internal mechanism fully absorbed (no exposing dialog at all) *(Universal Principles p.198; About Face #19, unified-file-model case)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Universal Principles weights Readability med; About Face weights the internal-model leak high only where save/sync/storage state is user-facing (conditional), noted; med carried as the general case.

### COPY-4 — Tone is a system axis; clarity beats cleverness
**Rule.** Copy register (formal vs casual) is a personality axis applied consistently everywhere; error/alert tone is polite and never blaming; and when a clever/branded phrasing costs comprehension, the obvious word wins. One thing has one name everywhere `[derived]`: the word on the menu is the word in its toast and in its confirmation; the product speaks of the user in one person ("my" or "your", never both; "your" on a new surface); labels and headings are set in sentence case (small spaced capitals are allowed for the group labels of a side bar and for column heads, and for the label of the one main figure only when the design record picks it in the Label case setting); a done state is reported flat, with no exclamation mark ("Changes saved"). Exclamation marks follow the voice card of the design record and never touch an error, money, a form or a done state; a label, button, caption or cell of one clause ends without a period; jokes, puns and emoji stay away from loss `[derived]`.
**Grounding.**
- Refactoring UI, p.26; register is one of the concrete personality factors picked once and held with typeface, color, and radius (pp.20–26).
- About Face, p.647. Mechanism — an error dialog is the application's report that it failed at its job (p.647), so blame-language inverts reality.
- Krug, p.102. Mechanism — a label needing close inspection to justify itself fails the glance test (p.51).
- Outside source for the voice card and the exclamation, period and humour checks: unslop, impeccable and taste-skill. Credit: Damir Sokolovsky, unslop (CC BY 4.0), for the adopted sentences of this rule.
**Objective test.** Register consistent across onboarding/confirmations/errors — no formal↔jokey swings between screens. Zero fault-attributing error phrasing (no "you entered," "invalid," "you must" — ERR-3 scan). Standard-function labels use the standard word (Search/Cart/Home); any deviation carries a written rationale (AFFORD-1). `[derived]` Pick three actions and follow each word from menu to toast to confirmation: one name per thing, or fail. "My" and "your" for the same owner on one surface = fail. Title Case or ALL CAPS on labels and headings = flag, except small spaced capitals on the group labels of a side bar and on column heads, and on the label of the one main figure when the record picks it in the Label case setting. Search the visible strings for "!": 0 on errors, money, forms and done states, and elsewhere only where the voice card picks an exclamatory voice. A one-clause label, button, caption or cell that ends in "." = flag; paragraphs and CJK sentences keep theirs. A joke, a pun or an emoji on payment, delete, permission, error or form copy = fail. The design record holds a voice card: register, person, sentence length, humour, house words and a never-list.
**✗ WRONG.** "Please provide a phone number" on one screen, "Sweet, thanks!" on the next; a search control branded "Quick Find" with placeholder prose instructing the user to type a keyword; "Archive" in the menu and "Moved To Storage!" in its toast; "My account" beside "Your settings". "Payment failed! Oops 🙈." on a declined card.
**✓ RIGHT.** One register held throughout every screen and dialog; the search control says "Search" beside a magnifier, no instructional placeholder; "Archive" in the menu, "Archived" in its toast; "Changes saved". "Payment failed. Card declined: try another card".
**Crop.** RU-32 (Refactoring UI pp.25–26, formal vs casual "Verify your identity" copy-tone pair).
**Score (0–10).**
- **0** — copy alternates formal↔casual register screen-to-screen with no consistent choice, AND an error dialog blames the user with only a bare OK ("Invalid input. User must type xyz.") *(source: Refactoring UI #35 p.… + About Face p.647, "Invalid input" case)*.
- **2** — register consistent on ≥1 axis but still drifting on ≥2 of the 4 personality axes (typeface/color/radius/tone); error copy carries only 1 of the 3 required elements (no-fault language / scope-impact / actionable path) *(Refactoring UI #35; About Face #35)*.
- **4** — 1 register swing remains across ≥3 sampled screens (onboarding/confirmation/error); error copy carries 2 of 3 required elements *(Refactoring UI p.26; About Face p.647)*.
- **5 — THRESHOLD:** 0 register swings across ≥3 sampled screens; every error/alert has 0 fault-attributing tokens ("you entered", "invalid", "you must") *(Refactoring UI — personality coherence, p.26; About Face p.647)*.
- **6** — + every standard-function control (Search, Cart, Home…) uses the standard word, or every deviation carries a written rationale *(Krug — search formula, p.102)*; one name per thing from menu to toast to confirmation *([derived])*.
- **7** — + all 3 required error elements present (no-fault language, explicit scope/consequence, ≥1 actionable step beyond OK) *(About Face p.647)*.
- **8** — + 0 branded/clever phrasings fail the glance test (a fresh reviewer decodes every label's function on first read) *(Krug — glance test, p.51)*; labels and headings in sentence case (side bar group labels and column heads may be small spaced capitals, and the main figure's label when the record picks it), no exclamation mark on an error, money, a form or a done state, no period after a one-clause label, and no joke on loss *([derived])*.
- **9** — + the chosen register direction plausibly matches the stated brand goal, verified across all 4 personality axes *(Refactoring UI #35, pp.20–26)*.
- **10** — matches the ✓ case: one register held throughout every screen and dialog, search says "Search" beside a magnifier with no instructional placeholder, and any unavoidable error offers a genuinely helpful default action inline *(Refactoring UI pp.25–26; Krug p.102; About Face p.647)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Refactoring UI (personality coherence) med and Krug (search formula) med form the majority; About Face weights error politeness high where an error dialog is unavoidable, noted.

### COPY-5 — Identity copy differentiates
**Rule.** Titles/taglines/section names that would read equally true on a competitor's product are generic filler; identity copy is clear, informative, roughly 6–8 words, and states a benefit only you can claim. The substitution test covers the main heading, the sub-line and every section heading, each swapped two ways: with a rival's name, and with the same trade in another town `[derived]`.
**Grounding.**
- Krug, p.125. Mechanism — Nielsen's bar, cited by Krug, p.125
- Krug's anti-pattern: "Bad taglines sound generic" (p.125), and mission-statement language like empty claims about world-class solutions (p.124) is explicitly mocked.
**Objective test.** Substitution test: paste the tagline onto a direct competitor's site — equally plausible there = fail. Word count in the 6–8 band; outside 4–12 words needs written justification. `[derived]` Run the same test on the main heading, the sub-line under it and every section heading, swapped two ways: a rival's name in place of ours, and the same trade in another town. A line that stays true after either swap is rewritten.
**✗ WRONG.** Tagline: "World-class solutions for the modern enterprise." — sits unchanged on literally any competitor's homepage. A café headed "Coffee made with care", true of every café.
**✓ RIGHT.** Tagline: "Turn meeting notes into tracked action items, automatically." — names the specific mechanism and benefit a competitor without it couldn't honestly claim. The café headed "Roasted on Rue Haute every Tuesday".
**Crop.** none.
**Score (0–10).**
- **0** — tagline is fully generic/interchangeable with any competitor ("World-class solutions for the modern enterprise") — zero differentiation *(source: Don't Make Me Think Krug pp.124–125)*.
- **2** — tagline gestures at the category but names no specific mechanism or benefit; still swappable onto a competitor's page *(Krug p.125)*.
- **4** — tagline names the category and a vague benefit but not the specific mechanism; word count outside the 4–12 band with no written justification *(Krug p.125)*.
- **5 — THRESHOLD:** substitution test fails — pasted onto a direct competitor's site, the tagline reads implausible there (claims a mechanism/benefit the competitor couldn't honestly state); word count within 4–12 words *(Krug p.125)*.
- **6** — + word count lands in the 6–8 word band *(Krug — "six to eight words" p.125)*.
- **7** — + a concrete noun/verb naming the product's actual mechanism appears (not an abstraction like "solutions"/"empower"/"world-class") *(Krug p.125)*.
- **8** — + the tagline states a clear benefit AND the concrete mechanism together, per Nielsen's bar as cited by Krug *(Krug p.125, Nielsen citation)*.
- **9** — + the substitution test fails decisively across every plausible direct competitor, not just the nearest one *([derived] — extension of Krug's substitution test, p.125)*.; the main heading, the sub-line and every section heading pass both swaps *([derived])*
- **10** — matches the ✓ case exactly: "Turn meeting notes into tracked action items, automatically" — names the specific mechanism and benefit a competitor without it couldn't honestly claim, 6–8 words *(Krug p.125)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** low (1) — Krug's own weight line: high leverage per-pixel, but a single small element relative to the whole page.

### COPY-6 — A number only where the order carries information [derived]
**Rule.** A number stands before a label only where the order carries information: steps the user takes in sequence, ranks, versions. Sections, tabs, cards and menu items that have no order carry plain labels; no "01", "02" or "Step 1" by habit.
**Grounding.** Derived — no book states it; feedback from the person who picked the look named it, and two sources entail it:
- Krug, quoted under COPY-1, p.62. Mechanism: a number before a label claims an order; where there is none, the number is noise that also states something false.
- Universal Principles, quoted under COPY-1, p.224. Mechanism: a counter on every heading is one more symbol per heading, read first because it comes first.
- Convergence: numbered headings are a default of generated layouts (CRAFT-11); a reader who looks for the sequence and finds none trusts the next real sequence less.
**Objective test.** For each numbered label run the swap test: would swapping two items break a task or a meaning? No = the numbers go. A zero-padded counter ("01 Overview") on navigation, section heads or cards = fail. A real sequence (a setup in ordered steps, a ranking, a version list) keeps its numbers.
**✗ WRONG.** A sidebar "01 Overview · 02 Stock · 03 Changes"; three unrelated cards titled "Step 1", "Step 2", "Step 3".
**✓ RIGHT.** "Overview · Stock · Changes"; a four-step import keeps "2 of 4", because each step needs the one before.
**Crop.** none.
**Score (0–10).**
- **0** — navigation or section heads across the surface carry counters with no order behind them *([derived])*.
- **2** — ≥2 numbered groups on the surface have no order *([derived])*.
- **4** — exactly 1 numbered group has no order *([derived])*.
- **5 — THRESHOLD:** every number before a label marks a real order (a sequence, a rank, a version); none stands by habit *([derived])*.
- **6** — + a real sequence shows where the user stands ("2 of 4"), not a bare number *([derived])*.
- **7** — + no zero-padded counter anywhere on the surface *([derived])*.
- **8** — + one numbering form per kind of order across the surface (digits for steps on every screen) *([derived])*.
- **9** — + the rule holds in every state and derived view (emails, exports, print) *([derived])*.
- **10** — every number before a label passes the swap test on every screen of the product *([derived])*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no numbered label and no ordered sequence).
**Weight.** low (1) — derived principle with no direct expert weight line; seeded by COPY-1 (high), and low by this file's convention for a single small element (COPY-5).

### COPY-7 — No default phrasing of generated text in visible text [derived]
**Rule.** Visible text says what the thing is and does. It carries none of the default register of generated text: no sales word (delve, seamless, robust, elevate, empower, unlock, leverage, powerful, world-class, cutting-edge, next-generation, game-changing, holistic, streamline, supercharge), no set phrase (a contrast of the form "it's not X, it's Y" as a habit; three adjectives in a row; a promise with no object), and no long dash: a middle dot, a colon or a comma does its work. Filler words, virtue words about the product, stock lines, and the shapes and cadence of generated text count too, and a removed tell is never replaced by its substitute `[derived]`.
**Grounding.** Derived — no book states it; feedback from the person who picked the look named it, and three sources entail it:
- Krug, quoted under COPY-5: "Bad taglines sound generic" (p.125). Mechanism: a sales word reads equally true on any product, so it carries no fact; the test that fails a tagline fails a button, an empty state and a toast the same way.
- Krug, quoted under COPY-5, p.124. Mechanism: the book mocks the register that generated text falls into when nobody chose the words.
- Krug, quoted under COPY-1, p.77. Mechanism: sales words and set phrases are the first half to go; removing them changes no fact on the page.
- Convergence: these words, these phrase shapes and the long dash are met on many generated pages; a reader who knows them discounts every sentence near them (CRAFT-11).
- Outside source for the added words, lines, shapes and cadence: unslop, impeccable and taste-skill. Credit: Damir Sokolovsky, unslop (CC BY 4.0), for the adopted sentences of this rule.
**Objective test.** Scan every visible string (labels, buttons, headings, empty states, toasts, the emails the product sends). (1) Count the listed sales words: target 0; a claim of quality that survives stands beside its measured fact. (2) Count the set phrases: a contrast "not X, but Y" used more than once on a surface; three adjectives in a row; a headline that promises with no object ("Supercharge your workflow"): target 0. (3) Search the strings for the long dash between words: target 0; "Stock · North depot" or "Stock: North depot" in its place. (4) Filler and sales words added to the list: magic, revolutionize, AI-powered, underscore, pivotal, tapestry, testament, realm, embark, beacon, multifaceted, paradigm, myriad, plethora, meticulous, intricate, interplay, garner, boasts, load-bearing, data-driven; a literal trade use passes. (5) Virtue words about the product: honest, calm, quiet, genuinely, thoughtful, intentional. (6) Stock lines: "in today's fast-paced world", "look no further", "X made simple", "at your fingertips", "gone are the days", "whether you're", "let's dive in", "in conclusion", "the future of X is here". (7) Shapes: "serves as" for "is"; a trailing "-ing" rider; an answered question ("The result? Three hours."); a dead metaphor (landscape, ecosystem, journey, where X meets Y); "theater" as a dismissal; a list of values (quality, community, passion). (8) Cadence, each = flag: 3 or more sections that end on a short rebuttal; more than 1 heading of two fragments per page; more than 1 contrast frame per surface, its substitutes ("rather than", "instead of") counted with it; stacked hedges; 5 sentences in a row of one length; card bodies of one length (the longest under 20% over the shortest). (9) A paragraph ends on information; the footer holds facts and the current year. (10) Pages built in one round are compared by their first headings: a shared cadence or a shared joke = flag.
**✗ WRONG.** A dashboard headed "Supercharge your stock — powerful, seamless, robust"; an empty state It's not just a list, it's your command center. "In today's fast-paced world, our seamless platform" and "Not a tool. A partner."
**✓ RIGHT.** "Stock · North depot"; the empty state reads "No orders yet. New orders appear here." "Book a court in two taps." "38 clubs in Brussels."
**Crop.** none.
**Score (0–10).**
- **0** — a headline or a primary button carries a sales word or a set phrase, AND long dashes run through the visible text *([derived])*.
- **2** — ≥3 visible strings carry a sales word, a set phrase or a long dash *([derived])*.
- **4** — 1–2 such strings remain *([derived])*.
- **5 — THRESHOLD:** 0 listed sales words, 0 set phrases and 0 long dashes in the visible text of the view *([derived])*.
- **6** — + the same holds across every screen and state of the surface, its toasts and emails included *([derived])*.; none of the filler words, virtue words, stock lines or shapes of checks (4) to (7) stands, and no removed tell is replaced by its substitute *([derived])*
- **7** — + every claim of quality that survives stands beside its measured fact *([derived])*.
- **8** — + no string opens by praising the product or the reader *([derived])*.; the cadence checks (8) to (10) pass *([derived])*
- **9** — + a second reader who scans the strings alone finds none of the three kinds *([derived])*.
- **10** — every visible string names what the thing is or does in the product's own nouns; none could be pasted unchanged into another product (the substitution test of COPY-5, passed by body text too) *([derived])*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — derived principle with no direct expert weight line; seeded by COPY-1 (high) and COPY-5 (low).

### COPY-8 — A label is a name, never a sentence [derived]
**Rule.** On an app screen, a label, a status and a heading are names of at most 3 words, with a figure beside the name, never inside a sentence; a screen holds 0 labels that read as a sentence. Order shows by position, never by numbers in front of headings.
**Grounding.** Derived: no book states it; the person who judged two screens named it on both:
- On a screen of headings written as clauses: a label that reads as a sentence reads as written by a machine and makes the screen wordy.
- On a staff schedule: a status line written as a sentence breaks the order of importance.
Mechanism: a name is read at a glance and compared with its neighbours; a sentence must be read to its end, and its figure hides in the middle.
**Objective test.** List every label, status, heading and tab of the screen. A short text with a count inside words, or a short line that ends with a full stop, reads as a sentence. More than 0 = fail. Running text in a body, a help panel or a message is exempt. Measured on 29 graded screens: the sentence check flags 6 of 7 rejected screens and 14 of 22 accepted ones, because durations and amounts read as sentences (for example a count of days late); the rule does not yet separate the grades, and the check needs those forms left out.
**✗ WRONG.** A status line on a schedule that says five people are missing, written as a sentence in large type above the table.
**✓ RIGHT.** Missing 5, as a name and a figure in the bar above the table, in the size of the other labels.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** three or more labels on the screen read as sentences.
- **3** one or two labels read as sentences.
- **5 — THRESHOLD:** no label reads as a sentence; each is a name with its figure beside it.
- **8** + no heading carries a number in front of it, and no line of explanation sits under a heading.
- **10 — ✓** + every label holds at most three words, and the same thing has the same name on every screen.
**Weight.** high (3): the person who judges the screens rejected it twice, and it marks a screen as machine-made at first sight.
