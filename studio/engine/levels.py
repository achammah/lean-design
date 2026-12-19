"""The level of a rule: the place of the thing it judges. One of page, group, kind, part.

  page   the whole screen (no element named in `about`, or a bar or a band of the page)
  group  a set of like items or a container: a list, a table, a card grid, a menu, a form, a panel
  kind   one example of the items of a group: a list item, a card, a message, a stat, a chart
  part   one small piece: a button, a field, a label, an icon, a tag
A rule asks its questions on its own level: a group question gets the cut-out of the whole group, a kind question one large cut-out of
the example, a part question the cut-out of the part, a page question the whole picture. The table of the levels is the `level`
column of engine/data/scope.json; `guess(about)` fills it from `about`, the rule helpers check it."""
LEVELS = ("page", "group", "kind", "part")

GROUP = {"list", "table", "card-grid", "stat-row", "feed", "conversation", "tabs", "side-nav", "form", "gallery", "carousel", "tree",
         "description-list", "accordion", "menu", "bottom-nav", "toolbar", "filter-bar", "stepper", "panel", "section", "dialog", "popover",
         "kanban", "calendar", "button-row", "breadcrumb"}
KIND = {"list-item", "card", "stat", "message", "event", "post", "review", "user", "profile", "pricing-card", "field", "media", "progress",
        "alert", "section-header", "search-field", "chart", "diagram", "map", "video", "empty-state", "composer", "text-block", "skeleton",
        "tooltip", "record-header"}
PAGE = {"top-bar", "page-header", "hero", "site-footer", "status-bar"}


def guess(about):
    """The level from the kinds that `about` names: page when none; else the widest of group, kind, part; a page band stays page."""
    kinds = set(about or ())
    if not kinds:
        return "page"
    if kinds & GROUP:
        return "group"
    if kinds & KIND:
        return "kind"
    if kinds <= PAGE:
        return "page"
    return "part"
