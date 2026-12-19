# Level of each rule (page, group, kind, part)

Filled by `engine/levels.py` from `about`; check each line and change the `level` column of engine/data/scope.json where it is wrong. A group rule is judged on the cut-out of the whole group, a kind rule on one large cut-out of an example, a part rule on the cut-out of the part, a page rule on the whole picture.


## engine/rules/accessibility.py

- A11Y-1: kind (about: field, input, textarea, select, icon-button)
- A11Y-2: page
- A11Y-3: part (about: title)
- A11Y-4: page
- A11Y-5: page
- A11Y-6: page
- A11Y-7: page
- A11Y-8: page

## engine/rules/actions.py

- AFFORD-1: page
- AFFORD-10: page
- AFFORD-11: group (about: popover, tooltip)
- AFFORD-12: kind (about: list-item, card, post, event, review, message, user)
- AFFORD-13: page
- AFFORD-14: part (about: input, textarea, select)
- AFFORD-15: page
- AFFORD-16: page
- AFFORD-17: page
- AFFORD-2: page
- AFFORD-3: page
- AFFORD-4: page
- AFFORD-5: part (about: play)
- AFFORD-6: page
- AFFORD-7: page
- AFFORD-8: page
- AFFORD-9: page

## engine/rules/colour.py

- COLOR-1: page
- COLOR-10: page
- COLOR-11: page
- COLOR-12: page
- COLOR-13: page
- COLOR-14: page
- COLOR-15: page
- COLOR-2: page
- COLOR-3: page
- COLOR-4: page
- COLOR-5: page
- COLOR-6: page
- COLOR-7: page
- COLOR-8: page
- COLOR-9: kind (about: image, video, hero, media)

## engine/rules/consistency.py

- XCON-1: group (about: button-primary, button, icon-button, tag, badge, tab, input, select, field, card, alert, panel, stat, list-item, dialog)
- XCON-2: group (about: button-primary, button, input, select, field, card, panel, tag, dialog, alert, search-field, button-primary)
- XCON-3: page
- XCON-4: page
- XCON-5: group (about: button-primary, button, input, select, field, card, panel, tag, dialog, alert, search-field)
- XCON-6: part (about: button-primary, button, link)
- XCON-7: page (about: top-bar)
- XCON-8: group (about: dialog, panel, popover, menu, record-header)
- XCON-9: page

## engine/rules/copy_words.py

- COPY-1: page
- COPY-2: page
- COPY-3: page
- COPY-4: page
- COPY-5: page
- COPY-6: page
- COPY-7: page
- COPY-8: page

## engine/rules/craft.py

- CRAFT-1: page
- CRAFT-10: page
- CRAFT-11: page
- CRAFT-12: page
- CRAFT-13: part (about: icon, icon-button)
- CRAFT-2: page
- CRAFT-3: page
- CRAFT-4: page
- CRAFT-5: group (about: card, list-item, panel, alert, stat, pricing-card, message)
- CRAFT-6: page
- CRAFT-7: page
- CRAFT-8: page
- CRAFT-9: group (about: image, media, video, illustration, logo, avatar, gallery)

## engine/rules/data_money.py

- DATA-1: group (about: table, list)
- DATA-10: kind (about: chart)
- DATA-11: kind (about: chart)
- DATA-12: page
- DATA-13: page
- DATA-14: kind (about: chart)
- DATA-15: kind (about: chart, plot-gauge, plot-funnel)
- DATA-16: kind (about: chart)
- DATA-17: kind (about: map)
- DATA-2: group (about: stat-row, card-grid, section, panel)
- DATA-3: group (about: stat, stat-row, chart)
- DATA-4: page
- DATA-5: group (about: table, list)
- DATA-6: kind (about: chart, map)
- DATA-7: group (about: stat, card, section, panel, table, list)
- DATA-8: group (about: table, list, description-list)
- DATA-9: page

## engine/rules/density.py

- DENS-1: group (about: form, filter-bar, panel, dialog, section, accordion)
- DENS-10: page
- DENS-11: kind (about: card, list-item, stat, event, profile)
- DENS-2: page
- DENS-3: page
- DENS-4: kind (about: list-item, card)
- DENS-5: page
- DENS-6: group (about: button-primary, carousel, alert)
- DENS-7: page
- DENS-8: group (about: icon-button, bottom-nav, toolbar, tabs)
- DENS-9: page

## engine/rules/depth.py

- DEPTH-1: page
- DEPTH-2: page
- DEPTH-3: group (about: card, panel, pricing-card, stat, alert, avatar-group)
- DEPTH-4: page
- DEPTH-5: group (about: dialog, popover, menu, tooltip)

## engine/rules/diagrams.py

- DIAG-1: kind (about: diagram)
- DIAG-2: kind (about: diagram)
- DIAG-3: kind (about: diagram)
- DIAG-4: kind (about: diagram)

## engine/rules/empty.py

- EMPTY-1: kind (about: empty-state)
- EMPTY-2: page
- EMPTY-3: page
- EMPTY-4: page
- EMPTY-5: group (about: dialog, popover)

## engine/rules/errors.py

- ERR-1: group (about: dialog, alert)
- ERR-10: page
- ERR-2: group (about: field, form, error)
- ERR-3: group (about: error, alert, dialog)
- ERR-4: group (about: dialog, alert)
- ERR-5: group (about: dialog)
- ERR-6: kind (about: progress, progress-bar, progress-ring, status-bar)
- ERR-7: page
- ERR-8: page
- ERR-9: page

## engine/rules/feedback.py

- FEED-1: kind (about: progress)
- FEED-10: page
- FEED-11: page
- FEED-12: page
- FEED-13: page
- FEED-14: group (about: carousel)
- FEED-15: page
- FEED-16: page
- FEED-2: kind (about: progress, progress-bar, progress-ring, status-bar)
- FEED-3: page
- FEED-4: kind (about: skeleton)
- FEED-5: page
- FEED-6: group (about: empty-state, alert, dialog)
- FEED-7: page
- FEED-8: page
- FEED-9: group (about: list, table, list-item)

## engine/rules/forms.py

- FORM-1: group (about: form)
- FORM-10: page
- FORM-11: page
- FORM-12: part (about: input, textarea, select, search, checkbox, radio)
- FORM-13: page
- FORM-14: part (about: keyboard)
- FORM-15: part (about: input)
- FORM-16: page
- FORM-17: kind (about: composer)
- FORM-2: group (about: form, field, input)
- FORM-3: part (about: error)
- FORM-4: part (about: input, textarea, select, search)
- FORM-5: part (about: switch, checkbox)
- FORM-6: part (about: input)
- FORM-7: page
- FORM-8: group (about: popover, menu, radio)
- FORM-9: page

## engine/rules/generated.py

- GEN-1: group (about: message, conversation, text-block)
- GEN-2: page
- GEN-3: group (about: card, dialog, alert, message, list-item)

## engine/rules/grouping.py

- GEST-1: page
- GEST-2: page
- GEST-3: group (about: card, panel, form, dialog, list-item)
- GEST-4: page
- GEST-5: page
- GEST-6: group (about: side-nav, menu, bottom-nav, tree, list)
- GEST-7: page

## engine/rules/hierarchy.py

- HIER-1: page
- HIER-10: page
- HIER-11: page
- HIER-12: kind (about: title, section-header, eyebrow)
- HIER-13: group (about: chart, table, list, stat-row, card, panel)
- HIER-2: group (about: card, stat, pricing-card, panel, list-item)
- HIER-3: group (about: tabs, side-nav, list, menu, tab, list-item)
- HIER-4: group (about: card, panel, list, description-list, stat, profile)
- HIER-5: page
- HIER-6: page
- HIER-7: group (about: dialog, alert, menu, list)
- HIER-8: page
- HIER-9: group (about: list, card-grid, menu, tabs)

## engine/rules/layout_balance.py

- LAY-1: page
- LAY-10: page
- LAY-11: kind (about: card, stat, pricing-card, profile, event, title, page-header, section-header)
- LAY-12: page
- LAY-13: group (about: bottom-nav, floating-button, toolbar, top-bar, status-bar)
- LAY-14: part (about: tag, badge, tags)
- LAY-15: page
- LAY-16: page (about: page-header)
- LAY-17: page (about: site-footer)
- LAY-18: page (about: status-bar)
- LAY-19: group (about: toolbar)
- LAY-2: page
- LAY-3: page
- LAY-4: page
- LAY-5: page
- LAY-6: page
- LAY-7: page
- LAY-8: group (about: card, panel, dialog, popover, stat, pricing-card)
- LAY-9: page

## engine/rules/layout_choice.py

- CHOICE-1: page
- CHOICE-2: page
- CHOICE-3: page
- CHOICE-4: page
- CHOICE-5: group (about: side-nav, bottom-nav)
- CHOICE-6: page
- CHOICE-7: group (about: stat-row, stat, chart, table, list)
- CHOICE-8: group (about: list-item, list)
- CHOICE-9: group (about: dialog, popover, menu)

## engine/rules/locale_rules.py

- LOC-1: page
- LOC-2: page
- LOC-3: page

## engine/rules/navigation.py

- NAV-1: page
- NAV-10: page
- NAV-11: page
- NAV-12: page (about: top-bar)
- NAV-13: group (about: side-nav)
- NAV-14: group (about: bottom-nav)
- NAV-15: group (about: breadcrumb)
- NAV-16: kind (about: search, search-field)
- NAV-17: page (about: top-bar)
- NAV-2: page
- NAV-3: group (about: top-bar, side-nav, bottom-nav, tabs)
- NAV-4: page (about: top-bar)
- NAV-5: group (about: tabs, side-nav, bottom-nav, top-bar, stepper)
- NAV-6: page
- NAV-7: group (about: side-nav, tabs, top-bar)
- NAV-8: group (about: stepper)
- NAV-9: page

## engine/rules/overlays.py

- DLG-1: group (about: dialog)
- DLG-10: page
- DLG-2: group (about: dialog)
- DLG-3: group (about: dialog, popover)
- DLG-4: group (about: popover, menu)
- DLG-5: part (about: tab)
- DLG-6: group (about: dialog)
- DLG-7: group (about: popover, tooltip, menu, dialog)
- DLG-8: group (about: dialog)
- DLG-9: page

## engine/rules/showcase.py

- SHOW-1: page (about: hero, top-bar)
- SHOW-2: page (about: hero)
- SHOW-3: group (about: section, hero, site-footer)

## engine/rules/spacing.py

- SPACE-1: page
- SPACE-2: page
- SPACE-3: page
- SPACE-4: page
- SPACE-5: page
- SPACE-6: page
- SPACE-7: page

## engine/rules/tables.py

- TABLE-1: group (about: table, list)
- TABLE-2: group (about: table, list)
- TABLE-3: group (about: menu, list, side-nav)
- TABLE-4: group (about: table)
- TABLE-5: group (about: table, list)
- TABLE-6: page
- TABLE-7: group (about: list, table, tabs)
- TABLE-8: group (about: table, list)
- TABLE-9: group (about: description-list, list, table, card)

## engine/rules/typography.py

- TYPE-1: page
- TYPE-2: page
- TYPE-3: page
- TYPE-4: page
- TYPE-5: page
- TYPE-6: group (about: link, list, card-grid)
- TYPE-7: page
- TYPE-8: page
- TYPE-9: page
