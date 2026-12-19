"""Questions and calculations for the subject "Dialogs, popovers and overlays" (contract: studio/DECIDE.md).
Helpers come from colour.py. Code measures; the decision model gives every verdict."""
from .colour import Q, add_text, BUTTONS, LAYERS, area, children_of, entry, fact, lim, measured, not_still, of, overlap, q, texts, within
from .actions import is_solid


def share(part, whole):
    return round(100 * area(part) / max(area(whole), 1))


def kids(s, e):
    return [c for c in s.elements if c.parent == e.id]


# ---------- DLG-1 --------------------------------------------------------------------------------------------

def facts_dlg_1(s):
    out = []
    dlgs = of(s, "dialog")
    for d in dlgs[:1]:
        out.append(fact("Dialog covers %d%% of the screen" % share(d.box, (0, 0, s.width, s.height)), at=[d.id], prop="size",
                        now=share(d.box, (0, 0, s.width, s.height)), unit="%"))
        behind = [e for e in of(s, "list", "table", "kanban", "card-grid", "feed") if not within(e.box, d.box, 2) and overlap(e.box, d.box)]
        if behind:
            out.append(fact("Lists or tables under the dialog: %d" % len(behind), at=[d.id], prop="place", now=len(behind)))
    return out


# ---------- DLG-2 --------------------------------------------------------------------------------------------

def facts_dlg_2(s):
    out = []
    for d in of(s, "dialog"):
        inside = children_of(s, d)
        head = [c for c in inside if c.kind in ("title", "name") and c.text]
        if head:
            h = sorted(head, key=lambda c: c.box[1])[0]
            out.append(fact('Dialog title: "%s", %d words' % (h.text[:40], len(h.text.split())), at=[h.id], prop="words", now=len(h.text.split())))
        else:
            out.append(fact("Dialog with no title", at=[d.id], prop="add", now=0))
        tabs = [c for c in inside if c.kind in ("tab", "section-header")]
        if tabs:
            out.append(fact("Tabs or sections in the dialog: %d" % len(tabs), at=[c.id for c in tabs], prop="count", now=len(tabs)))
        break
    return out


# ---------- DLG-3 --------------------------------------------------------------------------------------------

def facts_dlg_3(s):
    out = []
    dlgs = of(s, "dialog")
    if dlgs:
        low, head, counts = [], [], []
        for d in dlgs:
            h = d.h
            bottom = [c for c in children_of(s, d) if c.kind in BUTTONS and c.box[1] >= d.box[1] + 0.6 * h]
            counts.append((len(bottom), d.id))
            if bottom:
                low.append(d.id)
            if [c for c in children_of(s, d) if c.kind == "close" and c.box[3] <= d.box[1] + 0.25 * h + 1]:
                head.append(d.id)
        counts.sort()
        out.append(measured("Fewest buttons at the bottom of one dialog", counts[0][0], ">=", lim("DLG-3", "dialogTerminatingButtons"), "",
                            [i for n, i in counts if n < (lim("DLG-3", "dialogTerminatingButtons") or 0)], "place", tol=0))
        out.append(fact("Dialogs with a close mark in the title bar: %d of %d" % (len(head), len(dlgs)), at=head, prop="remove", now=len(head)))
    pops = of(s, "popover")
    if pops:
        own = [p.id for p in pops if [c for c in children_of(s, p) if c.kind in BUTTONS]]
        out.append(fact("Popovers that carry a button: %d of %d" % (len(own), len(pops)), at=own, prop="remove", now=len(own)))
    return out


# ---------- DLG-4 --------------------------------------------------------------------------------------------

def facts_dlg_4(s):
    rid = "DLG-4"
    out = []
    for p in of(s, "popover", "menu")[:1]:
        inside = children_of(s, p)
        solid = [c for c in inside if c.kind in BUTTONS and is_solid(c)]
        out.append(measured("Solid buttons in the panel", len(solid), "<=", lim(rid, "dialogPrimaryActionsMax"), "", [c.id for c in solid] if len(solid) > (lim(rid, "dialogPrimaryActionsMax") or 99) else [], "fill", tol=0))
        direct = kids(s, p)
        out.append(measured("Parts in the panel", len(direct), "<", lim(rid, "dialogScrollDumpItems"), "", [p.id], "count", tol=0))
        out[-1].at = [p.id] if (lim(rid, "dialogScrollDumpItems") or 1e9) <= len(direct) else []
        rows = sorted(direct, key=lambda c: c.box[1])
        gaps = [round((b.box[1] - a.box[3]) / 2) * 2 for a, b in zip(rows, rows[1:]) if b.box[1] >= a.box[3]]
        if gaps:
            out.append(fact("Gap sizes between its parts: %d different" % len(set(gaps)), at=[p.id], prop="gap", now=len(set(gaps))))
    return out


# ---------- DLG-5 --------------------------------------------------------------------------------------------

def facts_dlg_5(s):
    rid = "DLG-5"
    sets = {}
    for t in of(s, "tab"):
        sets.setdefault(t.parent, []).append(t)
    out = []
    worst = None
    for parent, tabs in sets.items():
        rows = []
        for t in sorted(tabs, key=lambda t: (t.box[1] + t.box[3]) / 2):
            mid = (t.box[1] + t.box[3]) / 2
            if rows and abs(mid - rows[-1][0]) <= t.h / 2:
                rows[-1][1].append(t)
            else:
                rows.append([mid, [t]])
        if worst is None or len(rows) > worst[0]:
            worst = (len(rows), tabs)
    if worst:
        tabs = worst[1]
        out.append(measured("Rows of tabs", worst[0], "<=", None, "", [t.id for t in tabs] if worst[0] > 1 else [], "place", tol=0))
        out.append(measured("Tabs in the set", len(tabs), "<=", None, "", [], "count", tol=0))
    return out


# ---------- DLG-6 --------------------------------------------------------------------------------------------

def facts_dlg_6(s):
    dlgs = of(s, "dialog")
    if not dlgs:
        return []
    nested = [d for d in dlgs for o in dlgs if o is not d and overlap(d.box, o.box) and area(d.box) <= area(o.box)]
    inner = {d.id for d in nested}
    return [fact("Dialogs open at once: %d" % len(dlgs), at=[d.id for d in nested or dlgs], prop="count", now=len(dlgs)),
            measured("Dialogs standing over another dialog", len(inner), "==", lim("DLG-6", "dialogNestedModalCount"), "", sorted(inner), "count", tol=0)]


# ---------- DLG-7 --------------------------------------------------------------------------------------------

def facts_dlg_7(s):
    rid = "DLG-7"
    layers = of(s, *LAYERS)
    out = []
    if not layers:
        return out
    screen = (0, 0, s.width, s.height)
    big = 0.4 * area(screen)
    worst = (0.0, None, None)
    for l in layers:
        for e in s.elements:
            if e is l or e.id.startswith(l.id + ".") or l.id.startswith(e.id + ".") or e.kind in LAYERS or area(e.box) > big or area(e.box) == 0:
                continue
            if e.id == l.parent or e.box[0] <= l.box[0] and e.box[2] >= l.box[2] and e.box[1] <= l.box[1] and e.box[3] >= l.box[3]:
                continue
            hid = 100 * overlap(e.box, l.box) / area(e.box)
            if hid > worst[0]:
                worst = (hid, e, l)
    visible = lim(rid, "dialogAnchorVisible")
    bound = None if visible is None else 100 - visible
    f = measured("Most of another element hidden by an overlay", round(worst[0]), "<=", bound, "%", [worst[1].id, worst[2].id] if worst[1] and bound is not None and worst[0] > bound + 1 else [], "place", tol=1)
    out.append(f)
    pairs = [(a, b) for i, a in enumerate(layers) for b in layers[i + 1:] if overlap(a.box, b.box)]
    if len(layers) > 1:
        out.append(measured("Overlays that overlap each other", len(pairs), "==", lim(rid, "dialogPinnedIntersections"), "", [x.id for p in pairs for x in p], "place", tol=0))
    clipped = []
    for l in layers:
        out_px = max(0, -l.box[0]) + max(0, -l.box[1]) + max(0, l.box[2] - s.width) + max(0, l.box[3] - s.height)
        if out_px > 1:
            clipped.append((out_px, l.id))
    out.append(measured("Overlays cut off by the screen edge", len(clipped), "<=", 0, "", [i for _, i in sorted(clipped, reverse=True)], "place", tol=0))
    return out


# ---------- DLG-8 --------------------------------------------------------------------------------------------

def facts_dlg_8(s):
    out = []
    dlgs = of(s, "dialog")
    if dlgs:
        no_exit = [d.id for d in dlgs if not [c for c in children_of(s, d) if c.kind in BUTTONS + ("close", "breadcrumb")]]
        out.append(measured("Dialogs with no close mark or button", len(no_exit), "==", lim("DLG-8", "dialogStepsWithoutExit"), "", no_exit, "add", tol=0))
    bars = [b for b in of(s, "progress-bar", "progress-ring") if any(b.id.startswith(d.id + ".") or within(b.box, d.box, 2) for d in dlgs)] if dlgs else []
    if bars:
        alone = [b.id for b in bars if not [c for c in s.elements if c.parent == b.parent and c.kind in BUTTONS]]
        out.append(fact("Progress bars in a dialog with no button beside: %d of %d" % (len(alone), len(bars)), at=alone, prop="add", now=len(alone)))
    crumbs = [c for c in of(s, "breadcrumb") if any(within(c.box, d.box, 2) for d in dlgs)]
    if dlgs:
        out.append(fact("Trails of links inside overlays: %d" % len(crumbs), at=[c.id for c in crumbs], prop="add", now=len(crumbs)))
    return out


RULES = {
    "DLG-1": entry("still", ("dialog",), [
        q("inplace", "Could the task of this dialog happen in place or in a side panel that keeps the list in view?",
          "The task needs the interruption: it is rare, dangerous or confusing.",
          "A frequent task, such as renaming or opening a record, is walled in a modal over the list.")],
        facts_dlg_1, "Move the task of {at} into the page or a side panel", "Frequent tasks stay in the main view"),
    "DLG-2": entry("still", ("dialog",), [
        q("title", "Does the title name the act (Export report) or the object (Jane Doe, details), not a bare noun like Settings?",
          "The title holds the verb of the function or the name of the object.",
          "The title is a bare generic noun such as Settings, Details or Options."),
        q("one", "Do all tabs and sections of the dialog belong to one object or one function?",
          "Each part is a facet of the one subject.",
          "Parts with no common reason sit together, such as spelling, printers and account.")],
        facts_dlg_2, "Title the dialog {at} by its act or its object", "One dialog, one subject, one clear title"),
    "DLG-3": entry("still", ("dialog", "popover"), [
        q("modal", "Does the modal end with its buttons at the bottom?",
          "The terminating buttons stand at the bottom of the dialog.",
          "The modal has no buttons at its bottom."),
        q("mark", "Is the modal free of a separate close mark in its title bar?",
          "The title bar has no close mark, so cancel and commit are not confused.",
          "A close mark in the title bar leaves it unclear whether it cancels or commits."),
        q("modeless", "Does a popover hold no terminating buttons, closing by its own idiom?",
          "The popover holds only its real content and closes on click outside.",
          "The popover carries OK, Cancel or Close buttons.")],
        facts_dlg_3, "Put the buttons of {at} at the bottom, and none in a popover", "Modal and modeless keep their conventions"),
    "DLG-4": entry("still", ("popover", "menu"), [
        q("law", "Is the open panel as well ordered as a screen: one main action, grouped content, no cramped scroll dump?",
          "At most one solid action, groups with clear gaps, a list short enough to scan.",
          "Equal weight buttons stacked over an ungrouped dump of options.")],
        facts_dlg_4, "Group the content of {at} and keep one main action", "The panel obeys the layout rules"),
    "DLG-5": entry("still", ("tab",), [
        q("row", "Do the tabs stand in one row, few enough to fit without wrapping?",
          "One row of tabs, within what fits.",
          "Tabs wrap into two rows, or are too many to fit one row.")],
        facts_dlg_5, "Cut the tabs of {at} to one row or split the dialog", "Tabs stand in one row"),
    "DLG-6": entry("still", ("dialog",), [
        q("one", "Is only one dialog open at a time, with no dialog stacked on another?",
          "One dialog, one cancel with one scope.",
          "A dialog stands over another dialog, so what each Cancel cancels is unclear.")],
        facts_dlg_6, "Merge the stacked dialogs {at} into one", "One dialog at a time"),
    "DLG-7": entry("still", ("popover", "tooltip", "menu", "dialog"), [
        q("free", "Does each overlay leave the object it describes and its neighbours visible?",
          "The overlay sits on the free side of its anchor; the anchor stays visible and connected.",
          "The overlay covers its own object or a neighbour, or another overlay."),
        q("whole", "Is each overlay fully visible, not cut off by a scroll box or the screen edge?",
          "Every overlay is whole.",
          "An overlay is cut at an edge.")],
        facts_dlg_7, "Move the overlay {at} to the free side of its object", "Overlays never hide their subject"),
    "DLG-8": entry("still", ("dialog",), [
        q("exit", "Does each overlay or step show a way out above the fold?",
          "A cancel, back or close is visible on every step.",
          "A step has no exit but finishing the flow."),
        q("cancel", "Does a running operation show a Cancel beside its progress?",
          "The progress bar has a cancel next to it.",
          "A long operation shows progress and no way to stop it."),
        q("trail", "Does a deep overlay show a trail of links to its parents?",
          "A breadcrumb shows where the overlay sits.",
          "A deep pane shows only its own title, with no path up.")],
        facts_dlg_8, "Add a visible exit, a cancel and a trail to {at}", "Every overlay has a way out"),
    "DLG-9": not_still("needs time and the pointer", "Time tooltips, previews and toasts as the rule says", "Tooltips, previews and toasts keep time"),
    "DLG-10": not_still("needs the keyboard", "Move the focus into the dialog and back on close", "A dialog takes and returns the keyboard"),
}


TEXT = {
    "DLG-1": {"say": "Everyday tasks stay in the main view, not in a pop-up.", "qs": {
        "inplace": Q("Move the task out of the dialog", "The dialog {at} covers {now} percent of the screen, over a list.", "A frequent task is walled in a dialog over the list.",
                     "On {at}: open the task in the page, or in a panel beside the list.",
                     "The list stays in view", "A pop-up over the list breaks the flow every time.", "Dialog covers")}},
    "DLG-2": {"say": "A dialog has one subject, and its title names the act or the object.", "qs": {
        "title": Q("Give the dialog a specific title", "The dialog title {at} is only {now} word long.", "The title is a bare word like Settings or Details.",
                   "Rename {at} with the act or the object, such as Export report or Jane Doe.",
                   "A title that names the act or object", "A bare word does not tell people what the dialog is for.", "Dialog title"),
        "one": Q("Split the dialog by subject", "The dialog holds {now} tabs or sections that may not belong together: {at}.", "Parts with no common reason sit together in one dialog.",
                 "Move each unrelated tab of {at} into its own dialog.",
                 "One subject for each dialog", "People cannot find a setting in a dialog that mixes unrelated things.", "Tabs or sections")}},
    "DLG-3": {"say": "A dialog ends with its buttons at the bottom; a pop-up has no end buttons.", "qs": {
        "modal": Q("Put the dialog buttons at the bottom", "The dialog {at} has {now} buttons at its bottom, and {want} is needed.", "The dialog has no buttons at its bottom.",
                   "Place OK and Cancel at the bottom of {at}.",
                   "Buttons at the bottom of the dialog", "People look for the way to finish at the bottom, and miss it elsewhere.", "Fewest buttons"),
        "mark": Q("Remove the close mark from the dialog", "These dialogs have a close mark in the title bar: {at}.", "The dialog has a close mark in its title bar.",
                  "Remove the close mark from {at}. Keep the buttons at the bottom.",
                  "No close mark in the title bar", "People cannot tell whether a close mark cancels or saves.", "Dialogs with a close"),
        "modeless": Q("Remove the buttons from the pop-up", "These pop-ups carry OK, Cancel or Close buttons: {at}.", "A pop-up carries OK, Cancel or Close buttons.",
                      "Remove the buttons from {at}. Let a click outside close it.",
                      "The pop-up has no end buttons", "A pop-up that closes on click-away needs no second way to close.", "Pop-ups that carry")}},
    "DLG-4": {"say": "A pop-up is laid out like a page: grouped, with at most one filled button.", "qs": {
        "law": Q("Tidy the pop-up", "{n} filled buttons stand in the pop-up, and {want} is the most: {at}.", "The pop-up stacks equal buttons over an ungrouped list.",
                 "On {at}: draw all but one button of the pop-up as outlines. Group the options with a gap or a heading.",
                 "One filled button, options grouped", "An ungrouped pile of options is slow to scan and easy to misread.", "Solid buttons in the panel")}},
    "DLG-5": {"say": "Tabs stand in one row, and few enough to fit.", "qs": {
        "row": Q("Fit the tabs in one row", "The tabs wrap into {now} rows: {at}.", "The tabs wrap into two rows, or are too many to fit one.",
                 "On {at}: cut the tabs to one row, or split the dialog in two.",
                 "One row of tabs", "Wrapped tabs jump around when pressed and are hard to find again.", "Rows of tabs")}},
    "DLG-6": {"say": "One dialog is open at a time; none opens on top of another.", "qs": {
        "one": Q("Merge the stacked dialogs", "These dialogs stand on top of another dialog: {at}.", "A dialog stands over another dialog.",
                 "Put the whole task of {at} into one dialog. Remove the second dialog.",
                 "One dialog at a time", "With two Cancel buttons, nobody knows what each one cancels.", "Dialogs standing over")}},
    "DLG-7": {"say": "An overlay never covers the item it explains.", "qs": {
        "free": Q("Move the overlay off its item", "An overlay hides {now} percent of the item {at}.", "An overlay covers the item it describes.",
                  "Move {at} to the free side of the item, so the item stays visible.",
                  "No more than {want} percent hidden", "Covering the item destroys the context the overlay exists to explain.", "Most of another"),
        "whole": Q("Keep the overlay fully in view", "These overlays are cut off by the screen edge: {at}.", "An overlay is cut off at an edge.",
                   "Move {at} so it fits inside the screen, or flip it to the other side.",
                   "Every overlay fully visible", "A cut-off menu hides options the person needs.", "Overlays cut off")}},
    "DLG-8": {"say": "Every dialog step shows a way out, a way back up and a Cancel beside long tasks.", "qs": {
        "exit": Q("Add a way out of the dialog", "These dialogs have no close mark or button: {at}.", "A dialog has no visible way out.",
                  "Add a Cancel button or a close mark to {at}.",
                  "Every dialog has a way out", "People trapped in a dialog must finish what they started.", "Dialogs with no close"),
        "cancel": Q("Add Cancel beside the progress", "These progress bars have no button beside them: {at}.", "A long task shows progress and no way to stop it.",
                    "Place a Cancel button next to {at}.",
                    "A Cancel beside each progress bar", "People cannot stop a long task they started by mistake.", "Progress bars"),
        "trail": Q("Add a path back up", "A deep dialog shows only its own title, with no path up.", "A deep dialog shows only its own title, with no path up.",
                   "Add a trail of links at the top of the dialog, one link for each level.",
                   "A trail of links in the dialog", "People deep in a dialog cannot tell where they are.")}},
}
add_text(RULES, TEXT)

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'DLG-9': 'A toast leaves on its own after a few seconds, so none pile up.',
    'DLG-10': 'An open dialog holds the keyboard, and closing it gives the focus back.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('DLG-8', 'trail')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
