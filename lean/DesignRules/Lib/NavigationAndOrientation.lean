import DesignRules.Basic

/-! The rule file `navigation-and-orientation.md` as source. -/

namespace DesignRules.Lib.NavigationAndOrientation
open DesignRules

def prose1 : Block := .prose [
  [.text "# Navigation & Orientation"],
  [],
  [.text "Where am I, what is this, where can I go. Pillars: 2, 3, 4."],
  [],
  [.text "---"],
  [],
  []
]

def NAV_1 : Rule := {
  id := .NAV_1
  title := "Every screen answers the trunk-test questions at a glance"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Any screen, reached from anywhere, instantly answers: what system is this (site ID)? what screen am I on (page name)? what are the main sections? what are my options here? where am I (\"you are here\")? how do I search? A home surface additionally answers what the thing IS and why be here."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Krug, trunk test, pp.112–113. Mechanism — the test must run at a blur, not scrutiny, p.113."],
      .bullet [.text "Krug, big picture, p.115, p.124. Mechanism: clarity has no internal champion, so insiders cannot grade it."],
      .bullet [.text "Krug, self-evidence (first law), p.29; the neighbor test — a cold viewer could look at your Home page and say what kind of site it is (p.29). Mechanism: each unresolved \"what is this?\" fills a thought balloon; small hesitations compound into fatigue and abandonment."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Perform the book's procedure: screenshot a page reached mid-flow (not home), view it blurred/at arm's length, and time locating each of: Site ID, Page name, Sections, Local nav, \"You are here\" indicator, Search — each must be locatable in ", .val .navLocateSeconds 0 [.sep "≤", .num 0], .text " seconds of blurred viewing; failing items are the defects. Home: a zero-context viewer, shown only the above-the-fold hero, states what the product does within ", .val .navHeroNamingSeconds 0 [.num 0], .text " seconds — any hedge, guess, or \"I'm not sure\" = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A deep settings pane showing only a back arrow and controls — no product identity, no title, no breadcrumb — so a user arriving via deep link cannot tell what product they're in; a homepage hero reading only \"Reimagine what's possible\" over an abstract gradient."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The pane keeps the persistent header (logo + name), titles itself \"Settings > Notifications,\" and highlights \"Notifications\" in the settings nav; the hero names the product category in plain words."] },
    { kind := .crop, label := "Crop.",
      head := [.text " KR-04, KR-06."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — zero trunk-test items locatable at a blur, AND a cold-viewer cannot state page identity even unblurred ", .source "*(source: Krug #1 \"0\" p.29 self-evidence; Krug #11 \"0\" p.112–113 trunk test — the settings sub-page case)*", .text "."],
      .rung false 1 "1" [.text " — ", .num .rung "1–2", .text " trunk-test items locatable blurred; a lost user arriving mid-flow still can't orient ", .source "*(Krug #11 \"3\")*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "3", .text " items locatable, but Site ID or Page name itself is one of the missing/unlocatable ones ", .source "*(Krug #11 \"3\"; #1 \"3\" — wrong/no-guess)*", .text "."],
      .rung false 3 "3" [.text " — Site ID + Page name locatable blurred; Local nav or \"You are here\" is weak/missing; home hero (if present) only vague/generic category ", .source "*(Krug #11 \"5–6\"; #18 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "5", .text " of ", .num .rung "6", .text " items locatable blurred (only Search or one minor item absent/slow); cold viewer names identity correctly but hesitantly ", .source "*(Krug #11 \"7–8\"; #1 \"5–6\")*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " all applicable trunk-test items (Site ID, Page name, Sections, Local nav, \"You are here\", Search) locatable ", .val .navLocateSeconds 0 [.sep "≤", .num 0, .sep "s"], .text " blurred; home hero states product category and a ", .val .navHeroNamingSeconds 0 [.num 0, .sep "s"], .text " viewer answers, with some hesitation ", .source "*(Krug #11 \"9–10\" floor; #18 \"5–6\")*", .text "."],
      .rung false 6 "6" [.text " — as ", .num .marker "5", .text " + cold-viewer states identity instantly, zero hedge ", .source "*(Krug #1 \"7–8\")*", .text "."],
      .rung false 7 "7" [.text " — as ", .num .marker "6", .text " + big-picture hero states the specific function, not just category ", .source "*(Krug #18 \"7–8\")*", .text "."],
      .rung false 8 "8" [.text " — as ", .num .marker "7", .text " + every located item was found from overall appearance alone (position/shape/size), no text legibility needed ", .source "*(Krug #11 mechanism p.113 — \"relying solely on the overall appearance of things\")*", .text "."],
      .rung false 9 "9" [.text " — as ", .num .marker "8", .text " + cold-viewer states identity+purpose in one sentence, instantly, zero hesitation ", .source "*(Krug #1 \"9–10\")*", .text "."],
      .rung false 10 "10" [.text " — ✓ full trunk test passes at blur with zero exceptions, AND home hero passes the ", .val .navHeroNamingSeconds 0 [.num 0, .sep "s"], .text " zero-hedge naming test ", .source "*(Krug #1 \"9–10\"; #11 \"9–10\"; #18 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Krug #1 \"ultimate tie breaker\", #11 trunk test, #18 big picture: all rated high; unanimous."] } ]
  gap := ["", ""]
}

def NAV_2 : Rule := {
  id := .NAV_2
  title := "Nav elements must earn their place"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A wayfinding element belongs only if it answers \"where am I / where can I go\" better than its absence; more nav chrome than destinations is clutter."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Designing Interfaces, p.194. The pattern's own Use-When is the earn-your-place test: breadcrumbs matter because global navigation alone cannot show where you are when \"the hierarchy is too deep or large\" (p.194). Mechanism: each wayfinding pattern is justified by a condition (depth, abrupt entry) — absent the condition, the element is pure weight; ", .ref .DENS_3, .text "'s subtraction audit applies to chrome."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count wayfinding affordances vs distinct reachable destinations/levels on the screen; remove-test each nav element — zero orientation loss = cut it. Conversely, any screen at ", .val .navWayfindingDepth 0 [.sep "≥", .num 0], .text " levels of navigational depth (or reached via search/filter/deep-link) must carry ", .val .navWayfindingMin 0 [.sep "≥", .num 0], .text " wayfinding element resolving to a clickable ancestor chain — zero such elements on a ", .val .navWayfindingDepth 0 [.sep "≥", .num 0], .text "-level-deep screen = fail (p.", .num .source "194–195", .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A breadcrumb, a section tab bar, AND a sidebar all encoding the same two levels of a shallow app — three mechanisms doing one job; meanwhile a filter-reached detail page four levels deep shows only its own title."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One mechanism per orientation job: the shallow app keeps only its tab bar; the deep detail page shows `Home / Settings / Notifications / Email` as clickable links."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-13."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a ", .val .navWayfindingDepth 0 [.sep "≥", .num 0], .text "-level-deep (or search/filter-reached) screen has zero wayfinding element, AND/OR ", .num .rung "≥2", .text " redundant mechanisms encode the same levels (breadcrumb + tab bar + sidebar for two levels) ", .source "*(source: Designing Interfaces #1 \"0\" p.194 — the settings sub-page ✗)*", .text "."],
      .rung false 2 "2" [.text " — a wayfinding element exists on deep screens but doesn't resolve to a clickable ancestor chain (static text only, e.g. \"Settings > Notifications\" unlinked) ", .source "*(DI #1 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — breadcrumb/equivalent present + clickable at every ", .val .navWayfindingDepth 0 [.sep "≥", .num 0], .text "-level-deep node, resolving to real ancestors, but the current level isn't visually distinguished from them; exactly one nav mechanism is still cuttable with zero orientation loss ", .source "*(DI #1 \"5–6\" objective floor)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " breadcrumb/equivalent present + clickable at every qualifying deep screen, resolving to real ancestors; zero remaining nav elements survive the remove-test as redundant ", .source "*(DI #1 \"5–6\")*", .text "."],
      .rung false 6 "6" [.text " — as ", .num .marker "5", .text " + breadcrumb is prominent, not buried ", .source "*(DI #1 \"7–8\")*", .text "."],
      .rung false 7 "7" [.text " — as ", .num .marker "6", .text " + current level visually distinguished from clickable ancestors (non-link styling, weight/color difference) ", .source "*(DI #1 \"7–8\")*", .text "."],
      .rung false 8 "8" [.text " — as ", .num .marker "7", .text " + breadcrumb is a first-class, prominent component integrated with search/filter state, so search-reached deep pages still show the full ancestor slice ", .source "*(DI #1 \"9–10\")*", .text "."],
      .rung false 10 "10" [.text " — ✓ matches the B&H Photo standard: prominent, clickable, distinguished breadcrumb on every qualifying screen including search-reached ones, zero redundant mechanisms anywhere ", .source "*(DI #1 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Designing Interfaces #1: med (\"matters only once depth ≥3\"); sole source."] } ]
  gap := [""]
}

def NAV_3 : Rule := {
  id := .NAV_3
  title := "Group destinations; structure choice"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Many destinations → labeled clusters revealed progressively (fat menus/sections), never one flat run; overwhelming option sets get structuring facets. Mechanics in ", .ref .GEST_6, .text ", ", .ref .DENS_1, .text "/", .num .marker "2", .text "; nudge framing (structured choices) in ", .ref .HIER_9, .text ". The navigation of an app `[derived]`: at most ", .val .navAppTopItems 0 [.num 0], .text " top-level items; breadcrumbs from ", .val .navWayfindingDepthApp 0 [.num 0], .text " levels down; one pattern per level (never tabs, a side bar and a bottom bar mixed at one level), in a placement that does not change by page type; a side bar only from ", .val .navSideBarMinWidth 0 [.num 0, .sep "px"], .text " of width; each item carries an icon AND a visible text label (the tooltip that ", .ref .DENS_8, .text " accepts for an icon-only control is not enough for a navigation item), except on a bottom bar whose design record picks \"current only\" in the Bottom bar labels setting; a top-level label is one plain noun that never wraps, and a collapsed navigation keeps the main action in view; dangerous actions (delete, log out) sit away from the destinations."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Laws of UX, progressive disclosure, p.116 — Stripe's hover-menus let users scan and find what matters without digging through a mountain of content (p.116)."],
      .bullet [.text "Laws of UX, chunking mechanism, p.36 — grouping cues, not item caps, make dense sets scannable (pp.36–37)."],
      .bullet [.text "Universal Principles, structured choices/nudge, p.170; a long undifferentiated option list must be filterable/browsable by a structuring facet rather than presented flat (the book's Netflix Structured Choices example, p.170)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " ", .ref .GEST_6, .text "'s grouped-run check; top-level visible items materially fewer than total reachable items (", .ref .DENS_1, .text ") — sub-items reached via a single additional interaction (hover/expand), ", .val .navTopCategories 0 [.sep "≤~", .num 0], .text " top-level categories visible by default; every group of ", .val .navGroupCueItems 0 [.sep "≥", .num 0], .text " related items carries a visible grouping cue (heading, divider, or ", .val .navGroupSpacingRatio 0 [.sep "≥", .num 0, .sep ".", .num 1, .sep "×"], .text " inter-group spacing vs within-group; an app screen is written at ", .val .spaceGroupRatio 0 [.num 0, .sep ":", .num 1], .text ": ", .ref .SPACE_4, .text " `[derived]`); long option sets expose a structuring facet, not one flat list. `[derived]` App reading: more than ", .val .navAppTopItems 0 [.num 0], .text " top-level items in the navigation of an app = flag; a screen ", .val .navWayfindingDepthApp 0 [.num 0], .text " or more levels deep with no breadcrumb = fail (", .ref .NAV_9, .text "); two navigation patterns at one level, or a navigation that moves between page types = fail (", .ref .NAV_4, .text "); an item with an icon and no label = fail, except on a bottom bar whose record picks \"current only\": there the current item always shows its label, and each icon shown without its label is one of the closed set ", .ref .DENS_8, .text " names (home, search, back, close, hamburger), any other = flag; by default every item of a bottom bar shows its label; a destructive action or log out placed among the destinations = flag. `[derived]` Labels and widths: each top-level label is ", .val .navLabelWords 0 [.num 0], .text " word and stays on one line at ", .val .navLabelLineWidth 0 [.num 0, .sep "px"], .text "; at ", .val .navTabletWidths 0 [.num 0, .sep " and ", .num 1, .sep "px"], .text " the header shows the logo, the main action and a menu button of ", .val .spaceTouchFloor 0 [.num 0, .sep "px"], .text "; at ", .val .navPhoneWidth 0 [.num 0, .sep "px"], .text " no navigation or tab row scrolls sideways: the navigation becomes a menu, and tabs shrink and truncate, their full name on hover, focus and tap (", .ref .TABLE_1, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " 40 sub-pages flatly listed in the main nav across every category simultaneously, no grouping, no hover-reveal. An app with tabs, a side bar and a bottom bar at one level, nine icon-only items, and \"Delete workspace\" between two destinations. A tab row that scrolls sideways at 375; a tablet header with only the logo and the menu."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " 6 labeled categories, sub-items revealed on hover/expand — same 40 destinations, now staged and chunked. An app with a side bar of 5 items, each an icon with its label, breadcrumbs on the third level, and log out in the account menu. On the phone a menu grid; \"Book\" beside the menu button."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-05, LU-20."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a primary nav/toolbar flatly lists all reachable items (e.g. ", .num .example "40", .text " sub-pages) simultaneously with no grouping or hover-reveal, AND a dense region (", .val .navGroupCueItems 0 [.sep "≥", .num 0], .text " related items) has zero grouping cue ", .source "*(source: Laws of UX #26 \"0\" p.116; Laws of UX #6 \"0\" — \"a genuine wall of controls\")*", .text "."],
      .rung false 2 "2" [.text " — some grouping exists but top-level item count is still ", .num .rung ">10", .text " always-visible with only partial deferral of sub-items; grouping cues inconsistent across sections ", .source "*(Laws of UX #26 \"3\"; #6 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — top-level exposes only ", .val .navTopCategories 0 [.sep "≤~", .num 0], .text " categories by default, sub-items reached via one additional interaction, but ", .num .rung "≥1", .text " group cue is missing/weak, or a ", .val .navFacetSetSize 0 [.sep "≥", .num 0], .text "-item option set has only a search box, not a structuring facet ", .source "*(Laws of UX #26 \"5–6\"; #6 \"5–6\"; Universal Principles Nudge \"3\")*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .navTopCategories 0 [.sep "≤~", .num 0], .text " top-level categories visible by default, deeper sub-items deferred via one interaction (hover/click-expand); every group of ", .val .navGroupCueItems 0 [.sep "≥", .num 0], .text " related items carries a visible grouping cue (heading, divider, or ", .val .navGroupSpacingRatio 0 [.sep "≥", .num 0, .sep ".", .num 1, .sep "×"], .text " inter-group vs within-group spacing); any ", .val .navFacetSetSize 0 [.sep "≥", .num 0], .text "-item option set exposes a structuring facet ", .source "*(Laws of UX #26 \"5–6\"; #6 \"5–6\"; Universal Principles Nudge \"5–6\")*", .text "."],
      .rung false 6 "6" [.text " — as ", .num .marker "5", .text " + the reveal interaction is low-friction (hover, not a full page nav or multi-click) ", .source "*(Laws of UX #26 \"7–8\")*", .text "."],
      .rung false 7 "7" [.text " — as ", .num .marker "6", .text " + grouping cues are consistent and labeled across the whole surface, reflecting genuine semantic categories, not arbitrary chunks ", .source "*(Laws of UX #6 \"7–8\")*", .text "; in an app: ", .val .navAppTopItems 0 [.sep "≤", .num 0], .text " top-level items, one navigation pattern per level, each item with its icon and its label (on a bottom bar whose record picks \"current only\", the current item's label), labels of one word on one line, and no navigation or tab row that scrolls sideways on a phone ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — as ", .num .marker "7", .text " + the structuring facet covers the entire long set (not a partial filter) and the choice remains genuinely unrestricted (easy to browse/change) ", .source "*(Universal Principles Nudge \"7–8\")*", .text "; in an app: breadcrumbs from ", .val .navWayfindingDepthApp 0 [.num 0], .text " levels down, and no destructive action among the destinations ", .source "*([derived])*", .text "."],
      .rung false 9 "9" [.text " — as ", .num .marker "8", .text " + revealed sub-item menus are themselves organized/labeled, not a flat dump behind the trigger ", .source "*(Laws of UX #26 \"9–10\")*", .text "."],
      .rung false 10 "10" [.text " — ✓ matches the Stripe/Netflix standard: a small top-level set, hover reveals well-organized sub-menus, zero flat runs anywhere, structuring facets on every long list ", .source "*(Laws of UX #26 \"9–10\"; #6 \"9–10\"; Universal Principles Nudge \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — majority: Universal Principles Progressive Disclosure high, Universal Nudge (structured choices) high, Laws of UX Chunking high, vs Laws of UX #26 med and Designing Interfaces #11 med — noted disagreement, majority high."] } ]
  gap := ["", ""]
}

def NAV_4 : Rule := {
  id := .NAV_4
  title := "Persistent chrome, stable promise"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Global navigation recurs in the same place/style/item-set on every screen; ", .val .navUtilityCount 0 [.sep "≤", .num 0], .text " utilities; focused task flows (checkout/registration) are the stated exception. Full spec → ", .ref .XCON_7, .text "."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Krug, p.97 — Site ID, Sections, Utilities, Search — with the hard cap, p.101. Mechanism: recurrence in the same place/style is a stability promise — each unexplained shift forces re-orientation and erodes trust in the frame itself."] },
    { kind := .test, label := "Objective test.",
      head := [.text " ", .ref .XCON_7, .text "'s five-page diff: diff the nav's item set, position, and styling across ", .val .navDiffPageSample 0 [.sep "≥", .num 0], .text " representative pages (excluding declared checkout/registration exceptions) — zero unexplained differences allowed; count of persistent utility items ", .val .navUtilityCount 0 [.sep "≤", .num 0], .text "."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The main nav shows 8 utility links on the homepage but 5 different ones on the product page, with the logo moved from top-left to top-center."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The same 5 utility links, same logo position, same section list appear identically on every non-checkout page."] },
    { kind := .crop, label := "Crop.",
      head := [.text " KR-04."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — the nav's item set, position, or styling changes substantially across pages with no declared exception (logo moves, item count/set differs) ", .source "*(source: Krug #12 \"0\" p.101 — the 8-vs-5 utility links case)*", .text "."],
      .rung false 3 "3" [.text " — nav is mostly stable, but ", .num .rung "≥2", .text " unexplained differences exist across a ", .val .navDiffPageSample 0 [.sep "≥", .num 0], .text "-page sample ", .source "*(Krug #12 \"3\")*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " nav is stable in position and core sections, but ", .num .rung "1", .text " unexplained utility-item or styling difference remains; persistent utility items ", .val .navUtilityCount 0 [.sep "≤", .num 0], .text " ", .source "*(Krug #12 \"5–6\")*", .text "."],
      .rung false 7 "7" [.text " — nav is identical across all sampled pages except declared exceptions (checkout/registration); utility count ", .val .navUtilityCount 0 [.sep "≤", .num 0], .text " ", .source "*(Krug #12 \"7–8\")*", .text "."],
      .rung false 10 "10" [.text " — ✓ zero unexplained differences across any sampled page; utility items ", .val .navUtilityCount 0 [.sep "≤", .num 0], .text " and clearly the most-needed ones; focused flows (checkout/registration) either keep the full nav or a deliberately minimal variant retaining Site ID ", .source "*(Krug #12 \"9–10\"; Krug #97/#101 persistent-nav spec p.97, p.101)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Krug #12: high (\"high blast radius when violated\"); sole source."] } ]
  gap := [""]
}

def NAV_5 : Rule := {
  id := .NAV_5
  title := "Location indicators must be unmissable"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " \"You are here\" needs ", .val .navLocationChannels 0 [.sep "≥", .num 0], .text " simultaneous visual distinctions (e.g., color AND bold AND fill) — designer instinct toward subtlety reliably fails hurried users; active tabs must visually connect to their content."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Krug, p.109. And the calibration maxim, p.109. Mechanism: hurried, scanning users miss single-channel cues entirely — the designer's studio viewing conditions systematically overestimate salience; the tab-pop comparison shows the front-most affordance made or broken by contrast + connection to its panel."] },
    { kind := .test, label := "Objective test.",
      head := [.text " The current-location marker differs from the inactive baseline on ", .val .navLocationChannels 0 [.sep "≥", .num 0], .text " independent channels (of: color, weight, background fill, border, icon, size); a single-channel difference (e.g., only a slightly darker gray) = fail. Active tab must be visually continuous with its panel (shared fill/border, no separating line)."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The active tab rendered 5% darker grey than inactive tabs — same weight, same size, no border."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Bold text + colored underline + filled background — three simultaneous cues — with the tab fused to its content panel."] },
    { kind := .crop, label := "Crop.",
      head := [.text " KR-01, KR-05."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — no distinguishable current-location indicator exists at all (active and inactive items render identically) ", .source "*(source: Krug #15 \"0\")*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " weak channel differs (e.g. ", .num .example "~5%", .text " darker gray) — the subtle-failure case Krug names explicitly ", .source "*(Krug #15 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "1", .text " clear channel differs (a distinct color OR bold, alone), identifiable only at full resolution, not survivable at a blur ", .source "*(Krug #15 \"5–6\" — single-channel)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .navLocationChannels 0 [.sep "≥", .num 0], .text " independent channels differ (e.g. color + bold, or underline + fill), and the active item is identifiable in a blurred screenshot ", .source "*(Krug #15 \"7–8\"; calibration maxim p.109)*", .text "."],
      .rung false 6 "6" [.text " — as ", .num .marker "5", .text " + the active tab (where a tab construct exists) is visually continuous with its content panel — shared fill/border, no separating line; where no tab/panel construct exists, the indicator adjoins the content it governs ", .source "*(Krug p.109 tab-pop mechanism)*", .text "."],
      .rung false 8 "8" [.text " — as ", .num .marker "6", .text " + the same active-state treatment is used consistently at every nav level/surface ", .source "*(Krug #15 \"9–10\" mechanism — consistency implied by \"unmissable at a glance\" everywhere)*", .text "."],
      .rung false 10 "10" [.text " — ✓ ", .num .rung "≥3", .text " simultaneous channels distinguish the active item (bold + colored underline + filled background), fused to its content panel, unmissable at a glance across every surface ", .source "*(Krug #15 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Krug #15: med (a specific instance of the broader hierarchy principle); sole source."] } ]
  gap := ["", ""]
}

def NAV_6 : Rule := {
  id := .NAV_6
  title := "Name-match and deep-link contracts"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Clicked label ≈ destination heading; deep entries land on the specific target. Full spec → ", .ref .XCON_6, .text ". The address holds the state `[derived]`: filters, sort, tab, page and the open item live in it, so a copied link, a reload and Back all return the same view."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Krug, name-match, p.106. Krug, deep-link integrity, p.185. Mechanism: both are broken promises — the mismatch or the dumped landing forces the user to re-derive what the system promised to deliver."] },
    { kind := .test, label := "Objective test.",
      head := [.text " ", .ref .XCON_6, .text "'s token-overlap and entry-point checks: click-test every primary nav/CTA label against the destination's H", .num .example "1", .text "/page title — flag any pair with ", .val .navNameMatchOverlap 0 [.sep "<", .num 0, .sep "%"], .text " token overlap lacking an obviously-equivalent reason (Krug's tolerated case: \"Gifts for Him\" → \"Gifts for Men,\" p.", .num .source "106", .text "). For every external entry point (email link, push notification, shared URL, search result), the resulting screen must be the specific referenced content — any entry landing on Home/generic feed instead of its target = fail, zero tolerance. `[derived]` Set a filter and copy the address into a new tab: the same view opens. A click on a bar, a cell or a row filters the screen and shows a removable chip; Back clears it. A Cmd or Ctrl click on a navigation item opens a new tab. Closing a detail or a lightbox returns the list to its scroll position within ", .val .navScrollRestore 0 [.num 0, .sep "px"], .text ". A filter or a transition never adds a hash that makes the page jump."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A nav link \"Pricing\" opens a page headed \"Plans & Packages\" with no echo of \"Pricing\" above the fold; a \"Your order has shipped\" notification opens the app's generic home feed. A filtered view lost on reload; closing a detail jumps the list to the top."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Pricing\" leads to an H1 reading \"Pricing\"; the shipping notification opens that order's tracking detail screen. `?status=late&page=2` restores the view."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      head := [.text " Deep-link's zero-tolerance framing caps the score: any entry point landing on a generic Home/feed holds the ladder at rung ", .num .marker "0–1", .text " regardless of name-match quality."],
      lines := [
      .rung false 0 "0" [.text " — any external entry point (email link, notification, shared URL, search result) lands on a generic Home/feed instead of the referenced content, OR a nav/CTA label and its destination H", .num .example "1", .text " share no discernible relationship with no echo anywhere above the fold ", .source "*(source: Krug #28 \"0\" p.185 — shipping-notification-to-home-feed; Krug #14 \"0\" p.106 — \"Pricing\"→\"Plans & Packages\")*", .text "."],
      .rung false 2 "2" [.text " — deep-link entry lands closer to the target (right section) but not the specific item; name-match overlap is ", .val .navNameMatchOverlap 0 [.sep "<", .num 0, .sep "%"], .text " with no equivalence ", .source "*(Krug #28 \"3\"; #14 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — deep-link lands on the correct content but drops context (e.g. right order, wrong tab); name-match overlap is borderline ", .num .rung "~60–70%", .text " ", .source "*(Krug #28 \"5–6\"; #14 \"5–6\")*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " deep-link lands on the exact referenced content with only cosmetic context loss; name-match overlap is ", .val .navNameMatchOverlap 0 [.sep "≥", .num 0, .sep "%"], .text " or an obviously-equivalent phrasing (\"Gifts for Him\"→\"Gifts for Men\"); clicked words echoed somewhere on the destination ", .source "*(Krug #28 \"7–8\"; #14 \"7–8\")*", .text "."],
      .rung false 7 "7" [.text " — as ", .num .marker "5", .text " + the echo is above the fold, and deep-linked context (item + sub-state/tab) both arrive correct ", .source "*(Krug #14 mechanism p.106; #28 \"9–10\" context clause)*", .text ".; filters, sort, tab, page and open item live in the address and survive a reload and Back ", .source "*([derived])*"],
      .rung false 10 "10" [.text " — ✓ every deep-link entry point lands precisely on the referenced content in full context with zero extra navigation, AND label/H", .num .example "1", .text " match exactly or near-exactly ", .source "*(Krug #28 \"9–10\" — direct-to-order-tracking; #14 \"9–10\" — \"Pricing\"→\"Pricing\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — split source: Krug #14 name-match med vs Krug #28 deep-link high (\"zero tolerance\", binary); deep-link's zero-tolerance framing carries the majority of the principle's risk — noted, resolved high."] } ]
  gap := [""]
}

def NAV_7 : Rule := {
  id := .NAV_7
  title := "Depth doesn't decay"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Level-", .val .navLowerLevels 0 [.num 0, .sep "/", .num 1, .sep "+"], .text " navigation keeps level-", .val .navReferenceLevel 0 [.num 0], .text "'s visual system, spacing, and indicator logic — the ad-hoc decay zone is where users actually spend their time. Full spec → ", .ref .XCON_8, .text "."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Krug, p.104. Mechanism: designers run out of time on levels 1–2 and stakeholders under-invest because \"it's not primary... it's not even secondary\" — yet users spend as much time on lower-level pages as at the top (p.104), so the neglected zone carries the real traffic."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Token diff level ", .val .navReferenceLevel 0 [.num 0], .text " vs deepest level: compare the nav's spacing unit, indicator style, and grouping logic at level ", .val .navReferenceLevel 0 [.num 0], .text " against level ", .val .navCompareLevel 0 [.num 0], .text " (or deepest available) — they must resolve to the same design tokens; any level introducing a one-off pattern not used elsewhere in the nav system fails."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Level-1 nav is a clean horizontal tab bar with a consistent \"you are here\" underline; by level 3, sub-items are an unstyled bullet list with no active-state indicator at all."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Level-3 sub-items use the same active-state underline/bold treatment and spacing rhythm as level 1, just nested one indent deeper."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — deepest level abandons the level-", .val .navReferenceLevel 0 [.num 0], .text " system entirely — unstyled bullet list, no active-state indicator at all ", .source "*(source: Krug #16 \"0\" p.104 — the level-3-bullet-list case)*", .text "."],
      .rung false 2 "2" [.text " — deepest level uses some structure but a materially different visual language (different spacing unit, no active-state at all) ", .source "*(Krug #16 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — deepest level has an active-state indicator and consistent spacing, but introduces ", .num .rung "≥1", .text " one-off pattern not used at level ", .val .navReferenceLevel 0 [.num 0], .text ", and/or sub-items are grouped by ad-hoc logic ", .source "*(Krug #16 \"5–6\")*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " deepest level matches level-", .val .navReferenceLevel 0 [.num 0], .text " tokens (spacing unit, indicator style) with only minor cosmetic drift; grouping logic at depth matches level ", .val .navReferenceLevel 0 [.num 0], .text " ", .source "*(Krug #16 \"7–8\")*", .text "."],
      .rung false 7 "7" [.text " — as ", .num .marker "5", .text " + zero one-off patterns anywhere in the nav system below level ", .val .navReferenceLevel 0 [.num 0], .text " ", .source "*(Krug #16 mechanism — no materially different visual language, p.104)*", .text "."],
      .rung false 10 "10" [.text " — ✓ deepest level uses identical design tokens (spacing, indicator style, grouping logic) as level ", .val .navReferenceLevel 0 [.num 0], .text ", just nested one indent deeper ", .source "*(Krug #16 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (fewer than ", .val .navCompareLevel 0 [.num 0], .text " nav levels)."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Krug #16: med (\"only applicable to ≥3 nav levels\"); sole source."] } ]
  gap := [""]
}

def NAV_8 : Rule := {
  id := .NAV_8
  title := "Linear flows carry a progress map"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Any ", .val .navFlowMinSteps 0 [.sep "≥", .num 0], .text "-step linear flow (wizard, checkout) shows total steps, current position, and completed steps as navigable (future steps disabled until unlocked); a bare page-count suffices only where navigation isn't the point."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Designing Interfaces, \"Progress Indicator\", p.189. They also \"serve as navigational devices,\" letting a user return to a completed step by clicking it in the map of steps (p.189). Boundary cases: the National Geographic Kids slideshow's bare page count, which cannot be used to move through the sequence (p.190) is valid only when navigation isn't the point; transactional flows gate the future — B&H Photo's checkout steps stay disabled until the earlier required step is done (p.193). Mechanism: knowing remaining effort is what lets users decide to continue at all — an unmapped flow forces a blind commitment."] },
    { kind := .test, label := "Objective test.",
      head := [.text " ", .val .navFlowMinSteps 0 [.sep "≥", .num 0], .text "-step flows expose (a) total step count, (b) current position, (c) completed steps as clickable/navigable; absence of (a) or (b) = fail; transactional flows (checkout, application) must also supply (c) and disable not-yet-reachable steps."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 5-screen onboarding wizard with no step count or position indication at all — the user cannot estimate remaining effort or return to a prior step."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Three linked steps \"1 Shipping\", \"2 Payment\", \"3 Review\": current step highlighted, completed steps clickable back, future steps visibly disabled until unlocked."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-13."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a ", .val .navFlowMinSteps 0 [.sep "≥", .num 0], .text "-step flow shows no count, no position at all ", .source "*(source: Designing Interfaces #2 \"0\" p.189 — the onboarding-wizard ✗)*", .text "."],
      .rung false 3 "3" [.text " — shows a bare page count (\"", .num .example "3 of 5", .text "\") with no navigability — acceptable ONLY per the book's own carve-out when navigation isn't the point (narrative/slideshow); a transactional flow (checkout, application) at this level still fails, since completed-step navigability is required for that class ", .source "*(DI #2 \"3\")*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " total steps + current position exposed; for transactional flows, completed steps are clickable and future/disabled steps are clearly inert (B&H Photo pattern) ", .source "*(DI #2 \"5–6\")*", .text "."],
      .rung false 7 "7" [.text " — as ", .num .marker "5", .text " + disabled-state and labels make clear WHY a step is unreachable (dependency, not just greyed), and steps carry names (Shipping/Payment/Review), not bare numbers ", .source "*(DI #2 \"7–8\")*", .text "."],
      .rung false 10 "10" [.text " — ✓ full back-and-forth progress map (Mini Cooper configurator pattern) — freely navigable in both directions, current step highlighted, no dead ends ", .source "*(DI #2 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no ", .val .navFlowMinSteps 0 [.sep "≥", .num 0], .text "-step linear flow)."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Designing Interfaces #2: \"high for checkout/application flows; low for narrative/slideshow flows\" — conditional weight noted; scored surfaces with only narrative flows are usually N/A here, so the transactional high governs."] } ]
  gap := [""]
}

def NAV_9 : Rule := {
  id := .NAV_9
  title := "Focus plus context on drill-down"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Zooming/drilling retains an echo of the whole — an overview inset with a viewport rectangle, a breadcrumb, dimmed-but-visible surroundings — so precision never costs bearings; a detail view with no position indicator and no one-action return is orphaned."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Designing Interfaces, p.439. The concrete mechanism, p.440; breadcrumbs are \"a single linear 'slice' of the overall map\" (p.194). Universal Principles, layering, p.146 — drill-down is a layer switch, and the layer type must match the data's relationship structure (hierarchical data → nested/collapsible layers, not a flat cut)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " After any drill/zoom action, the interface still exposes (a) an indicator of the zoomed region's position within the whole (inset, viewport rectangle, breadcrumb, dimmed surroundings), or (b) a one-action path back to the prior overview; neither = fail (orphaned drill-down). Layer-type check: hierarchical data presented without nesting/collapse (or sequential data without a linear map) is a layering-type mismatch."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Clicking a data point on a dense scatter plot navigates to a full-screen detail with no back button, no breadcrumb, and no mini-map showing where that point sat in the original plot."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The detail keeps a small inset of the full plot with the selected point highlighted — or a one-click \"back to overview\" affordance — per the overview-plus-viewport-rectangle technique."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-13."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a drill-down/zoom navigates away with no indicator of position-in-whole and no one-click return, AND/OR content with a clear structural relationship (hierarchical/sequential) is presented in a mismatched layering type (a hierarchy forced flat) ", .source "*(source: Designing Interfaces #14 \"0\" p.439–440 — full-screen-detail-with-no-way-back; Universal Principles Layering \"0\")*", .text "."],
      .rung false 2 "2" [.text " — a return path exists (browser-back/generic escape) but no position-in-whole indicator is ever shown; layering type is a poor fit, losing some structure ", .source "*(DI #14 \"3\"; Universal Principles Layering \"3\")*", .text "."],
      .rung false 4 "4" [.text " — either (a) a position indicator (mini-map/viewport rectangle/breadcrumb) OR (b) a one-action path back is present, not both; the drilled item is unmarked within any context indicator that does exist ", .source "*(DI #14 \"5–6\")*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " both (a) a position-in-whole indicator and (b) a one-action return control are present; the layering type used matches the content's actual relationship type (hierarchical → nested/collapsible; sequential → linear map) ", .source "*(DI #14 \"7–8\"; Universal Principles Layering \"5–6\")*", .text "."],
      .rung false 7 "7" [.text " — as ", .num .marker "5", .text " + the drilled item is highlighted within the context indicator (selected point marked in the inset/breadcrumb leaf), and layer transitions (expand/collapse, popup, overlay) are smooth without losing context ", .source "*(DI #14 mechanism; Universal Principles Layering \"7–8\")*", .text "."],
      .rung false 10 "10" [.text " — ✓ a live overview-plus-viewport inset stays visible DURING the detail view (not just reachable via a button) with the focus marked, matching the layering type a reviewer couldn't swap without degrading the content's structure ", .source "*(DI #14 \"9–10\"; Universal Principles Layering \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no drill-down/zoom interaction)."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Designing Interfaces #14 med and Universal Principles Layering med; unanimous."] } ]
  gap := [""]
}

def NAV_10 : Rule := {
  id := .NAV_10
  title := "The title of the window names the place"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The title of the window names the item first, then its place, then the product. It changes with every page, also where the page changes without a reload, and the focus then goes to the new heading."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "jakubkrehel/skills (MIT): the title goes from the most exact to the least, and a change of page moves the focus to the new heading."],
      .bullet [.text "vercel-labs/web-interface-guidelines (MIT): each page names its own item, never one title for the whole product."],
      .bullet [.text "Mechanism: a person with twelve tabs sees only the first two words of each."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Open five pages of the product in five tabs: each is told apart by its first two words. Go from page to page by the menu: the title changes each time. The history of the browser reads as a list of places. A count of what waits may stand in front."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Five tabs that all read \"Atlas, the platform for modern teams\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"North Shop, Customers, Atlas\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " all pages share one title `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " each page names its item first, and the title changes with the page `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the history of the browser alone leads back to any item by its name `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): small, and met by everyone who works in tabs."] } ]
  gap := [""]
}

def NAV_11 : Rule := {
  id := .NAV_11
  title := "Document title"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Each page has its own descriptive document title that names the current context, so tabs, history entries and assistive tools tell pages apart."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived: no book states it; three outside sources state it (addyosmani/agent-skills, addyosmani/web-quality-skills, vercel-labs/agent-skills). `[derived]` Mechanism: the title is the first thing a screen reader speaks on arrival and the only label of a tab or history entry; a shared title makes pages indistinguishable there."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Read the title of every page of the flow: count the pages that share a title with another page, target ", .val .navPagesSharingTitle 0 [.num 0], .text ". Each title names the page and, where it helps, the product or section; a title of the product name alone = flag. Not measured on graded screens: each graded screen is one page, so no two titles can be compared."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Every page titled with the product name; a tab strip of identical labels."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Titles such as Billing settings, then the product name; each tab reads differently."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " every page carries the same title, or none `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " no two pages share a title `[derived]`."],
      .rung false 10 "10 — ✓" [.text " + each title names the page and its context, and it changes with the state that changes the page `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): derived from outside sources; the title is the label of every tab and history entry."] } ]
  gap := [""]
}

def NAV_12 : Rule := {
  id := .NAV_12
  title := "The top bar stands at the top of the screen"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A top bar stands at the top edge of the screen, above the page. It carries the place the person is in and the way to the rest of the product, and nothing else takes its position."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: a top bar stands at the top on ", .num .source "1071", .text " of ", .num .source "1096", .text " (", .num .source "98%", .text ") of the top bars read. ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*", .text " Per job of the screen:"],
      lines := [
      .bullet [.text "overview ", .num .source "94", .text " of ", .num .source "94", .text "; showcase ", .num .source "85", .text " of ", .num .source "87", .text "; table ", .num .source "55", .text " of ", .num .source "55", .text "; record ", .num .source "43", .text " of ", .num .source "43", .text "; editor ", .num .source "42", .text " of ", .num .source "42", .text "; gallery ", .num .source "41", .text " of ", .num .source "41", .text "; conversation ", .num .source "39", .text " of ", .num .source "39", .text "; steps ", .num .source "28", .text " of ", .num .source "28", .text "; analysis ", .num .source "26", .text " of ", .num .source "26", .text "; layers ", .num .source "26", .text " of ", .num .source "26", .text "; feed ", .num .source "23", .text " of ", .num .source "23", .text "; form ", .num .source "21", .text " of ", .num .source "21"]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the top bar. It touches the top edge, with no band of content above it. Count the top bars that stand lower or at a side: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A top bar placed under the page title, or at the foot of the screen."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The top bar is the first band, at the top edge, on every job of the screen."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the bar stands under other content or at the foot."],
      .rung false 5 "5 — THRESHOLD:" [.text " the bar stands at the top edge."],
      .rung false 10 "10 — ✓" [.text " + the same bar and the same place on every screen of the flow."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def NAV_13 : Rule := {
  id := .NAV_13
  title := "A side menu stands at the left edge"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A side menu stands at the left edge of the screen, full height beside the page."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: a side menu stands at the left on ", .num .source "467", .text " of ", .num .source "512", .text " (", .num .source "91%", .text ") of the side menus read. ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*", .text " Per job of the screen:"],
      lines := [
      .bullet [.text "overview ", .num .source "86", .text " of ", .num .source "88", .text "; table ", .num .source "33", .text " of ", .num .source "34", .text "; editor ", .num .source "25", .text " of ", .num .source "28", .text "; analysis ", .num .source "24", .text " of ", .num .source "24"]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the side menu. It touches the left edge and spans the height of the page. Count the side menus that stand at the right or inside the page: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A side menu in the middle of the page, or at the right edge, with no reason."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The side menu at the left edge, full height."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the menu stands inside the page or at the right."],
      .rung false 5 "5 — THRESHOLD:" [.text " the menu stands at the left edge."],
      .rung false 10 "10 — ✓" [.text " + the menu has the same width and place on every screen of the flow."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def NAV_14 : Rule := {
  id := .NAV_14
  title := "A bottom menu stands at the foot of the screen"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A bar of main places used on a phone stands at the foot of the screen, within reach of the thumb."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: a bottom menu stands at the foot on ", .num .source "112", .text " of ", .num .source "124", .text " (", .num .source "90%", .text ") of the bottom menus read. ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*"] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the bottom menu. It touches the bottom edge. Count the bottom menus that stand higher: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The main places of a phone app set in a bar at the top."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Three to five main places in a bar at the foot."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the main places of a phone stand at the top or in the middle."],
      .rung false 5 "5 — THRESHOLD:" [.text " the bar stands at the foot edge."],
      .rung false 10 "10 — ✓" [.text " + it stays in place when the page scrolls."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def NAV_15 : Rule := {
  id := .NAV_15
  title := "The path to the place stands at the top"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A path of places (breadcrumb) stands near the top of the screen, above the page title."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: a path stands at the top on ", .num .source "43", .text " of ", .num .source "47", .text " (", .num .source "91%", .text ") of the paths read. ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*"] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the path. It stands in the top third of the screen and above the page title. Count the paths that stand lower: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A path set under the content."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The path above the page title."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the path stands under the content."],
      .rung false 5 "5 — THRESHOLD:" [.text " the path stands at the top."],
      .rung false 10 "10 — ✓" [.text " + each place of the path leads back to it."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def NAV_16 : Rule := {
  id := .NAV_16
  title := "The search field stands at the top"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A search field stands in the top third of the screen, in the top bar or just under it."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: a search field stands at the top on ", .num .source "72", .text " of ", .num .source "86", .text " (", .num .source "84%", .text ") of the search fields read. ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*"] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the search field. It stands in the top third of the screen. Count the search fields that stand lower: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A search field at the foot of a long page."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A search field in the top bar."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the search field stands low on the page."],
      .rung false 5 "5 — THRESHOLD:" [.text " the search field stands at the top."],
      .rung false 10 "10 — ✓" [.text " + the same place on every screen of the flow."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def NAV_17 : Rule := {
  id := .NAV_17
  title := "The logo stands at the left end of the top bar"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " On a site, the logo stands at the left end of the top bar, before the links."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: the logo stands at the left end on ", .num .source "71", .text " of ", .num .source "87", .text " (", .num .source "82%", .text ") of the top bars of showcase pages read. ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*"] },
    { kind := .test, label := "Objective test.",
      head := [.text " On a showcase page read the top bar from the left. The logo is the first piece. Count the top bars with the logo elsewhere: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A logo in the middle with links at both sides, on a page with no reason for it."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Logo at the left, links in the middle, one act at the right."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the logo stands in the middle or at the right with no reason."],
      .rung false 5 "5 — THRESHOLD:" [.text " the logo is the first piece at the left."],
      .rung false 10 "10 — ✓" [.text " + the logo leads to the home page."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "navigation-and-orientation.md"
  blocks := [prose1, .rule NAV_1, .rule NAV_2, .rule NAV_3, .rule NAV_4, .rule NAV_5, .rule NAV_6, .rule NAV_7, .rule NAV_8, .rule NAV_9, .rule NAV_10, .rule NAV_11, .rule NAV_12, .rule NAV_13, .rule NAV_14, .rule NAV_15, .rule NAV_16, .rule NAV_17] }

end DesignRules.Lib.NavigationAndOrientation
