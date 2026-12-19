"""Subject: navigation and orientation (NAV-1 to NAV-17). Questions and calculations; no verdict from code."""
import re

from .data_money import TOL, Q, bound, entry, fact, far, hi, ids, lim, lo, meets, say, size_of

NAVS = ("top-bar", "side-nav", "bottom-nav", "tabs", "breadcrumb", "stepper", "toolbar")
ITEMS = ("tab", "link", "list-item", "segment", "icon-button", "button", "crumb")
DANGER = re.compile(r"\b(delete|log ?out|sign ?out|remove|deactivate)\b", re.I)


def nav_items(s, nav, nested=False):
    """The pieces a person can press inside one navigation; with nested=False not the pieces inside those pieces."""
    found = [e for e in s.inside(nav.id) if e.kind in ITEMS]
    return found if nested else [e for e in found if not any(e.id.startswith(o.id + ".") for o in found)]


def ink_of(s, e):
    if e.ink:
        return e.ink
    for k in s.inside(e.id):
        if k.ink and k.text:
            return k.ink
    return None


def has_icon(s, e):
    return e.kind == "icon-button" or any(k.kind in ("icon", "chevron") for k in s.inside(e.id))


def has_words(s, e):
    return bool(e.text.strip()) or any(k.text.strip() for k in s.inside(e.id))


def words_of(s, e):
    return e.text.strip() or " ".join(k.text.strip() for k in s.inside(e.id) if k.text.strip())


def mains(s):
    return [e for e in s.of("top-bar", "side-nav", "bottom-nav", "tabs")]


# ================================================================ NAV-1
def facts_nav_1(s):
    out = []
    logos = s.of("logo")
    out.append(fact("%d logos or site names on the screen" % len(logos), "the product is named", bool(logos), ids(logos), "add", len(logos), ("logo",)))
    titles = [e for e in s.elements if e.kind in ("title", "page-header") and e.box[1] < s.height / 2]
    big = sorted([e for e in s.of("title") if e.ink and e.box[1] < s.height / 2], key=lambda e: -size_of(e))
    out.append(fact("Page name: %s" % (("'%s' at %s px" % (big[0].text[:30], say(size_of(big[0])))) if big else "none found"), "a title names the screen", bool(titles), ids(big[:1] or titles), "add", len(titles), ("title",)))
    navs = mains(s)
    n_items = sum(len(nav_items(s, n)) for n in navs)
    out.append(fact("%d navigation parts hold %d pressable items" % (len(navs), n_items), "the main sections show", n_items > 0, ids(navs), "add", n_items, ("sections",)))
    here = [e for e in s.elements if e.state == "active" and any(e.id.startswith(n.id + ".") for n in navs + s.of("breadcrumb"))]
    out.append(fact("%d items in the navigation are marked as current" % len(here), "one item shows where you are", bool(here), ids(here), "state", len(here), ("active",)))
    srch = s.of("search", "search-field")
    out.append(fact("%d search fields on the screen" % len(srch), "a way to search", bool(srch), ids(srch), "add", len(srch), ("search",)))
    return out


# ================================================================ NAV-2
def facts_nav_2(s):
    out = []
    kinds = [k for k in ("breadcrumb", "tabs", "side-nav", "bottom-nav") if s.of(k)]
    dest = max([len(nav_items(s, n)) for n in s.of("side-nav", "tabs", "bottom-nav", "top-bar")] + [0])
    out.append(fact("%d ways to find the place: %s; %d destinations" % (len(kinds), ", ".join(kinds) or "none", dest), "no more than the places need", None, ids([n for k in kinds for n in s.of(k)]), "remove", len(kinds)))
    for b in s.of("breadcrumb"):
        crumbs = [e for e in s.inside(b.id) if e.kind in ("crumb", "link")]
        links = [e for e in crumbs if e.kind == "link" or any(k.kind == "link" for k in s.inside(e.id))]
        plain = [e for e in crumbs[:-1] if e not in links]
        out.append(fact("Path of %d steps, %d of them links" % (len(crumbs), len(links)), "each ancestor is a link", len(links) >= max(len(crumbs) - 1, 0), ids(plain), "add", len(links), (max(len(crumbs) - 1, 0), None)))
        break
    return out


# ================================================================ NAV-3
def facts_nav_3(s):
    out = []
    top = lim("NAV-3", "navAppTopItems")
    navs = s.of("side-nav", "top-bar", "bottom-nav")
    for n in sorted(navs, key=lambda n: -len(nav_items(s, n)))[:1]:  # the menu of places is the one with most items
        its = nav_items(s, n)
        out.append(fact("%d items in the main navigation" % len(its), bound(top, "items"), meets(len(its), top), ids(its[int(hi(top)):] if hi(top) is not None and len(its) > hi(top) else its), "count", len(its), top, "items"))
    # one level: the main menus of the product. Tabs inside the page content are a lower level, so they count only inside a top bar or a side menu.
    top_bars = [b for b in s.of("top-bar") if len([i for i in nav_items(s, b) if i.kind in ("link", "tab", "segment")]) >= 3]  # a bar of utilities is no menu of places
    tabs = [t for t in s.of("tabs") if any(t.id.startswith(m.id + ".") for m in s.of("top-bar", "side-nav"))]
    pats = [k for k, g in (("top-bar", top_bars), ("side-nav", s.of("side-nav")), ("bottom-nav", s.of("bottom-nav")), ("tabs", tabs)) if g]
    if pats:  # one pattern for one level: no value of the rule holds the count, it is the sentence itself
        out.append(fact("%d navigation patterns at one level: %s" % (len(pats), ", ".join(pats)), "one pattern", len(pats) <= 1, ids([n for g in (top_bars, s.of("side-nav"), s.of("bottom-nav"), tabs) for n in g]) if len(pats) > 1 else [], "kind", len(pats), (None, 1)))
    its = [i for n in navs + s.of("tabs") for i in nav_items(s, n)]
    iconly = [i for i in its if has_icon(s, i) and not has_words(s, i)]
    if its:
        out.append(fact("%d of %d items are icons with no label" % (len(iconly), len(its)), "each item has icon and label", not iconly, ids(iconly), "add", len(iconly), ("label",)))
    wmax = hi(lim("NAV-3", "navLabelWords"))
    longl = [i for i in its if len(words_of(s, i).split()) > (wmax or 10 ** 6) or (ink_of(s, i) and ink_of(s, i).lines > 1)]
    if its and wmax is not None:
        out.append(fact("%d labels have more than %s word or wrap" % (len(longl), say(wmax)), "one word on one line", not longl, ids(longl), "words", len(longl), (None, wmax)))
    danger = [i for i in its if DANGER.search(words_of(s, i))]
    if its:
        out.append(fact("%d destructive items among the destinations" % len(danger), "none among destinations", not danger, ids(danger), "place", len(danger), (None, 0)))
    return out


# ================================================================ NAV-4
def facts_nav_4(s):
    out = []
    cap = lim("NAV-4", "navUtilityCount")
    for b in s.of("top-bar")[:1]:
        util = [e for e in s.inside(b.id) if e.kind in ("icon-button", "avatar", "search", "search-field", "button", "button-primary")]
        out.append(fact("%d utility items in the top bar" % len(util), bound(cap, "items"), meets(len(util), cap), ids(util[int(hi(cap)):] if hi(cap) is not None and len(util) > hi(cap) else util), "count", len(util), cap, "items"))
    return out


# ================================================================ NAV-5
def _look(s, e):
    k = ink_of(s, e)
    return {"colour": k.colour if k else "", "weight": k.weight if k else 0, "size": round(k.size) if k else 0, "fill": e.fill, "border": e.border, "icon": has_icon(s, e)}


def facts_nav_5(s):
    out = []
    need = lim("NAV-5", "navLocationChannels")
    for n in s.of("tabs", "side-nav", "bottom-nav", "top-bar", "stepper"):
        its = nav_items(s, n)
        act = [i for i in its if i.state == "active"]
        rest = [i for i in its if i.state != "active"]
        if not act or not rest:
            continue
        a, base = _look(s, act[0]), [_look(s, r) for r in rest]
        diff = [c for c in a if all(a[c] != b[c] for b in base) and a[c] not in ("", 0, False)]
        out.append(fact("Current item differs in %d ways: %s" % (len(diff), ", ".join(diff) or "none"), bound(need, "ways"), meets(len(diff), need), [act[0].id], "weight", len(diff), need, "ways"))
        break
    return out


# ================================================================ NAV-7
def facts_nav_7(s):
    out = []
    for n in s.of("side-nav", "tabs", "top-bar"):
        its = nav_items(s, n, nested=True)
        by = {}
        for i in its:
            by.setdefault(i.id.count(".") - n.id.count("."), []).append(i)
        if len(by) < 2:
            continue
        rows = {}
        for d, g in sorted(by.items()):
            ks = [ink_of(s, i) for i in g]
            rows[d] = (st_med([i.h for i in g]), st_med([k.size for k in ks if k]), sum(1 for i in g if i.state == "active"))
        d0, dn = min(rows), max(rows)
        same = abs(rows[d0][0] - rows[dn][0]) <= TOL and abs(rows[d0][1] - rows[dn][1]) <= TOL
        out.append(fact("Rows %s px at level 1, %s px at the deepest level; text %s px and %s px" % (say(rows[d0][0]), say(rows[dn][0]), say(rows[d0][1]), say(rows[dn][1])), "the same system on every level", same,
                        ids(by[dn]), "height", rows[dn][0], (rows[d0][0], rows[d0][0]), "px"))
        out.append(fact("Current marks: %d on level 1, %d on the deepest level" % (rows[d0][2], rows[dn][2]), "the same mark on every level", (rows[d0][2] > 0) == (rows[dn][2] > 0) or rows[d0][2] == 0, ids(by[dn]), "state", rows[dn][2], (1, None)))
        break
    return out


def st_med(v):
    v = sorted(x for x in v if x is not None)
    return v[len(v) // 2] if v else 0.0


# ================================================================ NAV-8
def facts_nav_8(s):
    out = []
    need = lo(lim("NAV-8", "navFlowMinSteps"))
    for p in s.of("stepper"):
        steps = [e for e in s.inside(p.id) if e.parent == p.id]
        steps.sort(key=lambda e: (e.box[0], e.box[1]))
        cur = [i for i, e in enumerate(steps) if e.state == "active"]
        out.append(fact("%d steps, %d marked as current" % (len(steps), len(cur)), "total and place both show", bool(cur) and (need is None or len(steps) >= need), [] if cur else [p.id], "add", len(cur), ("current step",)))
        if cur:
            fut = steps[cur[0] + 1:]
            past = steps[:cur[0]]
            dead = [e for e in fut if e.state == "disabled"]
            press = [e for e in past if e.kind in ("link", "button") or any(k.kind in ("link", "button") for k in s.inside(e.id))]
            if past:
                out.append(fact("%d finished steps, %d pressable" % (len(past), len(press)), "finished steps press back", len(press) == len(past), ids([e for e in past if e not in press]), "state", len(press), (len(past), None)))
            if fut:
                out.append(fact("%d coming steps, %d inert" % (len(fut), len(dead)), "coming steps are inert", len(dead) == len(fut), ids([e for e in fut if e not in dead]), "state", len(dead), (len(fut), None)))
        break
    return out


# ================================================================ NAV-9
BACK = re.compile(r"\b(back|return|overview|all [a-z]+|close)\b|^[←‹<]", re.I)


def facts_nav_9(s):
    crumbs = s.of("breadcrumb")
    back = [e for e in s.elements if e.kind in ("button", "link", "icon-button", "chevron", "close") and (BACK.search(e.text or "") or e.kind in ("chevron", "close") and not e.text)]
    return [fact("%d paths and %d ways back" % (len(crumbs), len(back)), "a path or a way back", bool(crumbs or back), ids(crumbs + back), "add", len(crumbs) + len(back), ("path or back",))]


# ================================================================ NAV-12 to 17
def facts_nav_12(s):
    out = []
    for b in s.of("top-bar"):
        above = [e for e in s.elements if e.level == "organism" and e is not b and e.box[3] <= b.box[1] + TOL and not e.id.startswith(b.id + ".") and not b.id.startswith(e.id + ".")]
        out.append(fact("Top bar starts %s px from the top edge; %d bands above it" % (say(round(b.box[1], 1)), len(above)), "touches the top edge (within %s px)" % say(TOL), b.box[1] <= TOL and not above, [b.id] + ids(above), "place", round(b.box[1], 1), (0, TOL), "px"))
    return out


def facts_nav_13(s):
    out = []
    for n in s.of("side-nav"):
        out.append(fact("Side menu starts %s px from the left edge" % say(round(n.box[0], 1)), "touches the left edge (within %s px)" % say(TOL), n.box[0] <= TOL, [n.id], "place", round(n.box[0], 1), (0, TOL), "px"))
        r = n.h / s.height if s.height else 0
        out.append(fact("Side menu is %d%% of the screen height" % round(100 * r), "", None, [n.id], "height", round(r, 2)))
    return out


def facts_nav_14(s):
    return [fact("Bottom menu ends %s px above the foot edge" % say(round(s.height - n.box[3], 1)), "touches the foot edge (within %s px)" % say(TOL), s.height - n.box[3] <= TOL, [n.id], "place", round(s.height - n.box[3], 1), (0, TOL), "px") for n in s.of("bottom-nav")]


def facts_nav_15(s):
    out = []
    titles = [e for e in s.elements if e.kind in ("title", "page-header")]
    for c in s.of("breadcrumb"):
        r = c.box[1] / s.height if s.height else 0
        out.append(fact("Path starts at %d%% of the screen height" % round(100 * r), "", None, [c.id], "place", round(r, 2)))
        lower = [t for t in titles if t.box[1] < c.box[1] - TOL and t.box[3] <= c.box[1] + TOL]
        out.append(fact("%d page titles stand above the path" % len(lower), "the path stands above the title", not lower, [c.id] + ids(lower), "order", len(lower), (None, 0)))
    return out


def facts_nav_16(s):
    out = []
    for f in s.of("search", "search-field"):
        r = f.box[1] / s.height if s.height else 0
        out.append(fact("Search field starts at %d%% of the screen height" % round(100 * r), "", None, [f.id], "place", round(r, 2)))
    return out


def facts_nav_17(s):
    out = []
    for b in s.of("top-bar"):
        logos = [e for e in s.inside(b.id) if e.kind == "logo"]
        if not logos:
            continue
        lg = min(logos, key=lambda e: e.box[0])
        others = [e for e in s.inside(b.id) if e.kind in ("link", "button", "tab", "search", "search-field", "button-primary", "icon-button") and e.box[2] <= lg.box[0] + TOL]
        left = [e for e in s.inside(b.id) if e is not lg and e.level == "atom" and e.kind != "logo" and e.box[0] < lg.box[0] - TOL]
        out.append(fact("Logo has %d pieces to its left in the top bar" % len(left), "the logo is the first piece", not left, [lg.id] + ids(left), "order", len(left), (None, 0)))
    return out


RULES = {
    "NAV-1": entry((), [
        Q("site", "Can you tell at once which product this is (a logo or the product name)?",
          "The product is named in a stable place such as the top left.", "Nothing names the product, so a person who arrives by a link cannot tell where they are.",
          name="Show the product name", now="No logo or product name stands on the screen.", now0="No logo or product name stands on the screen.",
          do="Put the logo or the product name at the top left.", done="The product name shows at the top left",
          why="A person who arrives by a link cannot tell where they are."),
        Q("page", "Does a title name the screen you are on?",
          "A clear title names this screen.", "No title names the screen, or it is lost among other text.",
          name="Add a title to the page", now="No title names this screen.", now0="No title names this screen.",
          do="Add a clear title at the top of the content.", done="A title names this screen",
          why="Readers cannot tell which screen they are on."),
        Q("sections", "Do the main sections of the product show, so you see where else you can go?",
          "The main sections are visible as a menu or tabs.", "No menu or tabs show the main sections.",
          name="Show the main sections", now="No menu or tabs show the main sections.", now0="No menu or tabs show the main sections.",
          do="Add a menu or tabs with the main sections.", done="The main sections are visible",
          why="Readers cannot see where else they can go."),
        Q("here", "Does the navigation mark the current place?",
          "One item of the navigation is marked as current.", "No item shows where you are.",
          name="Mark the current place", now="No menu item is marked as the current place.", now0="No menu item is marked as the current place.",
          do="Mark the current item in bold with a fill.", done="One menu item shows where you are",
          why="Readers lose track of where they are in the product."),
        Q("search", "Is there a way to search, in the usual place?",
          "A search field or a search button is easy to find.", "There is no way to search, or it is hidden.",
          name="Add a search field", now="The screen has no search field.", now0="The screen has no search field.",
          do="Add a search field in the top bar.", done="A search field is easy to find",
          why="Readers who look for something have no quick way to find it.")], facts_nav_1,
        "Show the product name and place on {at}", "A stranger knows where they are",
        say="Every screen says which product it is, which screen this is, and where you are.", tags={'logos': 'site', 'Page name': 'page', 'pressable items': 'sections', 'marked as current': 'here', 'search fields': 'search'}),
    "NAV-2": entry((), [
        Q("earn", "Does each way of finding the place (trail, tabs, side menu) tell something the others do not?",
          "Each wayfinding part does its own job; none repeats another.", "Two or three parts tell the same two levels, so one of them is clutter.",
          name="Remove the repeated wayfinding", now="Ways of finding the place on the screen: {now}. They are {at}.", now0="Two or three parts tell the same levels.",
          do="On {at}: keep one way for each level. Remove the others.", done="Each level has one way to find the place",
          why="Repeated menus add clutter without helping anyone find a place."),
        Q("deep", "On a screen three or more levels deep, does a trail of links lead back up?",
          "A trail of clickable ancestors is shown.", "A deep screen shows only its own title.",
          name="Make the trail clickable", now="Steps of the trail that are not links: {at}.", now0="The trail of a deep screen is not made of links.",
          do="On {at}: make each step of the trail a link to its page.", done="Each step of the trail is a link",
          why="Readers cannot go back up without using the menu.")], facts_nav_2,
        "Remove the repeated wayfinding of {at}", "Each wayfinding part earns its place",
        say="Each way of finding your place does its own job; none repeats another.", tags={'ways to find': 'earn', 'Path of': 'deep'}),
    "NAV-3": entry(("top-bar", "side-nav", "bottom-nav", "tabs"), [
        Q("count", "Does the main menu hold few top-level items (the limit or fewer)?",
          "A short list of top-level items.", "Too many items stand in one flat run.",
          name="Cut the menu to a few items", now="Items in the main menu: {now}. The most is {want}.", now0="The menu has too many items in one flat list.",
          do="Keep the right number of items ({want}). Move the rest into groups or a submenu.", done="The menu has {want} top-level items or fewer",
          why="A long flat list takes time to scan."),
        Q("one", "Does each level use one kind of menu, not tabs, a side menu and a bottom bar mixed?",
          "One kind of menu for one level.", "Two or three kinds of menu share the same level.",
          name="Use one kind of menu per level", now="Kinds of menu at one level: {now}. They are {at}.", now0="Two or three kinds of menu share one level.",
          do="On {at}: keep one kind of menu for the main places.", done="One kind of menu holds the main places",
          why="Readers do not know which menu to use first."),
        Q("both", "Does each menu item show an icon and a visible word?",
          "Each item has its icon and its word.", "Some items are icons with no words.",
          name="Add a word to each icon", now="Menu items that are icons with no word: {at}.", now0="Some menu items are icons with no word.",
          do="On {at}: write the name beside each icon.", done="Each item has an icon and its word",
          why="Readers must guess what an icon alone means."),
        Q("short", "Is each top-level label one plain word on one line?",
          "Labels are single words that do not wrap.", "Labels are long or wrap onto two lines.",
          name="Shorten the menu labels", now="Labels with more than one word or a wrap: {at}.", now0="Some labels are long or wrap onto two lines.",
          do="On {at}: use one plain word for each label.", done="Each label is one word on one line",
          why="Long labels wrap and make the menu uneven."),
        Q("apart", "Are dangerous actions (delete, log out) kept away from the places in the menu?",
          "Destructive items are in a separate place such as the account menu.", "Delete or log out stands between two places.",
          name="Move the delete item away", now="Destructive items among the places: {at}.", now0="A delete or log out item stands among the places.",
          do="On {at}: move delete and log out into the account menu.", done="No delete item stands among the places",
          why="A slip of the finger can destroy work.")], facts_nav_3,
        "Shorten the menu of {at}", "Navigation is short and plain",
        say="Menus have few top items, one kind per level, and an icon with a word.", tags={'items in the main': 'count', 'navigation patterns': 'one', 'icons with no label': 'both', 'labels have more': 'short', 'destructive': 'apart'}),
    "NAV-4": entry(("top-bar",), [
        Q("util", "Does the top bar hold no more utility items (search, help, account, alerts) than the limit?",
          "A few utilities, no more than the limit.", "A crowd of utility links fills the top bar.",
          name="Cut the top bar utilities", now="Utility items in the top bar: {now}. The most is {want}. Extra: {at}.", now0="A crowd of utility links fills the top bar.",
          do="On {at}: keep the most used items. Move the rest into a menu.", done="The top bar holds {want} utility items or fewer",
          why="A crowded top bar hides the item the reader needs.")], facts_nav_4,
        "Move utilities out of {at}", "The top bar holds few utilities",
        say="The top bar holds only a few utility items."),
    "NAV-5": entry(("tabs", "side-nav", "bottom-nav", "top-bar", "stepper"), [
        Q("loud", "Does the current item differ from the others in at least two ways (colour, weight, fill, border, icon, size)?",
          "The current item stands out by two or more cues, so it is found in a blur.", "The current item differs by one faint cue, such as a slightly darker grey.",
          name="Mark the current item twice", now="The current item {at} differs from the others in {now} way(s).", now0="The current item differs by one faint cue.",
          do="On {at}: make the current item bold and give it a fill or a line.", done="The current item stands out in two ways",
          why="A faint tint is missed, and readers lose their place."),
        Q("fused", "Does an active tab join its panel, with no line between them?",
          "The active tab and its panel share one fill or border.", "A line or a gap separates the active tab from its content.",
          name="Join the active tab to its panel", now="A line separates the active tab {at} from its content.", now0="A line separates the active tab from its content.",
          do="On {at}: give the tab and its panel one fill. Remove the line between them.", done="The active tab and its panel are one shape",
          why="A gap makes the tab look unrelated to what it shows.")], facts_nav_5,
        "Mark the current item of {at} in two ways", "The current place is unmissable",
        say="The current item differs in two ways, and an active tab joins its panel.", tags={'Current item differs': 'loud'}),
    "NAV-6": far("needs a click and a second page", "Make labels echo the heading they open", "Labels match the pages they open"),
    "NAV-7": entry(("side-nav", "tabs", "top-bar"), [
        Q("same", "Do the deeper levels of the menu look like the first level (size, spacing, mark of the current item)?",
          "Sub-levels use the same look, only indented.", "The deeper level is a plain list with a different look and no current mark.",
          name="Match the deeper menu to the first", now="Rows at the deepest level, {at}, are {now} px tall and differ from level one.", now0="The deeper menu looks different from the top menu.",
          do="On {at}: give the deeper level the same text size, row height and current mark.", done="Every level of the menu looks the same",
          why="A different look makes readers think they left the menu.")], facts_nav_7,
        "Give the deeper level of {at} the first level's look", "Depth keeps the same look",
        say="Deeper menu levels look like the first level: same size, spacing and current mark."),
    "NAV-8": entry(("stepper",), [
        Q("map", "Does the flow show how many steps there are and which one is current?",
          "Total steps and the current step both show.", "No step count or place is shown.",
          name="Show the steps and the current one", now="The flow {at} does not mark its current step.", now0="The flow does not show its steps or the current one.",
          do="On {at}: list all steps and mark the current one in bold.", done="All steps show and one is marked",
          why="Readers cannot tell how much is left."),
        Q("done", "Do finished steps look pressable?",
          "Finished steps look pressable.", "Finished steps look the same as plain text.",
          name="Make finished steps pressable", now="Finished steps that do not look pressable: {at}.", now0="Finished steps do not look pressable.",
          do="On {at}: draw finished steps as links back to their page.", done="Finished steps look pressable",
          why="Readers cannot go back to fix an earlier answer."),
        Q("next", "Do the coming steps look inactive?",
          "Coming steps look switched off.", "Coming steps look like active ones.",
          name="Grey out the coming steps", now="Coming steps that do not look inactive: {at}.", now0="Coming steps do not look inactive.",
          do="On {at}: draw coming steps in grey and make them inert.", done="Coming steps look switched off",
          why="Readers press steps that do not work yet.")], facts_nav_8,
        "Show the steps and the place of {at}", "A flow shows its progress map",
        say="A flow of three steps or more shows every step and marks the current one.", tags={'steps, ': 'map', 'finished steps': 'done', 'coming steps': 'next'}),
    "NAV-9": entry((), [
        Q("bearing", "On this detail screen, is there a trail or a way back to the overview?",
          "A trail or one clear way back is shown.", "The detail stands alone with no trail and no way back.",
          name="Add a way back", now="The detail screen has no trail and no way back.", now0="The detail screen has no trail and no way back.",
          do="Add a trail such as 'Orders / Order 1' or a back button.", done="The detail shows where it came from",
          why="Readers are stuck and must use the browser back button.")], facts_nav_9,
        "Add a trail or a way back to {at}", "A detail keeps its bearings",
        say="A detail screen shows a trail or one way back to the overview."),
    "NAV-10": far("the window title is not in the picture", "Name the item first in the window title", "The window title names the place"),
    "NAV-11": far("needs the titles of several pages", "Give each page its own title", "Each page has its own title"),
    "NAV-12": entry(("top-bar",), [
        Q("top", "Does the top bar touch the top edge of the screen, with nothing above it?",
          "The top bar is the first band, at the top edge.", "The top bar sits lower, or another band stands above it.",
          name="Move the top bar to the top", now="The top bar starts {now} px from the top edge.", now0="The top bar does not touch the top edge.",
          do="Move the top bar from {now} px down to 0 px, above every other band.", done="The top bar touches the top edge",
          why="Readers look at the top for the way around the product.")], facts_nav_12,
        "Move {at} to the top edge", "The top bar stands at the top",
        say="The top bar is the first band, at the top edge of the screen."),
    "NAV-13": entry(("side-nav",), [
        Q("left", "Does the side menu touch the left edge and run the height of the page?",
          "The side menu is at the left edge, full height.", "The side menu is inside the page or at the right edge, or it is short.",
          name="Move the side menu to the left", now="The side menu starts {now} px from the left edge.", now0="The side menu does not touch the left edge.",
          do="Move the side menu from {now} px away to 0 px, as tall as the page.", done="The side menu touches the left edge",
          why="A menu inside the page looks like content.")], facts_nav_13,
        "Move {at} to the left edge", "The side menu stands at the left",
        say="The side menu stands at the left edge and runs the full height."),
    "NAV-14": entry(("bottom-nav",), [
        Q("foot", "Does the bottom menu touch the foot of the screen?",
          "The bar of main places is at the foot edge.", "The bar stands higher than the foot edge.",
          name="Move the bottom menu to the foot", now="The bottom menu ends {now} px above the foot edge.", now0="The bottom menu floats above the foot edge.",
          do="Move the bottom menu down from {now} px above the foot edge to 0 px.", done="The bottom menu touches the foot edge",
          why="A bar that floats is hard to reach with the thumb.")], facts_nav_14,
        "Move {at} to the foot edge", "The bottom menu stands at the foot",
        say="The bottom menu stands at the foot edge of the screen."),
    "NAV-15": entry(("breadcrumb",), [
        Q("top", "Does the trail of places stand near the top, above the page title?",
          "The trail is in the top part, above the title.", "The trail is under the content or below the title.",
          name="Move the trail above the title", now="The trail starts at {now} of the screen height (0 is the top).", now0="The trail stands under the content.",
          do="Move the trail above the page title, from {now} down the screen to the top part.", done="The trail stands above the title",
          why="A trail under the content is never seen.")], facts_nav_15,
        "Move {at} above the title", "The trail stands at the top",
        say="The trail of places stands near the top, above the page title."),
    "NAV-16": entry(("search", "search-field"), [
        Q("top", "Is the search field in the top third of the screen?",
          "Search is in the top bar or just under it.", "Search is far down the page.",
          name="Move the search to the top", now="The search field starts at {now} of the screen height (0 is the top).", now0="The search field is far down the page.",
          do="Move the search field into the top third of the screen, from {now} down the screen.", done="The search field is in the top third",
          why="Readers look at the top first to find search.")], facts_nav_16,
        "Move {at} to the top", "Search stands at the top",
        say="The search field is in the top third of the screen."),
    "NAV-17": entry(("top-bar",), [
        Q("logo", "Is the logo the first piece at the left end of the top bar?",
          "The logo is first at the left, before the links.", "Something stands to the left of the logo, or the logo sits in the middle.",
          name="Move the logo to the left end", now="Items to the left of the logo: {at}.", now0="The logo is not the first item at the left.",
          do="On {at}: put the logo first at the left, before the links.", done="The logo is the first item at the left",
          why="Readers expect the logo at the left and press it to go home.")], facts_nav_17,
        "Move the logo of {at} to the left end", "The logo is first at the left",
        say="The logo is the first piece at the left of the top bar."),
}

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'NAV-6': 'A page heading repeats the link that opened it; a shared link opens the exact page.',
    'NAV-10': 'Each page has its own window title: the item first, then the place, then the product.',
    'NAV-11': 'No two pages share one window title.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('NAV-1', 'site'), ('NAV-1', 'page'), ('NAV-1', 'sections'), ('NAV-1', 'here'), ('NAV-1', 'search')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
