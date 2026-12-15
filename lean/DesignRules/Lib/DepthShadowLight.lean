import DesignRules.Basic

/-! The rule file `depth-shadow-light.md` as source. -/

namespace DesignRules.Lib.DepthShadowLight
open DesignRules

def prose1 : Block := .prose [
  [.text "# Depth, Shadow & Light"],
  [],
  [.text "Pillars: 1, 4."],
  [],
  [.text "---"],
  []
]

def DEPTH_1 : Rule := {
  id := .DEPTH_1
  title := "One consistent light source (raised vs inset grammar)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Light comes from above, everywhere in the UI: raised elements take a lighter top edge and a small dark shadow below; inset elements the exact inverse (lighter bottom lip, dark inner shadow at top). One light direction across the whole product sells the illusion. On an app screen `[derived]` this rule applies to the elements that the picked look raises or insets: with no look named, a card and a button at rest are not among them (", .ref .DEPTH_3, .text ")."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.173. The inverse for the inset cabinet, p.174. Mechanism: the brain infers 3D orientation from which edge catches light, so edge treatments — not literal texture — encode raised vs recessed; worked CSS build-ups at pp.176–178. Restraint clause: borrow real-world depth cues, no photo-realism (p.179)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Raised element: top edge/border LIGHTER than its face (e.g. `", .num .example "inset 0 1px 0 hsl(224,84%,74%)", .text "`) AND a small dark drop-shadow BELOW only (e.g. `", .num .example "0 1px 3px hsla(0,0%,0%,.08)", .text "`) — not on all sides. Inset element: the reverse — lighter BOTTOM lip (e.g. `", .num .example "0 -2px 0 hsla(0,0%,100%,.15)", .text "`) + dark inset shadow at TOP (e.g. `", .num .example "inset 0 2px 2px hsla(0,0%,0%,.1)", .text "`). Any element mixing both conventions (light top AND light bottom, or shadows on four sides), or two components lit from different directions on one screen = fail. This rule judges a shadow where the picked look uses one `[derived]`: with no look named, a card at rest takes none (", .ref .DEPTH_3, .text ") and a button is set apart by its fill (", .ref .DEPTH_4, .text "); that is not the flat case of the rungs below, and a screen that draws no shadow and no edge highlight has no instance of this rule."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " In a look that raises its buttons `[derived]`, a \"Create Account\" button with no edge treatment at all — flat color, no shadow — ambiguous whether it is pressable; one card on the screen lit from above while its sibling appears lit from the side."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Where the picked look raises them `[derived]`, buttons uniformly get a lighter top edge (`inset 0 1px 0 <lighter>`) plus a small below-shadow (`0 1px 3px`); a \"Drag and drop to upload\" well gets the inverse (`0 -2px 0 <light>` lip + `inset 0 2px 2px` top shadow) — a single sun over the whole interface."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-08 (p.173 blue-door raised panel; p.174 grey-cabinet inset panel; pp.176–178 button/well build-ups)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗ anchor:" [.text " no edge treatment on any raised/inset element (flat color, no shadow — pressability ambiguous), OR elements mix both conventions (light top AND light bottom, or shadows on all four sides) ", .source "*(source: Refactoring UI #25 p.173–174 — the ✗ flat \"Create Account\" button + mixed-convention fail)*", .text "."],
      .rung false 2 "2" [.text " — edge treatments exist but ", .num .rung "≥2", .text " components on the same screen imply DIFFERENT light directions (one lit from above, a sibling from the side/below) ", .source "*(source: Refactoring UI #25 p.173 \"single light source rule\")*", .text "."],
      .rung false 3 "3" [.text " — treatments exist and mostly agree on a direction, but ", .num .rung "≥1", .text " element is backwards for its intended depth (dark top / light bottom on a raised element) ", .source "*(source: Refactoring UI #25 rung-3 — wrong-direction edge treatment)*", .text "."],
      .rung false 4 "4" [.text " — every treated element's direction is correct (raised: lighter top + dark shadow below only; inset: lighter bottom lip + dark inset top shadow), but ", .num .rung "≥1", .text " primary pressable control still carries zero cue ", .source "*(source: Refactoring UI pp.173–178; Krug p.187 \"affordances are the last thing you should hide\")*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " correct light-top/dark-below for raised (inverse for inset) applied on every raised/inset element AND every pressable control carries ", .val .depthCuesPerControl 0 [.sep "≥", .num 0], .text " depth cue — even if the treatments are subtle/easy to miss ", .source "*(source: Refactoring UI #25 rung 5–6)*", .text "."],
      .rung false 6 "6–7" [.text " — cues are clearly perceptible (edge highlight visible against the face at ", .num .rung "100%", .text " zoom; shadow offset ", .num .rung "≥1px", .text ") and consistent with one implied light direction across every component on the screen ", .source "*(source: Refactoring UI #25 rung 7–8 — perceptible, correctly-directioned, consistent implied light source)*", .text "."],
      .rung false 8 "8" [.text " — + a box-shadow/border-value audit shows zero exceptions product-wide: all drop shadows positive-Y, all highlights top-edge (or exact inverse on inset), no four-side shadows anywhere ", .source "*(source: Refactoring UI #25 Measure — inspect box-shadow/border values across the whole UI)*", .text "."],
      .rung false 9 "9" [.text " — + raised AND inset grammars both present where apt (buttons vs wells/inputs), each built with the paired two-part treatment (highlight + shadow), matching the p.", .num .source "176–178", .text " build-ups ", .source "*(source: Refactoring UI pp.176–178 button/well worked examples)*", .text "."],
      .rung false 10 "10 — ✓ anchor:" [.text " matches the ✓ button/well pair exactly — lighter top inset-highlight + small dark below-shadow for raised, lighter bottom lip + dark inset top shadow for recessed — one light direction across the entire product, with no photo-realism creep (real-world cues borrowed, not imitated) ", .source "*(source: Refactoring UI #25 rung 9–10; restraint clause p.179)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — per Refactoring UI's weight line (specific depth-cue technique; less relevant to purely flat designs, which route to ", .ref .DEPTH_3, .text ")."] } ]
  gap := [""]
}

def DEPTH_2 : Rule := {
  id := .DEPTH_2
  title := "Shadow scale maps to intentional elevation"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Define a fixed ", .val .depthShadowScaleSteps 0 [.num 0, .sep "–", .num 1], .text " step shadow scale: tight = barely raised (buttons), medium = floating (dropdowns), large diffuse = commanding (modals). Rich elevation combines TWO shadows — a soft offset cast + a tight dark ambient-occlusion shadow that fades as elevation rises. On an app screen `[derived]` the scale covers the layers that carry a shadow: with no look named it starts at the first layer that floats, and a card and a button at rest are not on it (", .ref .DEPTH_3, .text "). A soft shadow on a light ground is black or ink at ", .val .depthSoftShadowAlpha 0 [.num 0, .sep " to ", .num 1, .sep "%"], .text " alpha per layer `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.180 — elevation is an attention lever, so it must map to intended prominence, not per-component whim. Two-part model, pp.186–187. Elevation tuning, pp.188–189. Credit: some checks adapt unslop by Damir Sokolovsky (CC BY ", .num .source "4.0", .text ")."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Token audit: ", .val .depthShadowStepsMin 0 [.sep "≥", .num 0], .text " distinct steps with strictly increasing blur-radius + offset (e.g. `", .num .example "0 1px 3px", .text "` → `", .num .example "0 4px 6px", .text "` → `", .num .example "0 10px 24px", .text "` → `", .num .example "0 15px 35px", .text "`); buttons/small controls on the smallest step, dropdowns mid, modals largest. Two-part shadows: the ambient (second, tighter) shadow's opacity/size DECREASES as the direct shadow's elevation increases across the scale — a constant ambient value across all steps fails. This rule judges a shadow where the picked look uses one `[derived]`: with no look named, a card and a button at rest take none (", .ref .DEPTH_3, .text "); the scale then starts at the first layer that floats (a menu, a dialog, a dragged item), and the rungs below read their count of steps and \"buttons/small controls smallest\" on the layers that carry a shadow. Soft shadows `[derived]`: read the alpha of each layer of each soft shadow token on a light ground; a layer above ", .val .depthSoftShadowAlphaMax 0 [.num 0, .sep "%"], .text " = flag. A hard offset shadow that the look names is outside this test."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Buttons, dropdown menus, AND modal dialogs all sharing one identical `box-shadow: 0 4px 6px hsla(0,0%,0%,.1)` — a modal reads as \"floaty\" as a small button."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A 5-step scale (`0 1px 3px` → `0 15px 35px`) assigned by prominence; where the picked look raises its cards `[derived]`, a rich elevated card combines `0 4px 6px hsla(0,0%,0%,.07)` (direct) + `0 5px 15px hsla(0,0%,0%,.06)` (ambient), and at higher elevation steps the ambient component is reduced to near-invisible."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-09 (p.180 elevation diagram; pp.181–183 shadow tiers + 5-step scale bar; pp.186–189 two-shadow card + ambient-shrinks-with-height scale)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗ anchor:" [.text " one identical shadow value shared by every elevated element (buttons, dropdowns, modals alike) regardless of prominence — the single `", .num .example "0 4px 6px", .text "` everywhere ", .source "*(source: Refactoring UI #26 p.180 — the ✗ shared-shadow case)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "2", .text " distinct shadow values exist, assignment per-component whim (same element class lands on different steps, or a dropdown out-shadows a modal) ", .source "*(source: Refactoring UI #26 rung-3 — some tiering but not matched to importance)*", .text "."],
      .rung false 3 "3" [.text " — ", .num .rung "2–3", .text " distinct steps with strictly increasing blur/offset, assignment mostly matching prominence but ", .num .rung "≥1", .text " inversion remains ", .source "*(source: Refactoring UI #26 rung-3; p.180 elevation-as-attention mechanism)*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "≥4", .text " distinct shadow tokens with strictly increasing blur-radius AND offset exist in the token file, but ", .num .rung "≥1", .text " element-to-step assignment inversion remains on screen ", .source "*(source: Refactoring UI #26 Measure — audit the shadow-token scale for ≥4 strictly-increasing steps)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .depthShadowStepsMin 0 [.sep "≥", .num 0], .text "-step strictly-increasing scale AND roughly-correct assignment (buttons/small controls smallest, dropdowns/popovers mid, modals largest — zero inversions), even if not fine-tuned ", .source "*(source: Refactoring UI #26 rung 5–6, pp.181–183)*", .text "."],
      .rung false 6 "6" [.text " — + no per-component ad-hoc shadow values outside the token scale anywhere on the screen (every box-shadow resolves to one of the defined steps) ", .source "*(source: Refactoring UI #26 \"fixed set of shadows\" system audit, pp.181–183)*", .text " `", .num .example "[derived: Refactoring UI #26 + #9-style token-audit form]", .text "`."],
      .rung false 7 "7" [.text " — + rich-elevation elements (cards/modals) combine the TWO-part shadow: a soft large-offset large-blur cast shadow + a tight dark low-offset ambient shadow ", .source "*(source: Refactoring UI pp.186–187 two-shadow model)*", .text "."],
      .rung false 8 "8" [.text " — + the ambient component's opacity/size decreases across at least the adjacent steps where elevation rises (not constant scale-wide) ", .source "*(source: Refactoring UI pp.188–189 — ambient shadow \"slowly disappears\" with height)*", .text "."],
      .rung false 9 "9" [.text " — full ", .num .rung "4–5", .text "-step scale correctly assigned per element type AND ambient strictly decreases across every step, near-invisible at the top step ", .source "*(source: Refactoring UI #26 rung 7–8; pp.188–189)*", .text "."],
      .rung false 10 "10 — ✓ anchor:" [.text " matches the ✓ examples — each element class on its correct step, the two-shadow \"Agile Mornings\"-class card technique executed, ambient tuned per elevation step across the whole scale ", .source "*(source: Refactoring UI #26 rung 9–10, pp.186–189)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — per Refactoring UI's weight line (system-level consistency check, shadows only)."] } ]
  gap := [""]
}

def DEPTH_3 : Rule := {
  id := .DEPTH_3
  title := "Flat designs still need depth cues"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Even without shadows: lighter-than-background reads raised, darker reads inset; cross-boundary overlaps create layering cheaply, and a hard-edged zero-blur offset shadow does so only when the picked look names it (", .ref .CRAFT_11, .text ") `[derived]`. \"Flat\" never excuses zero perceptible layering."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.191 — lightness alone carries the z-axis, so flat systems keep depth via color relations. Solid shadows, p.192. Overlap, p.194; overlapping photos need an invisible border in the background colour so a gap remains between images (p.196)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Flat-raised elements: background HSL lightness strictly HIGHER than the page background (not merely a different hue with no lightness relation); flat-inset: strictly lower. Solid shadows: blur-radius exactly `", .val .depthSolidShadowBlur 0 [.num 0], .text "` with a small positive vertical offset only (e.g. `", .num .example "0 3px 0", .text "`). Bridging cards: the card's bounding box (via negative margin, e.g. `margin-bottom: -", .num .example "60px", .text "`) actually crosses the boundary line between the two background colors, not fully contained in one section. Overlapping avatars/photos: each carries a border matching the page background (e.g. `border: ", .num .example "4px", .text " solid #FFFFFF`). The picked look sets how a card shows its edge `[derived]`: a lightness step, a thin border, a soft shadow or a solid shadow (the card edge setting of ", .ref .CRAFT_11, .text " names the values); the app then uses ONE kind of edge on its cards (", .ref .XCON_1, .text "), and a card that follows the design lock is scored BY-DESIGN. With no look named, a card takes a thin border or a lightness step and no shadow at rest: a shadow is for a layer that floats (a menu, a dialog, a dragged item) `[derived]`. A border under a wide soft shadow on one box is two edges = flag."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"It's flat design\" excusing every panel and card flush against the page with zero lightness differentiation and zero shadow — one undifferentiated plane; touching same-tone avatar circles with no border merging into one blob."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The login card lighter than the page (raised), the secondary panel beneath it darker (receded), no shadow at all; cart rows with a crisp `0 3px 0 hsl(220,7%,83%)` solid shadow where the picked look names it; destination cards pulled up `-60px` to straddle the hero/page boundary; avatar circles with 4px background-colored borders."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-26 (p.190 flat social feed; p.191 lighter=raised/darker=receded; p.192 solid-shadow rows; pp.194–196 overlap + invisible-border pair)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗ anchor:" [.text " no lightness differentiation, no shadow, no overlap anywhere — every panel/card sits flush in one undifferentiated plane, justified by \"it's flat design\" ", .source "*(source: Refactoring UI #27 p.190 — the ✗ undifferentiated flat layout)*", .text "."],
      .rung false 2 "2" [.text " — minimal lightness differentiation attempted but too subtle to register as raised/inset, OR a solid shadow is attempted with the wrong blur/offset, OR a bridging element sits entirely within one background color with no crossing offset ", .source "*(source: Refactoring UI #27 rung-3; #28 rung-0/3)*", .text "."],
      .rung false 3 "3" [.text " — at least one flat depth technique (lightness, solid-shadow, or overlap) is correctly executed on SOME containers, but ", .num .rung "≥1", .text " panel/card still sits flush with zero perceptible cue ", .source "*(source: Refactoring UI #27 pp.190–192)*", .text "."],
      .rung false 4 "4" [.text " — the primary technique in use meets its individual threshold on most containers, but ", .num .rung "≥1", .text " violation remains somewhere on the surface: a wrong-direction lightness relation, a non-zero-blur \"solid\" shadow, an uncrossed boundary, or an unbordered overlapping avatar ", .source "*(source: Refactoring UI #27 rung-3–5; #28 rung-3)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every flat-raised element's background lightness is strictly HIGHER than the page background and every flat-inset strictly LOWER, AND every panel/card carries ", .val .depthCuesPerPanel 0 [.sep "≥", .num 0], .text " depth cue (lightness delta, cross-boundary overlap, or the edge that the picked look sets for a card, such as a thin border or, where it names one, a zero-blur solid shadow `[derived]`) — no flush undifferentiated container remains ", .source "*(source: Refactoring UI #27 rung 5–6 p.191; #28 rung 5–6 p.194)*", .text "."],
      .rung false 6 "6–7" [.text " — the cues in use are clearly perceptible (not subtle) and consistently applied product-wide; solid shadows where used are exactly zero-blur with a small positive vertical offset; overlaps where used measurably cross the background boundary ", .source "*(source: Refactoring UI #27 rung 7–8 p.192; #28 rung 7–8 p.194)*", .text "."],
      .rung false 8 "8" [.text " — overlapping avatars/photos consistently carry background-matching borders preventing edge-clash, AND bridging cards produce a clear, deliberate straddle of the boundary rather than a barely-visible one ", .source "*(source: Refactoring UI #28 rung 7–8 p.196)*", .text "."],
      .rung false 9 "9" [.text " — all applicable techniques (lightness, overlap, and the solid shadow where the picked look names it) are combined where each is apt, each independently meeting its rung-", .num .marker "8", .text " bar with zero exceptions across the surface ", .source "*(source: Refactoring UI #27+#28 rung 9–10)*", .text " `", .num .example "[derived: Refactoring UI #27 + #28 combined]", .text "`."],
      .rung false 10 "10 — ✓ anchor:" [.text " matches the ✓ examples exactly — the login card lighter/raised against a darker secondary panel via lightness alone with no shadow; cart rows with a crisp zero-blur `", .num .example "0 3px 0", .text "` solid shadow where the picked look names it; destination cards at `margin-bottom:-", .num .rung "60px", .text "` visibly straddling the hero/page boundary; avatar circles with a clean ", .num .rung "4px", .text " background-matching border ", .source "*(source: Refactoring UI #27 rung 9–10 p.191–192; #28 rung 9–10 p.194–196)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface (e.g. the product uses a realistic shadow system instead — per Refactoring UI, apply whichever depth technique is present). On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — experts mark both source techniques low-med (RU #27, #28); rounded to med here since this entry merges both, noted."] } ]
  gap := [""]
}

def DEPTH_4 : Rule := {
  id := .DEPTH_4
  title := "Depth cues are information; strip only with a replacement, add only where apt"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Bevels/shadows/borders historically encode \"pressable / typeable / in front\" — flattening that removes the cue without another signal removes information; conversely, heavy metaphor/skeuomorphism that adds no functional information is noise, and the interface must never bend to preserve a metaphor's logic."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Krug, p.188, p.187 — the texture WAS the signal of what is clickable. About Face: \"Never bend your interface to fit a metaphor.\" (p.304) — the Magic Cap system forced users to walk through the rooms of a virtual house to reach a card game purely to obey its metaphor (p.303); \"3D rendering that doesn't add information\" is a named visual-noise form (p.423). The book's own dated-mechanism caveat yields the surviving general rule: signal interactivity by SOME visual means, whatever the era's style (flattening trends)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " For each control class on the screen (button / input / disabled item / plain text), ", .val .depthDistinguishingDimensions 0 [.sep "≥", .num 0], .text " styling dimension (fill, border, shadow, color, weight) differs from every OTHER class — two classes visually identical = affordance stripped (KR p.", .num .source "187", .text " test; see ", .ref .AFFORD_3, .text "). For each skeuomorphic/metaphoric element: count steps to use it vs a plain non-metaphoric equivalent — MORE steps, or a physical rendering that informs nothing = metaphor cost; also count navigational paths gated behind maintaining the metaphor's internal consistency. Decoration check `[derived]`: glass and blur used as decoration (not to mark a layer: ", .ref .DEPTH_5, .text ") add no information = flag on an app screen, unless the design lock names them (the glass setting of ", .ref .CRAFT_11, .text " gives their values); a glow or a coloured halo around an element fails there unless the design record picks the glow setting (", .ref .CRAFT_11, .text "), and then it stands only under the elements that setting names (the soft dark shadow that keeps a text readable on a photograph is the technique of ", .ref .COLOR_9, .text ", and the ring that marks a focused control is the state mark of ", .ref .FEED_7, .text ": neither is such a glow), and so does a gradient fill on a text (", .ref .CRAFT_5, .text " holds this rule and its one case apart, the shimmer of a working label); a cue of depth stands where it clarifies a state or a level. A blurred field of brand-hued blobs behind the content = flag unless the record picks the colour field setting; a drawn object in a hero = flag unless the record picks the illustration setting (", .ref .CRAFT_11, .text "). A setting the record does not pick opens nothing."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A flat redesign leaving buttons, section headings, and disabled items all as plain gray text with no fill/border/weight difference; a note app rendering a 3D wooden desk whose drawers add two drag gestures to every note retrieval. A stock table on frosted glass panels, with a glow behind every card and a headline filled with a gradient, none of them named in the record."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Flat but differentiated — solid fill for buttons, weight for headings, reduced opacity for disabled; the same notes as a plain searchable flat list, retrieval one tap away. Where the record picks the glow setting as lit, one glow in its own hue under the one main button."] },
    { kind := .crop, label := "Crop.",
      head := [.text " KR-03 (\"I'M A HEADING / I'M A BUTTON\" flat-ambiguity example, pp.186–188), AF-11 (Fig. 13-1 Magic Cap, p.303)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗ anchor:" [.text " ", .num .rung "≥2", .text " pairs of control classes on the screen are visually identical — buttons, headings, and disabled items all render as plain gray text with no distinguishing dimension at all ", .source "*(source: Don't Make Me Think #7 p.187–188 — the flat-redesign case)*", .text "."],
      .rung false 2 "2" [.text " — exactly one pair of control classes is visually identical (the rest collapse into sameness), OR a core task is gated behind metaphor navigation (the Magic Cap hallway class) ", .source "*(source: DMMT #7 rung-3 p.187; About Face p.303–304 Magic Cap)*", .text "."],
      .rung false 3 "3" [.text " — every control class has ", .num .rung "≥1", .text " differing dimension but distinctions are subtle enough a fast scan could still misclassify (e.g. disabled vs. active look too similar), AND/OR a metaphoric element constrains a feature's design without adding extra steps ", .source "*(source: DMMT #7 rung 5–6 p.187; About Face p.304 rung-3)*", .text "."],
      .rung false 4 "4" [.text " — control classes are confidently distinguishable at a glance (", .num .rung "1–2", .text " dimensions each), but ", .num .rung "≥1", .text " flattened element that lost a legacy cue (bevel/border/shadow) carries no replacement signal at all, OR task-path elements are still wrapped in non-informative ", .num .marker "3", .text "D/texture noise ", .source "*(source: DMMT #7 rung 7–8 p.187; About Face #5 p.423 needless-3D category)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every control class differs from every other class on ", .val .depthDistinguishingDimensions 0 [.sep "≥", .num 0], .text " styling dimension AND every flattened element that lost a legacy cue carries a replacement signal (fill, weight, opacity, color) AND no metaphoric element costs more steps than a plain non-metaphoric equivalent ", .source "*(source: DMMT #7 rung 5–6; About Face p.304 rung 5–6 \"meets the book's test\")*", .text "."],
      .rung false 6 "6–7" [.text " — differentiation uses a multi-dimensional treatment (fill+corner vs. bold+size vs. muted opacity) confidently readable at a glance product-wide; any lightweight metaphor present is genuinely apt (diegetic) and never bends function to fit it ", .source "*(source: DMMT #7 rung 9–10 p.187–188; About Face p.304 rung 7–8)*", .text "."],
      .rung false 8 "8" [.text " — zero non-informative ", .num .marker "3", .text "D/texture rendering anywhere on the surface (nor glass or blur as decoration that no lock line names, nor a glow that the picked glow setting does not name `[derived]`), even decorative uses outside the task path ", .source "*(source: About Face #5 p.423 rung 7–8 — \"0 categories present\")*", .text "."],
      .rung false 9 "9" [.text " — every control class carries a distinct, multi-dimensional treatment with zero ambiguity anywhere AND zero navigational path is gated behind any metaphor's internal consistency ", .source "*(source: DMMT #7 rung 9–10; About Face p.304 rung 9–10)*", .text " `", .num .example "[derived: DMMT #7 + About Face p.304 combined]", .text "`."],
      .rung false 10 "10 — ✓ anchor:" [.text " matches the ✓ examples — flat but clearly differentiated (solid fill for buttons, weight for headings, reduced opacity for disabled) AND the notes rendered as a plain searchable flat list, retrieval one tap away, with zero non-informative ", .num .marker "3", .text "D/texture anywhere ", .source "*(source: DMMT #7 rung 9–10 p.187–188; About Face p.304 rung 9–10; About Face #5 rung 9–10)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — experts disagree: Krug marks the affordance-stripping test high (\"directly gates whether clickability is even possible\"); About Face marks metaphor restraint med (rare in modern flat UI). Majority-of-substance goes to the affordance half, which carries 6 of this entry's 10 points — noted."] } ]
  gap := [""]
}

def DEPTH_5 : Rule := {
  id := .DEPTH_5
  title := "Overlays sit above — and must look like it"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Anything floating (popover, menu, tooltip, dialog) must read unambiguously as the top layer: an elevation step from the shadow scale, one flat dim of ", .val .depthModalDim 0 [.num 0, .sep " to ", .num 1, .sep "%"], .text " black or ink where modal (a panel beside the page that blocks nothing takes no scrim `[derived]`), a crisp boundary from the content beneath."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.180 — modal-class elements take the largest, most diffuse shadow because elevation signals attention priority (pp.180–184). Universal Principles, figure-ground, p.96 — an overlay whose layer status is ambiguous alternates figure/ground and confuses. Designing Interfaces' spotlight approach foregrounds by receding the rest: dim everything except the pointed-at content (Data Spotlight, Ch.9). The strength of the dim and the panel with no scrim follow taste-skill and the skills of Emil Kowalski."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Every overlay carries the TOP elevation token of the shadow scale (or a scrim/dim where modal) — never a card-level shadow; two simultaneously-open floating surfaces never share ambiguous equal elevation (z-order + shadow step differ, or only one is open at a time); the overlay's boundary remains legible against every page region it can appear over (figure-ground stable per UP p.", .num .source "96", .text " cues: bounded shape, nearer implied depth, ground continuing behind it). `[derived]` A modal backdrop is one flat dim of ", .val .depthModalDim 0 [.num 0, .sep " to ", .num 1, .sep "%"], .text " black or ink. A side panel that leaves the page usable takes no scrim: a scrim over a page that stays usable = flag. A blur behind a modal is not decided here."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A popover with the same card-level `0 4px 6px` shadow as the content beneath, visually merging into the page; two panels at equal elevation fighting for front-most. A filter drawer that greys out the list it filters; a modal over a faint dim."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The popover at the top shadow step (`0 15px 35px`-class) with the page dimmed behind it when modal; only one floating layer at a time, or clearly distinct elevation steps. A modal over a 40% dim; the filter drawer beside a live list."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-09. Occlusion/collision rules → dialogs-popovers-overlays.md ", .ref .DLG_7, .text "."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗ anchor:" [.text " ", .num .rung "≥1", .text " overlay shares the same shadow value as content cards beneath it — no elevation differentiation, it merges into the page ", .source "*(source: Refactoring UI p.180 elevation-as-attention mechanism — the ✗ popover-merges case)*", .text "."],
      .rung false 2 "2" [.text " — the overlay is elevated above cards but sits on a mid-scale shadow step rather than the top one, AND/OR no modal in the product carries a scrim ", .source "*(source: Refactoring UI p.180–184; the ✗ two-panels-equal-elevation case)*", .text "."],
      .rung false 3 "3" [.text " — some overlays reach a distinguishable elevation, but ", .num .rung "≥1", .text " floating surface still ties/collides with another at equal elevation + z-order ", .source "*(source: Universal Principles p.96 unstable figure-ground pattern; the ✗ equal-elevation collision)*", .text "."],
      .rung false 4 "4" [.text " — every modal dims/scrims the page behind it and overlays sit visibly above cards, but the TOP shadow-scale step is not consistently used (a mid-scale step still appears on some overlays) ", .source "*(source: Refactoring UI p.180–184 scale-assignment logic)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every floating surface (popover/menu/tooltip/dialog) carries the TOP elevation token of the scale (or a scrim where modal) AND no two floating surfaces are ever simultaneously open at the same z-order + shadow step *(source: Refactoring UI p.", .num .source "180", .text " rung ", .num .marker "5–6", .text "; ", .ref .DEPTH_5, .text " objective test)*."],
      .rung false 6 "6–7" [.text " — + the overlay's boundary satisfies ", .num .rung "≥2", .text " of the figure-ground cues (bounded shape, nearer implied depth, ground continuing behind it) over most page regions it can appear on ", .source "*(source: Universal Principles p.96 rung 5–6 — \"the book's own test threshold\")*", .text "."],
      .rung false 8 "8" [.text " — + the boundary satisfies all ", .num .rung "3", .text " figure-ground cues over EVERY region the overlay can appear on, verified via a quick recall/attention check (the overlay is what a viewer names first) ", .source "*(source: Universal Principles p.96 rung 7–8)*", .text "."],
      .rung false 9 "9" [.text " — every modal scrims consistently, zero equal-elevation collisions occur anywhere, the top elevation token is applied product-wide, and the figure-ground boundary is fully stable across all ", .num .rung "3", .text " cues everywhere ", .source "*(source: Refactoring UI p.180–184 + Universal Principles p.96 rung 9–10)*", .text " `[derived: Refactoring UI + Universal Principles combined]`."],
      .rung false 10 "10 — ✓ anchor:" [.text " matches the ✓ examples exactly — the popover sits at the top shadow step with the page dimmed behind it when modal, only one floating layer is open at a time (or clearly distinct elevation steps when more than one is), and the boundary stays legible with a fully stable figure-ground relationship over every region it can cover ", .source "*(source: Refactoring UI p.180–184 rung 9–10; Universal Principles p.96 rung 9–10)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Refactoring UI's shadow-scale weight line and Universal Principles' figure-ground weight line both med; no disagreement."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "depth-shadow-light.md"
  blocks := [prose1, .rule DEPTH_1, .rule DEPTH_2, .rule DEPTH_3, .rule DEPTH_4, .rule DEPTH_5] }

end DesignRules.Lib.DepthShadowLight
