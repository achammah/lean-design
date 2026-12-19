# Accessibility and Semantics

Pillars: 2, 3.

---

### A11Y-1 — Name, role and state
**Rule.** Every control is a native element with an accessible name, a programmatic label and its state exposed to assistive technology.
**Grounding.**
- vercel-labs/agent-skills (MIT), web-design-guidelines: native elements before ARIA roles; buttons act and links navigate; icon-only controls and form fields carry a name; decorative icons are hidden.
- Leonxlnx/taste-skill (MIT): every control has a name in the page's language, and a menu toggle exposes whether it is open.
- Mechanism: a screen reader or voice-control user reaches a control only through its name, role and state; a control without them does not exist for that person.
**Objective test.** (a) An accessibility tree dump shows 0 controls with an empty name. (b) A `div` or `span` with a click handler, or a `role="button"` where a `<button>` would do, = fail; a link navigates with `<a href>`. (c) Every input, select and textarea has a `<label>` or `aria-labelledby`. (d) An icon that repeats its text label carries `aria-hidden`. (e) A control that opens a panel exposes `aria-expanded`. (f) An icon-only control also has a visible label or tooltip (AFFORD-9). (g) A control's accessible name begins with, or includes, the words of its visible label, so a spoken command that names the label works; text on screen, or a reference to a label, beats a hidden name attribute.
**✗ WRONG.** A clickable `div` holding an unlabeled bin icon; a search field whose only label is its placeholder.
**✓ RIGHT.** A `<button>` "Archive" with its icon hidden from readers; a search field with a `<label>`; a menu button that exposes `aria-expanded`.
**Crop.** none (a check of the accessibility tree, not a rendered example).
**Score — grounded ladder (0→10).**
- **0** — ≥3 controls with no accessible name, or the main action built as a clickable `div` *(source: vercel-labs/agent-skills, web-design-guidelines)*.
- **5 — THRESHOLD:** 0 controls with an empty name or a non-native click target AND every input, select and textarea has a programmatic label *(source: vercel-labs/agent-skills, web-design-guidelines; Leonxlnx/taste-skill)*.
- **10** — + every icon that repeats its label is hidden from readers, every panel toggle exposes `aria-expanded`, and every icon-only control has a visible label or tooltip *(source: vercel-labs/agent-skills; Leonxlnx/taste-skill)*. Every control's accessible name opens with, or holds, its visible label text *(source: addyosmani/web-quality-skills, jakubkrehel/skills, pbakaus/impeccable)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3): a control with no name or role cannot be used at all by a person on a screen reader or voice control.

### A11Y-2 — Text alternatives
**Rule.** Every informative image, chart and media item has a text alternative, and decoration is hidden from assistive technology.
**Grounding.**
- vercel-labs/agent-skills (MIT), web-design-guidelines: an image takes alt text or an empty alt; media takes captions or a transcript and keyboard controls.
- Leonxlnx/taste-skill (MIT): a content photograph's alt says what it shows; a decorative one is empty.
- pbakaus/impeccable (Apache-2.0) and abdiraimov-otabek/dashboard-design-skill (MIT): a chart carries a text summary of what it shows.
**Objective test.** (a) Every `img` has `alt`: what it shows, or empty for decoration; an alt of "image" or a file name = fail. (b) A chart has a text summary naming its range, its extremes and its latest value, and its values read context first. (c) Video with speech has captions; audio has a transcript. (d) Media controls work by keyboard, and decorative media is hidden from assistive technology.
**✗ WRONG.** A revenue chart with no text and `alt="chart.png"`.
**✓ RIGHT.** The chart summary reads "Revenue Jan to Jun", then "low €8k in Feb, latest €14k"; a decorative wave carries `alt=""`.
**Crop.** none (a check of the markup, not a rendered example).
**Score — grounded ladder (0→10).**
- **0** — ≥2 informative images or charts with no text alternative, or an alt that is a file name *(source: vercel-labs/agent-skills, web-design-guidelines)*.
- **5 — THRESHOLD:** 0 informative items without a text alternative AND every decorative image carries an empty alt *(source: vercel-labs/agent-skills; Leonxlnx/taste-skill)*.
- **10** — + every chart has a summary of its range, extremes and latest value, every media item with speech has captions or a transcript, and media controls work by keyboard *(source: pbakaus/impeccable; abdiraimov-otabek/dashboard-design-skill; vercel-labs/agent-skills)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3): without a text alternative the content of a picture or a chart is lost to a person who cannot see it.

### A11Y-3 — Heading outline and skip link
**Rule.** A page has one top-level heading, heading levels never skip, and a skip link is the first stop of the keyboard.
**Grounding.**
- vercel-labs/agent-skills (MIT), web-design-guidelines: headings form a hierarchy, and a skip link leads to the main content.
- Leonxlnx/taste-skill (MIT): headings step down one level at a time; the skip link comes first.
- pbakaus/impeccable (Apache-2.0): the heading levels give the outline of the page.
- Mechanism: a screen-reader user moves through a page by its headings; a skipped level or a missing top heading breaks that map.
**Objective test.** List the headings in order: a count of top-level headings other than 1, or a step down of more than 1 level, = fail. Press Tab once on load: a skip link shows and its target exists.
**✗ WRONG.** An h1 followed by an h4; no skip link; the first Tab lands on the logo.
**✓ RIGHT.** h1, h2, h3 in order; "Skip to content" shows on the first Tab and lands on the main region.
**Crop.** none (a check of the markup, not a rendered example).
**Score — grounded ladder (0→10).**
- **0** — no top-level heading or a jump of ≥2 levels, and no skip link *(source: vercel-labs/agent-skills, web-design-guidelines)*.
- **5 — THRESHOLD:** exactly 1 top-level heading, every step down at most 1 level, and a skip link as the first tab stop with a target that exists *(source: vercel-labs/agent-skills; Leonxlnx/taste-skill)*.
- **10** — + the outline read alone gives the page's sections in their visual order (HIER-5), and the skip link lands on the main content *(source: pbakaus/impeccable; vercel-labs/agent-skills)* `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): the outline is how a screen-reader user scans a page; a broken one slows them, it rarely blocks them.

### A11Y-4 — The keyboard path
**Rule.** Every control is reachable and usable by keyboard in visual order, and a focused control is never hidden.
**Grounding.**
- vercel-labs/agent-skills (MIT), web-design-guidelines: interactive elements work by keyboard; sticky bars never cover the focused element; anchors clear the sticky header; a compound control shows focus on the group.
- Leonxlnx/taste-skill (MIT): tab order is the reading order, with no positive tabindex; a focused control is never under the fixed header.
- pbakaus/impeccable (Apache-2.0): every control is reachable by keyboard.
**Objective test.** (a) Tab through at 390 and 1280px: each control takes focus in reading order, and Enter or Space fires it. (b) No `tabindex` above 0. (c) Every focused element sits fully inside the area between sticky bars. (d) An in-page link lands with its heading below the sticky header. (e) A compound control shows one focus treatment on the whole group. (f) A composite widget (tabs, menu, toolbar, radio group, listbox) is one Tab stop, and the arrow keys move inside it, with Home and End jumping to its first and last item. (g) A combobox keeps focus in its input and points to the active option. (h) Tabs state their activation: automatic when a panel renders at once, manual (Enter or Space) when switching is costly. (i) Each widget follows the published authoring pattern of its role, and a role comes with every attribute it requires; a wrong role is worse than none, and a reference to an id that does not exist gives no name.
**✗ WRONG.** Focus jumps from the footer to the header; a focused field sits under the sticky bar.
**✓ RIGHT.** Focus follows the layout, always shows, and each focused field scrolls clear of the sticky bars.
**Crop.** none (a check by walking the keyboard path, not a rendered example).
**Score — grounded ladder (0→10).**
- **0** — a control the keyboard cannot reach or fire, or a focused control hidden under a sticky bar *(source: vercel-labs/agent-skills, web-design-guidelines; Leonxlnx/taste-skill)*.
- **5 — THRESHOLD:** every control is reached in reading order and fired by keyboard at both widths, no `tabindex` above 0, and every focused element is fully in view *(source: vercel-labs/agent-skills; Leonxlnx/taste-skill)*. Every composite widget is one Tab stop with arrow keys moving inside it *(source: addyosmani/agent-skills, addyosmani/web-quality-skills, jakubkrehel/skills)*.
- **10** — + every in-page link lands below the sticky header, and every compound control shows one focus treatment on the whole group *(source: vercel-labs/agent-skills, web-design-guidelines)*. Each widget follows the authoring pattern of its role with every attribute that role requires *(source: addyosmani/agent-skills, ibelick/skills, jakubkrehel/skills)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3): a person who cannot use a pointer reaches nothing the keyboard path misses.

### A11Y-5 — Announced updates
**Rule.** A message that appears without moving focus is announced politely by assistive technology. An error or an urgent alert interrupts the reader at once, while a status or a saved notice waits for a pause.
**Grounding.**
- vercel-labs/agent-skills (MIT), web-design-guidelines: async updates such as toasts and validation messages sit in a polite live region.
- Mechanism: a screen reader reads where focus is; a message that appears elsewhere is silent unless a live region announces it.
**Objective test.** Trigger a toast, an inline error and a saved state: each text sits in an `aria-live` or `role="status"` region that existed before the message. Count the messages outside such a region: target 0. A region that loads is marked busy, has a name that says what loads, and carries a status role; a spinner alone is no announcement. The live region exists empty from the first render, and its text is injected later: first that it loads, then the outcome with a count. Choose the announcement in this order: the focus move itself; a description linked to the field; a polite status for a non-urgent update tied to nothing; an urgent alert only for an urgent error tied to nothing. Keep each message short, and never move focus to a toast.
**✗ WRONG.** A "Saved" toast that no screen reader hears.
**✓ RIGHT.** The toast inside a polite live region that is part of the page from load.
**Crop.** none (a check with a screen reader, not a rendered example).
**Score — grounded ladder (0→10).**
- **0** — ≥2 of the three triggered messages are not announced *(source: vercel-labs/agent-skills, web-design-guidelines)*.
- **5 — THRESHOLD:** 0 unannounced messages among the toast, the inline error and the saved state *(source: vercel-labs/agent-skills, web-design-guidelines)*. A region that is loading is marked busy and named, not shown by a spinner alone *(source: addyosmani/agent-skills, ibelick/skills, nextlevelbuilder/ui-ux-pro-max-skill)*. An error or an urgent alert interrupts at once, and a status or a saved notice waits for a pause *(source: addyosmani/agent-skills, addyosmani/web-quality-skills, jakubkrehel/skills)*.
- **10** — + every message that appears without focus anywhere on the screen, beyond the three tested, sits in a live region present from load *(source: vercel-labs/agent-skills, web-design-guidelines)* `[derived]`. A loading region announces loading first and then its outcome with a count *(source: jakubkrehel/skills)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): an unannounced message leaves a screen-reader user unsure whether the act worked.

### A11Y-6 — Zoom is never disabled
**Rule.** Pinch and browser zoom stay enabled, and the page stays usable at 200% zoom.
**Grounding.**
- vercel-labs/agent-skills (MIT), web-design-guidelines: a viewport tag that disables zoom is a fault.
- emilkowalski/skills (MIT): zoom stays allowed; the input font size, not a zoom lock, stops the phone zooming into a field.
**Objective test.** The viewport tag holds no `user-scalable=no` and no `maximum-scale` that stops zoom. At 200% browser zoom, all content and every control stays reachable.
**✗ WRONG.** `maximum-scale=1` set to stop the phone zooming into inputs.
**✓ RIGHT.** Zoom allowed; inputs set at 16px instead (FORM-12), so the phone has no reason to zoom into them.
**Crop.** none (a check of the viewport tag and a zoomed render).
**Score — grounded ladder (0→10).**
- **0** — the viewport tag disables zoom *(source: vercel-labs/agent-skills, web-design-guidelines)*.
- **5 — THRESHOLD:** zoom allowed by the viewport tag AND at 200% every piece of content and every control stays reachable *(source: vercel-labs/agent-skills; emilkowalski/skills)*.
- **10** — + at 200% no text is clipped or overlapped *(source: vercel-labs/agent-skills)* `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3): a person with low vision who cannot zoom cannot read the page.

### A11Y-7 — User display settings are honoured
**Rule.** Problem flags and focus marks stay visible under forced colours and increased contrast, and translucent surfaces turn solid under reduced transparency.
**Grounding.**
- emilkowalski/skills (MIT): translucent layers turn solid when the person asks for reduced transparency.
- abdiraimov-otabek/dashboard-design-skill (MIT): state flags keep a shape or an icon, so they survive high-contrast modes.
**Objective test.** Emulate forced colours, `prefers-contrast: more` and reduced transparency: every flag and focus ring stays findable, and no surface shows its background through.
**✗ WRONG.** Late-payment flags that vanish in a high-contrast mode; glass that stays see-through under reduced transparency.
**✓ RIGHT.** Each flag keeps its icon; the glass turns solid with a border.
**Crop.** none (a check under emulated display settings).
**Score — grounded ladder (0→10).**
- **0** — a problem flag or a focus ring that vanishes under forced colours *(source: abdiraimov-otabek/dashboard-design-skill)*.
- **5 — THRESHOLD:** under all three settings every flag and focus ring stays findable AND no translucent surface stays see-through *(source: emilkowalski/skills; abdiraimov-otabek/dashboard-design-skill)*.
- **10** — + every flag that uses colour also carries an icon or a word, so it survives each of the three settings *(source: abdiraimov-otabek/dashboard-design-skill)* `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): the settings are chosen by the people who need them most, but few screens rely on flags alone.

### A11Y-8 — Landmark regions
**Rule.** A page is divided into landmark regions: one main, and a header, a navigation and a footer where the page has them. Site navigation is a nav that holds a list, not a menu role. When a type of landmark stands more than once, each one carries its own label.
**Grounding.** Derived: no book states it; three outside sources state its parts (addyosmani/agent-skills, addyosmani/web-quality-skills, jakubkrehel/skills). `[derived]` Mechanism: a screen-reader user jumps between landmarks instead of reading in order; two unlabelled navigation regions sound the same, so the person cannot tell which one they entered.
**Objective test.** (a) List the landmarks of the page from the accessibility tree: 1 main per page, with the header, navigation and footer present where the page has them. (b) A navigation region holds a list of links and carries no menu role. (c) Where a type stands more than once (two navigations, a main and a footer navigation), count the landmarks with no distinguishing label: target 0. Measured on the five versions of one screen, graded from 1.8 to 3: every version holds a main, a header and a navigation landmark, so the rule does not separate the grades; it is kept as an accessibility floor.
**✗ WRONG.** A page built of plain boxes with no landmark; two navigation regions both announced only as navigation.
**✓ RIGHT.** One main, a header, a navigation and a footer; the top menu named main navigation and the footer links named footer links.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** no landmark region at all, or more than one main on a page `[derived]`.
- **5 — THRESHOLD:** one main, and the header, navigation and footer exist as landmarks where the page has them `[derived]`.
- **10 — ✓** + every repeated landmark type carries a distinguishing label, and each navigation holds a list of links `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived from outside sources; without landmarks a screen-reader user reads the page in order.
