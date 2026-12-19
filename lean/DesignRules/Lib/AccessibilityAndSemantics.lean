import DesignRules.Basic

/-! The rule file `accessibility-and-semantics.md` as source. -/

namespace DesignRules.Lib.AccessibilityAndSemantics
open DesignRules

def prose1 : Block := .prose [
  [.text "# Accessibility and Semantics"],
  [],
  [.text "Pillars: 2, 3."],
  [],
  [.text "---"],
  []
]

def A11Y_1 : Rule := {
  id := .A11Y_1
  title := "Name, role and state"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Every control is a native element with an accessible name, a programmatic label and its state exposed to assistive technology."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "vercel-labs/agent-skills (MIT), web-design-guidelines: native elements before ARIA roles; buttons act and links navigate; icon-only controls and form fields carry a name; decorative icons are hidden."],
      .bullet [.text "Leonxlnx/taste-skill (MIT): every control has a name in the page's language, and a menu toggle exposes whether it is open."],
      .bullet [.text "Mechanism: a screen reader or voice-control user reaches a control only through its name, role and state; a control without them does not exist for that person."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) An accessibility tree dump shows ", .val .a11yNamelessControls 0 [.num 0], .text " controls with an empty name. (b) A `div` or `span` with a click handler, or a `role=\"button\"` where a `<button>` would do, = fail; a link navigates with `<a href>`. (c) Every input, select and textarea has a `<label>` or `aria-labelledby`. (d) An icon that repeats its text label carries `aria-hidden`. (e) A control that opens a panel exposes `aria-expanded`. (f) An icon-only control also has a visible label or tooltip (", .ref .AFFORD_9, .text "). (g) A control's accessible name begins with, or includes, the words of its visible label, so a spoken command that names the label works; text on screen, or a reference to a label, beats a hidden name attribute."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A clickable `div` holding an unlabeled bin icon; a search field whose only label is its placeholder."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A `<button>` \"Archive\" with its icon hidden from readers; a search field with a `<label>`; a menu button that exposes `aria-expanded`."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check of the accessibility tree, not a rendered example)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥3", .text " controls with no accessible name, or the main action built as a clickable `div` ", .source "*(source: vercel-labs/agent-skills, web-design-guidelines)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .a11yNamelessControls 0 [.num 0], .text " controls with an empty name or a non-native click target AND every input, select and textarea has a programmatic label ", .source "*(source: vercel-labs/agent-skills, web-design-guidelines; Leonxlnx/taste-skill)*", .text "."],
      .rung false 10 "10" [.text " — + every icon that repeats its label is hidden from readers, every panel toggle exposes `aria-expanded`, and every icon-only control has a visible label or tooltip ", .source "*(source: vercel-labs/agent-skills; Leonxlnx/taste-skill)*", .text ". Every control's accessible name opens with, or holds, its visible label text ", .source "*(source: addyosmani/web-quality-skills, jakubkrehel/skills, pbakaus/impeccable)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): a control with no name or role cannot be used at all by a person on a screen reader or voice control."] } ]
  gap := [""]
}

def A11Y_2 : Rule := {
  id := .A11Y_2
  title := "Text alternatives"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Every informative image, chart and media item has a text alternative, and decoration is hidden from assistive technology."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "vercel-labs/agent-skills (MIT), web-design-guidelines: an image takes alt text or an empty alt; media takes captions or a transcript and keyboard controls."],
      .bullet [.text "Leonxlnx/taste-skill (MIT): a content photograph's alt says what it shows; a decorative one is empty."],
      .bullet [.text "pbakaus/impeccable (Apache-2.0) and abdiraimov-otabek/dashboard-design-skill (MIT): a chart carries a text summary of what it shows."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Every `img` has `alt`: what it shows, or empty for decoration; an alt of \"image\" or a file name = fail. (b) A chart has a text summary naming its range, its extremes and its latest value, and its values read context first. (c) Video with speech has captions; audio has a transcript. (d) Media controls work by keyboard, and decorative media is hidden from assistive technology."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A revenue chart with no text and `alt=\"chart.png\"`."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The chart summary reads \"Revenue Jan to Jun\", then \"low €8k in Feb, latest €14k\"; a decorative wave carries `alt=\"\"`."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check of the markup, not a rendered example)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " informative images or charts with no text alternative, or an alt that is a file name ", .source "*(source: vercel-labs/agent-skills, web-design-guidelines)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .a11yMissingAlternatives 0 [.num 0], .text " informative items without a text alternative AND every decorative image carries an empty alt ", .source "*(source: vercel-labs/agent-skills; Leonxlnx/taste-skill)*", .text "."],
      .rung false 10 "10" [.text " — + every chart has a summary of its range, extremes and latest value, every media item with speech has captions or a transcript, and media controls work by keyboard ", .source "*(source: pbakaus/impeccable; abdiraimov-otabek/dashboard-design-skill; vercel-labs/agent-skills)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): without a text alternative the content of a picture or a chart is lost to a person who cannot see it."] } ]
  gap := [""]
}

def A11Y_3 : Rule := {
  id := .A11Y_3
  title := "Heading outline and skip link"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A page has one top-level heading, heading levels never skip, and a skip link is the first stop of the keyboard."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "vercel-labs/agent-skills (MIT), web-design-guidelines: headings form a hierarchy, and a skip link leads to the main content."],
      .bullet [.text "Leonxlnx/taste-skill (MIT): headings step down one level at a time; the skip link comes first."],
      .bullet [.text "pbakaus/impeccable (Apache-2.0): the heading levels give the outline of the page."],
      .bullet [.text "Mechanism: a screen-reader user moves through a page by its headings; a skipped level or a missing top heading breaks that map."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " List the headings in order: a count of top-level headings other than ", .val .a11yTopHeadingsPerPage 0 [.num 0], .text ", or a step down of more than ", .val .a11yHeadingLevelStep 0 [.num 0], .text " level, = fail. Press Tab once on load: a skip link shows and its target exists."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " An h1 followed by an h4; no skip link; the first Tab lands on the logo."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " h1, h2, h3 in order; \"Skip to content\" shows on the first Tab and lands on the main region."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check of the markup, not a rendered example)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — no top-level heading or a jump of ", .num .rung "≥2", .text " levels, and no skip link ", .source "*(source: vercel-labs/agent-skills, web-design-guidelines)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " exactly ", .val .a11yTopHeadingsPerPage 0 [.num 0], .text " top-level heading, every step down at most ", .val .a11yHeadingLevelStep 0 [.num 0], .text " level, and a skip link as the first tab stop with a target that exists ", .source "*(source: vercel-labs/agent-skills; Leonxlnx/taste-skill)*", .text "."],
      .rung false 10 "10" [.text " — + the outline read alone gives the page's sections in their visual order (", .ref .HIER_5, .text "), and the skip link lands on the main content ", .source "*(source: pbakaus/impeccable; vercel-labs/agent-skills)*", .text " `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): the outline is how a screen-reader user scans a page; a broken one slows them, it rarely blocks them."] } ]
  gap := [""]
}

def A11Y_4 : Rule := {
  id := .A11Y_4
  title := "The keyboard path"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Every control is reachable and usable by keyboard in visual order, and a focused control is never hidden."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "vercel-labs/agent-skills (MIT), web-design-guidelines: interactive elements work by keyboard; sticky bars never cover the focused element; anchors clear the sticky header; a compound control shows focus on the group."],
      .bullet [.text "Leonxlnx/taste-skill (MIT): tab order is the reading order, with no positive tabindex; a focused control is never under the fixed header."],
      .bullet [.text "pbakaus/impeccable (Apache-2.0): every control is reachable by keyboard."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Tab through at ", .val .a11yKeyboardWidths 0 [.num 0, .sep " and ", .num 1, .sep "px"], .text ": each control takes focus in reading order, and Enter or Space fires it. (b) No `tabindex` above ", .val .a11yTabindexMax 0 [.num 0], .text ". (c) Every focused element sits fully inside the area between sticky bars. (d) An in-page link lands with its heading below the sticky header. (e) A compound control shows one focus treatment on the whole group. (f) A composite widget (tabs, menu, toolbar, radio group, listbox) is one Tab stop, and the arrow keys move inside it, with Home and End jumping to its first and last item. (g) A combobox keeps focus in its input and points to the active option. (h) Tabs state their activation: automatic when a panel renders at once, manual (Enter or Space) when switching is costly. (i) Each widget follows the published authoring pattern of its role, and a role comes with every attribute it requires; a wrong role is worse than none, and a reference to an id that does not exist gives no name."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Focus jumps from the footer to the header; a focused field sits under the sticky bar."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Focus follows the layout, always shows, and each focused field scrolls clear of the sticky bars."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check by walking the keyboard path, not a rendered example)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — a control the keyboard cannot reach or fire, or a focused control hidden under a sticky bar ", .source "*(source: vercel-labs/agent-skills, web-design-guidelines; Leonxlnx/taste-skill)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every control is reached in reading order and fired by keyboard at both widths, no `tabindex` above ", .val .a11yTabindexMax 0 [.num 0], .text ", and every focused element is fully in view ", .source "*(source: vercel-labs/agent-skills; Leonxlnx/taste-skill)*", .text ". Every composite widget is one Tab stop with arrow keys moving inside it ", .source "*(source: addyosmani/agent-skills, addyosmani/web-quality-skills, jakubkrehel/skills)*", .text "."],
      .rung false 10 "10" [.text " — + every in-page link lands below the sticky header, and every compound control shows one focus treatment on the whole group ", .source "*(source: vercel-labs/agent-skills, web-design-guidelines)*", .text ". Each widget follows the authoring pattern of its role with every attribute that role requires ", .source "*(source: addyosmani/agent-skills, ibelick/skills, jakubkrehel/skills)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): a person who cannot use a pointer reaches nothing the keyboard path misses."] } ]
  gap := [""]
}

def A11Y_5 : Rule := {
  id := .A11Y_5
  title := "Announced updates"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A message that appears without moving focus is announced politely by assistive technology. An error or an urgent alert interrupts the reader at once, while a status or a saved notice waits for a pause."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "vercel-labs/agent-skills (MIT), web-design-guidelines: async updates such as toasts and validation messages sit in a polite live region."],
      .bullet [.text "Mechanism: a screen reader reads where focus is; a message that appears elsewhere is silent unless a live region announces it."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Trigger a toast, an inline error and a saved state: each text sits in an `aria-live` or `role=\"status\"` region that existed before the message. Count the messages outside such a region: target ", .val .a11yUnannouncedMessages 0 [.num 0], .text ". A region that loads is marked busy, has a name that says what loads, and carries a status role; a spinner alone is no announcement. The live region exists empty from the first render, and its text is injected later: first that it loads, then the outcome with a count. Choose the announcement in this order: the focus move itself; a description linked to the field; a polite status for a non-urgent update tied to nothing; an urgent alert only for an urgent error tied to nothing. Keep each message short, and never move focus to a toast."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A \"Saved\" toast that no screen reader hears."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The toast inside a polite live region that is part of the page from load."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check with a screen reader, not a rendered example)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " of the three triggered messages are not announced ", .source "*(source: vercel-labs/agent-skills, web-design-guidelines)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .a11yUnannouncedMessages 0 [.num 0], .text " unannounced messages among the toast, the inline error and the saved state ", .source "*(source: vercel-labs/agent-skills, web-design-guidelines)*", .text ". A region that is loading is marked busy and named, not shown by a spinner alone ", .source "*(source: addyosmani/agent-skills, ibelick/skills, nextlevelbuilder/ui-ux-pro-max-skill)*", .text ". An error or an urgent alert interrupts at once, and a status or a saved notice waits for a pause ", .source "*(source: addyosmani/agent-skills, addyosmani/web-quality-skills, jakubkrehel/skills)*", .text "."],
      .rung false 10 "10" [.text " — + every message that appears without focus anywhere on the screen, beyond the three tested, sits in a live region present from load ", .source "*(source: vercel-labs/agent-skills, web-design-guidelines)*", .text " `[derived]`. A loading region announces loading first and then its outcome with a count ", .source "*(source: jakubkrehel/skills)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): an unannounced message leaves a screen-reader user unsure whether the act worked."] } ]
  gap := [""]
}

def A11Y_6 : Rule := {
  id := .A11Y_6
  title := "Zoom is never disabled"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Pinch and browser zoom stay enabled, and the page stays usable at ", .val .a11yZoomLevel 0 [.num 0, .sep "%"], .text " zoom."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "vercel-labs/agent-skills (MIT), web-design-guidelines: a viewport tag that disables zoom is a fault."],
      .bullet [.text "emilkowalski/skills (MIT): zoom stays allowed; the input font size, not a zoom lock, stops the phone zooming into a field."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " The viewport tag holds no `user-scalable=no` and no `maximum-scale` that stops zoom. At ", .val .a11yZoomLevel 0 [.num 0, .sep "%"], .text " browser zoom, all content and every control stays reachable."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " `maximum-scale=1` set to stop the phone zooming into inputs."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Zoom allowed; inputs set at 16px instead (", .ref .FORM_12, .text "), so the phone has no reason to zoom into them."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check of the viewport tag and a zoomed render)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — the viewport tag disables zoom ", .source "*(source: vercel-labs/agent-skills, web-design-guidelines)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " zoom allowed by the viewport tag AND at ", .val .a11yZoomLevel 0 [.num 0, .sep "%"], .text " every piece of content and every control stays reachable ", .source "*(source: vercel-labs/agent-skills; emilkowalski/skills)*", .text "."],
      .rung false 10 "10" [.text " — + at ", .val .a11yZoomLevel 0 [.num 0, .sep "%"], .text " no text is clipped or overlapped ", .source "*(source: vercel-labs/agent-skills)*", .text " `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): a person with low vision who cannot zoom cannot read the page."] } ]
  gap := [""]
}

def A11Y_7 : Rule := {
  id := .A11Y_7
  title := "User display settings are honoured"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Problem flags and focus marks stay visible under forced colours and increased contrast, and translucent surfaces turn solid under reduced transparency."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "emilkowalski/skills (MIT): translucent layers turn solid when the person asks for reduced transparency."],
      .bullet [.text "abdiraimov-otabek/dashboard-design-skill (MIT): state flags keep a shape or an icon, so they survive high-contrast modes."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Emulate forced colours, `prefers-contrast: more` and reduced transparency: every flag and focus ring stays findable, and no surface shows its background through."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Late-payment flags that vanish in a high-contrast mode; glass that stays see-through under reduced transparency."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Each flag keeps its icon; the glass turns solid with a border."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check under emulated display settings)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — a problem flag or a focus ring that vanishes under forced colours ", .source "*(source: abdiraimov-otabek/dashboard-design-skill)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " under all three settings every flag and focus ring stays findable AND no translucent surface stays see-through ", .source "*(source: emilkowalski/skills; abdiraimov-otabek/dashboard-design-skill)*", .text "."],
      .rung false 10 "10" [.text " — + every flag that uses colour also carries an icon or a word, so it survives each of the three settings ", .source "*(source: abdiraimov-otabek/dashboard-design-skill)*", .text " `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): the settings are chosen by the people who need them most, but few screens rely on flags alone."] } ]
  gap := [""]
}

def A11Y_8 : Rule := {
  id := .A11Y_8
  title := "Landmark regions"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A page is divided into landmark regions: one main, and a header, a navigation and a footer where the page has them. Site navigation is a nav that holds a list, not a menu role. When a type of landmark stands more than once, each one carries its own label."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived: no book states it; three outside sources state its parts (addyosmani/agent-skills, addyosmani/web-quality-skills, jakubkrehel/skills). `[derived]` Mechanism: a screen-reader user jumps between landmarks instead of reading in order; two unlabelled navigation regions sound the same, so the person cannot tell which one they entered."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) List the landmarks of the page from the accessibility tree: ", .val .a11yMainLandmarks 0 [.num 0], .text " main per page, with the header, navigation and footer present where the page has them. (b) A navigation region holds a list of links and carries no menu role. (c) Where a type stands more than once (two navigations, a main and a footer navigation), count the landmarks with no distinguishing label: target ", .val .a11yUnlabelledRepeatedLandmarks 0 [.num 0], .text ". Measured on the five versions of one screen, graded from ", .num .source "1.8", .text " to ", .num .source "3", .text ": every version holds a main, a header and a navigation landmark, so the rule does not separate the grades; it is kept as an accessibility floor."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A page built of plain boxes with no landmark; two navigation regions both announced only as navigation."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One main, a header, a navigation and a footer; the top menu named main navigation and the footer links named footer links."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " no landmark region at all, or more than one main on a page `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " one main, and the header, navigation and footer exist as landmarks where the page has them `[derived]`."],
      .rung false 10 "10 — ✓" [.text " + every repeated landmark type carries a distinguishing label, and each navigation holds a list of links `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): derived from outside sources; without landmarks a screen-reader user reads the page in order."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "accessibility-and-semantics.md"
  blocks := [prose1, .rule A11Y_1, .rule A11Y_2, .rule A11Y_3, .rule A11Y_4, .rule A11Y_5, .rule A11Y_6, .rule A11Y_7, .rule A11Y_8] }

end DesignRules.Lib.AccessibilityAndSemantics
