# Entering and choosing

How to read a structure: `README.md` beside this file.

## Button row

`molecule-button-row` · class `m-button-row`. A group of buttons, one of them first. Read 287 times on 262 pictures; 2 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-button-row-signs-only` | 47 | `r(icon-button!*)` |
| `molecule-button-row-main-button-alone` | 39 | `button-primary!` |
| `molecule-button-row-icon-word` | 38 | `r(icon, label!)` |
| `molecule-button-row-equal-buttons` | 37 | `r(button!*)` |
| `molecule-button-row-one-plain-button` | 32 | `button!` |
| `molecule-button-row-main-button-last` | 29 | `r(button, button-primary!)` |
| `molecule-button-row-main-button-first` | 28 | `r(button-primary!, button)` |
| `molecule-button-row-word` | 18 | `box(r(label!, caption))*` |
| `molecule-button-row-main-button-signs` | 12 | `r(icon-button, button-primary!, icon-button)` |
| `molecule-button-row-account-button` | 4 | `r(avatar, label!, icon)` |
| `molecule-button-row-main-button-top` | 3 | `c(button-primary!, button)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-button-row__button-secondary` | 44% | middle left | 60% | 23% |
| `m-button-row__button-primary` | 42% | middle left | 46% | 42% |
| `m-button-row__button-icon` | 23% | middle left | 72% | 11% |
| `m-button-row__icon` | 21% | middle left | 58% |  |
| `m-button-row__label` | 21% | middle left | 49% | 14% |
| `m-button-row__caption` | 7% | middle centre | 29% |  |
| `m-button-row__count` | 4% | middle left | 50% |  |

**Choices**

- Order: signs only 16%, main button alone 14%, icon and word 13%, equal buttons 13%, one plain button 11%, main button last 10%, main button first 10%.

Rules: COMP-4, AFFORD-10, AFFORD-9, AFFORD-6, HIER-9, SPACE-6, FEED-7, COMP-2, COMP-1.

## Tabs

`molecule-tabs` · class `m-tabs`. Parts of one place, side by side. Read 233 times on 216 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-tabs-words` | 120 | `r(tab!, tab*)` |
| `molecule-tabs-icons-words` | 42 | `r(r(icon, label!), r(icon, label)*)` |
| `molecule-tabs-joined-choices` | 23 | `segment!` |
| `molecule-tabs-words-counts` | 19 | `r(r(tab!, count), r(tab, count)*)` |
| `molecule-tabs-words-tools-right` | 15 | `r(icon-button, tab!, tab*)` |
| `molecule-tabs-icons-words-tools-right` | 7 | `r(icon-button*, r(icon, tab!, close), icon-button, spacer, icon-button)` |
| `molecule-tabs-tabs-column` | 5 | `c(close, icon, label!)` |
| `molecule-tabs-words-counts-tools-right` | 2 | `r(tab!, tab, tab, badge, tab*, tab, badge, spacer, icon-button)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-tabs__button-tab` | 74% | middle centre | 96% | 73% |
| `m-tabs__icon` | 23% | middle left | 45% |  |
| `m-tabs__label` | 21% | middle centre | 44% | 15% |
| `m-tabs__button-segment` | 10% | middle centre | 78% | 9% |
| `m-tabs__button-icon` | 9% | middle right | 55% |  |
| `m-tabs__count` | 6% | middle centre | 73% |  |
| `m-tabs__badge` | 6% | middle right | 43% |  |
| `m-tabs__icon-close` | 5% | middle centre | 45% |  |
| `m-tabs__tag` | 4% | middle right | 60% |  |

**Choices**

- Form: words 58%, icons and words 21%, joined choices 10%, words and counts 9%, tabs in a column 2%.
- Right end: none 90%, tools at the right 10%.

Rules: DLG-5, NAV-5, NAV-3, AFFORD-4, GEST-4, COMP-2, COMP-1.

## Form

`organism-form` · class `o-form`. Several fields and the act that sends them. Read 220 times on 200 pictures; 4 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-form-one-field-labels-left` | 35 | `c(r(label, spacer, link), box(r(icon, value, spacer, value, value)), help, button-primary!)` |
| `organism-form-fields-one-column-labels-over` | 27 | `c(c(label, input)*, c(label, textarea), button-primary!)` |
| `organism-form-fields-two-columns-labels-over` | 27 | `c(title!, c(label, input), c(label, box(r(icon, hint))), r(c(label, input), c(label, input)), button-primary, r(icon, caption))` |
| `organism-form-fields-one-column-labels-left` | 17 | `c(label, c(r(name!, spacer, checkbox)*))` |
| `organism-form-fields-one-column-labels-over-named-groups` | 16 | `c(icon, c(title!, subtitle), button-group, r(divider, label, divider), c(label, input), c(label, input), c(label, r(input, icon-button)), button-primary, r(caption, link))` |
| `organism-form-one-field` | 12 | `c(title!, input, r(button-primary, key))` |
| `organism-form-settings-act-once-labels-over` | 12 | `c(title, c(r(label, spacer, value), slider!)*, r(label, spacer, link), box(plot-line))` |
| `organism-form-fields-one-column` | 10 | `c(title!, subtitle, input*, caption)` |
| `organism-form-one-field-labels-over` | 10 | `c(r(label, chevron), r(label, spacer, select!))` |
| `organism-form-fields-two-columns-labels-left` | 8 | `c(title!, r(select), r(label, select, input, close)*, r(button, button))` |
| `organism-form-fields-one-column-labels-left-named-groups` | 7 | `c(r(icon, title!), subtitle, c(r(label, spacer, label), progress-bar), box(c(eyebrow, title, body, box(r(radio, c(label, caption)))*, divider, r(button, spacer, button-primary))))` |
| `organism-form-fields-two-columns-labels-left-named-groups` | 7 | `c(button, title!, r(label, select), r(label, segment)*, r(label, slider), r(label, input)*, divider, title, r(label, segment)*, r(r(label, tag), box(r(illustration, label, spacer, icon-button))), r(label, segment)*, r(label, select), r( ...` |
| `organism-form-one-field-labels-over-named-groups` | 6 | `c(c(title!, subtitle), r(button, button), r(divider, label, divider), c(label, input), button-primary, r(caption, link), r(caption, logo))` |
| `organism-form-fields-two-columns` | 5 | `c(segment, c(title!, subtitle), body, r(input*), button-primary, caption)` |
| `organism-form-one-field-labels-left-named-groups` | 5 | `c(title!, r(c(icon, label, subtitle)*), box(c(title, r(label, value)*)), r(button, spacer, button-primary))` |
| `organism-form-fields-two-columns-labels-over-named-groups` | 4 | `c(r(chevron, icon, title!), r(box(icon), c(label, input), icon-button), c(label, segment), c(label, r(input, unit))*, c(label, r(input, button-group))*, r(dot, c(label, r(input, unit)))*, divider, r(chevron, icon, title), c(label, input)*)` |
| `organism-form-one-field-named-groups` | 4 | `c(eyebrow, title!, r(input, button), caption)` |
| `organism-form-settings-act-once-labels-left` | 3 | `c(caption, r(label, spacer, select!), r(label, spacer, radio*), r(r(label, slider, value), r(label, slider, value)), r(r(label, slider, value), button), button)` |
| `organism-form-settings-act-once-labels-over-named-groups` | 2 | `c(r(title, icon, icon, icon), r(label, switch), r(label, switch), title!, select, c(r(label, spacer, value), slider), r(chevron, label))` |
| `organism-form-fields-one-column-named-groups` | 1 | `c(c(title!, subtitle), c(input, input, r(checkbox, spacer, link), button-primary), r(divider, caption, divider), r(button*), r(caption, link))` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-form__label` | 85% | middle left | 67% | 7% |
| `o-form__title` | 55% | top left | 90% | 47% |
| `o-form__input-line` | 55% | middle centre | 65% | 6% |
| `o-form__button-primary` | 50% | bottom left | 63% | 16% |
| `o-form__icon` | 40% | top left | 24% |  |
| `o-form__caption` | 32% | bottom left | 53% |  |
| `o-form__value` | 28% | middle left | 33% |  |
| `o-form__input-select` | 27% | bottom left | 38% |  |
| `o-form__button-secondary` | 27% | bottom left | 41% |  |
| `o-form__link` | 24% | bottom left | 28% |  |
| `o-form__button-icon` | 22% | middle right | 27% |  |
| `o-form__subtitle` | 21% | top left | 91% |  |

**Choices**

- Fields: fields in one column 35%, one field 33%, fields in two columns 23%, settings that act at once 9%.
- Label: labels over them 47%, labels at the left 38%, none 15%.
- Groups: none 76%, in named groups 24%.
- Button: button at the left 47%, none 40%, button at the right 13%.

Rules: COMP-3, FORM-1, FORM-5, FORM-13, FORM-14, FORM-16, ERR-2, ERR-10, SPACE-4, COMP-2, COMP-1.

## Filter bar

`molecule-filter-bar` · class `m-filter-bar`. What narrows a set, and what is on. Read 128 times on 113 pictures; 5 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-filter-bar-search-first-line` | 28 | `r(box(r(icon, hint!)), spacer, box(r(icon, label, badge)))` |
| `molecule-filter-bar-buttons-line` | 17 | `r(box(r(icon, label))!, box(r(icon, label)))` |
| `molecule-filter-bar-lists-pick-from-line` | 16 | `r(select!*)` |
| `molecule-filter-bar-buttons-line-view-signs` | 10 | `r(icon-button, button!, button*)` |
| `molecule-filter-bar-search-first-line-view-signs` | 9 | `r(search!, spacer, select, icon-button)` |
| `molecule-filter-bar-lists-pick-from-line-how-many-found` | 6 | `r(icon, label!, count, chevron, spacer, divider, icon-button)` |
| `molecule-filter-bar-tags-line` | 6 | `r(tag!, tag, tag)` |
| `molecule-filter-bar-buttons-line-main-button` | 5 | `r(button-primary!, button*)` |
| `molecule-filter-bar-tabs-line` | 5 | `r(avatar, tab!, tab*)` |
| `molecule-filter-bar-buttons-line-how-many-found` | 3 | `r(icon-button, r(label!, icon)*, r(label, count))` |
| `molecule-filter-bar-lists-pick-from-line-view-signs` | 3 | `r(button!, spacer, icon-button, icon-button, select)` |
| `molecule-filter-bar-search-first-line-how-many-found` | 3 | `c(box(r(icon, hint)), r(r(label!, count)*))` |
| `molecule-filter-bar-tabs-line-view-signs` | 3 | `r(segment!, spacer, icon-button*)` |
| `molecule-filter-bar-tags-line-view-signs` | 3 | `r(icon-button, tag!, tag)` |
| `molecule-filter-bar-search-first-column` | 2 | `c(box(r(hint, icon)), c(r(icon, label!), label*), c(r(icon, label), r(label, dot)*), r(icon, label), c(r(icon, label), label), c(r(icon, label), label))` |
| `molecule-filter-bar-search-first-line-main-button` | 2 | `c(r(select, input!), r(button-primary, button*, button))` |
| `molecule-filter-bar-tags-line-main-button` | 2 | `r(box(value), box(r(value, tag)), box(value), button-primary!)` |
| `molecule-filter-bar-checkboxes-line` | 1 | `r(checkbox, label!)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-filter-bar__label` | 42% | middle centre | 43% | 20% |
| `m-filter-bar__icon` | 41% | middle left | 50% |  |
| `m-filter-bar__input-select` | 31% | middle centre | 32% | 16% |
| `m-filter-bar__button-secondary` | 31% | middle centre | 38% | 10% |
| `m-filter-bar__button-icon` | 25% | middle left | 47% |  |
| `m-filter-bar__hint` | 15% | middle left | 58% | 7% |
| `m-filter-bar__input-search` | 15% | middle left | 53% | 12% |
| `m-filter-bar__count` | 9% | middle right | 42% |  |
| `m-filter-bar__button-primary` | 9% | middle right | 42% | 7% |
| `m-filter-bar__tag` | 8% | middle left | 50% |  |
| `m-filter-bar__chevron` | 7% | middle right | 44% |  |
| `m-filter-bar__value` | 6% | middle left | 50% |  |

**Choices**

- First: search first 34%, buttons 27%, lists to pick from 21%, tags 9%, tabs 7%, checkboxes 1%.
- Direction: in a line 98%, in a column 2%.
- Right end: none 59%, view signs 22%, how many are found 11%, main button 9%.

Rules: COMP-4, DATA-6, AFFORD-4, LAY-14, NAV-6, TABLE-6, COMP-2, COMP-1.

## Composer

`molecule-composer` · class `m-composer`. The field of a talk with its tools. Read 118 times on 115 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-composer-one-line-one-sign` | 28 | `box(r(hint!, spacer, icon-button))` |
| `molecule-composer-one-line-several-signs` | 22 | `box(r(icon-button, hint!, spacer, icon-button))` |
| `molecule-composer-tools-under-words-choice-model-mode` | 18 | `box(c(textarea!, r(icon-button, icon-button, spacer, select, icon-button, icon-button)))` |
| `molecule-composer-tools-under-words-one-sign` | 13 | `box(c(textarea!, r(spacer, icon-button)))` |
| `molecule-composer-tools-under-words-button-word` | 11 | `box(c(r(avatar, textarea!), r(button*)))` |
| `molecule-composer-tools-under-words-several-signs` | 10 | `box(c(textarea!, r(icon-button, icon-button, spacer, icon-button, icon-button)))` |
| `molecule-composer-one-line-button-word` | 7 | `r(hint!, spacer, link, button)` |
| `molecule-composer-one-line` | 6 | `hint!` |
| `molecule-composer-one-line-choice-model-mode` | 3 | `box(r(dot, time!, spacer, r(chevron, label), spacer))` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-composer__button-icon` | 80% | middle right | 31% | 7% |
| `m-composer__hint` | 52% | middle left | 75% | 42% |
| `m-composer__icon` | 26% | middle left | 26% |  |
| `m-composer__input-area` | 24% | middle centre | 75% | 21% |
| `m-composer__label` | 19% | top left | 35% |  |
| `m-composer__input-line` | 14% | middle centre | 44% | 11% |
| `m-composer__input-select` | 14% | bottom left | 25% |  |
| `m-composer__button-secondary` | 13% | bottom left | 47% |  |
| `m-composer__button-primary` | 11% | bottom right | 54% |  |
| `m-composer__caption` | 9% | bottom centre | 27% |  |
| `m-composer__body` | 8% | middle centre | 40% | 7% |
| `m-composer__avatar` | 7% | middle left | 62% |  |

**Choices**

- Form: one line 56%, tools under the words 44%.
- Tools: one sign 35%, several signs 27%, choice of the model or mode 18%, button with a word 15%, none 5%.
- Around: none 86%, small note 8%, things attached 5%.

Rules: FORM-16, FORM-14, ERR-10, AFFORD-10, AFFORD-17, COMP-2, COMP-1.

## Search field

`molecule-search-field` · class `m-search-field`. One field that finds. Read 88 times on 86 pictures; 2 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-search-field-icon-words` | 55 | `r(icon, hint!)` |
| `molecule-search-field-words-only-sign-end` | 7 | `r(icon-button, input!, spacer, icon-button)` |
| `molecule-search-field-icon-words-clear-sign-end` | 5 | `r(icon, input!, close)` |
| `molecule-search-field-icon-words-shortcut-end` | 5 | `r(icon, hint!, spacer, key)` |
| `molecule-search-field-icon-words-sign-end` | 5 | `r(box(r(icon, hint!)), icon-button)` |
| `molecule-search-field-words-only` | 4 | `hint!` |
| `molecule-search-field-words-only-button-end` | 3 | `r(c(label, value!), c(label, hint), c(label, hint), c(label, hint), button-primary)` |
| `molecule-search-field-words-only-shortcut-end` | 2 | `r(value!, spacer, label, key)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-search-field__icon` | 75% | middle left | 85% |  |
| `m-search-field__hint` | 66% | middle left | 93% | 59% |
| `m-search-field__button-icon` | 16% | middle centre | 43% |  |
| `m-search-field__value` | 12% | middle left | 73% | 12% |
| `m-search-field__label` | 11% | middle left | 40% |  |
| `m-search-field__input-line` | 11% | middle centre | 90% | 10% |
| `m-search-field__shortcut` | 8% | middle right | 86% |  |
| `m-search-field__input-search` | 7% | middle centre | 100% | 7% |
| `m-search-field__icon-close` | 6% | middle right | 100% |  |
| `m-search-field__avatar` | 5% | middle right | 75% |  |
| `m-search-field__button-primary` | 5% | middle right | 100% |  |

**Choices**

- Form: icon and words 82%, words only 18%.
- End: none 67%, sign at the end 14%, shortcut at the end 8%, clear sign at the end 6%, button at the end 5%, choice at the end 1%.

Rules: FORM-12, AFFORD-14, NAV-1, FORM-16, EMPTY-1, COMP-2, COMP-1.

## Field

`molecule-field` · class `m-field`. One thing to enter or pick, with its label and its help. Read 80 times on 60 pictures; 2 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-field-input-no-label` | 20 | `r(value!, spacer, icon)` |
| `molecule-field-input-label-over` | 17 | `c(label, box(r(icon, value!)))` |
| `molecule-field-input-label-over-help-text` | 9 | `c(label!, box(r(hint, icon)), help, caption)` |
| `molecule-field-input-label-left` | 4 | `c(r(label!, value), r(dot*))` |
| `molecule-field-input-label` | 3 | `r(label, box(r(avatar, name!)))` |
| `molecule-field-input-label-help-text` | 3 | `r(caption, label!, spacer, icon-button)` |
| `molecule-field-input-no-label-help-text` | 3 | `c(input!*, r(caption, link))` |
| `molecule-field-select-label-over` | 3 | `c(label!, select)` |
| `molecule-field-switch-label-right` | 3 | `r(switch, label!)` |
| `molecule-field-select-no-label` | 2 | `select!` |
| `molecule-field-switch-label-left` | 2 | `r(icon, label!, spacer, value, switch)` |
| `molecule-field-input-label-left-help-text` | 1 | `r(c(label!, help), spacer, input)` |
| `molecule-field-input-label-over-error-text` | 1 | `c(label!, input, help, error)` |
| `molecule-field-input-no-label-error-text` | 1 | `c(box(r(value!, icon)), error)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-field__label` | 66% | top left | 70% | 16% |
| `m-field__value` | 45% | middle left | 61% | 36% |
| `m-field__icon` | 36% | middle left | 45% |  |
| `m-field__hint` | 18% | middle left | 79% | 11% |
| `m-field__caption` | 14% | bottom left | 64% |  |
| `m-field__help` | 14% | bottom left | 73% |  |
| `m-field__button-icon` | 12% | middle left | 40% |  |
| `m-field__input-line` | 12% | middle centre | 70% | 10% |
| `m-field__input-select` | 11% | middle centre | 44% | 6% |
| `m-field__link` | 6% | middle right | 40% |  |
| `m-field__unit` | 6% | middle centre | 40% |  |
| `m-field__input-switch` | 6% | middle left | 80% |  |

**Choices**

- Control: input 78%, select 10%, switch 6%, slider 4%, text area 1%, checkbox 1%.
- Label: label over it 40%, no label 34%, label at the left 11%, label in it 11%, label at the right 4%.
- Help: none 72%, help text 25%, error text 2%.

Rules: FORM-4, FORM-2, FORM-3, FORM-6, FORM-12, FORM-9, ERR-2, A11Y-1, COMP-2, COMP-1.

## Choice

`molecule-choice` · class `m-choice`. An option to pick, with what it means. Read 46 times on 38 pictures; 3 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-choice-icon-pick-one-line` | 7 | `r(icon, label!)` |
| `molecule-choice-radio-what-means` | 7 | `r(c(label!, caption), spacer, radio)` |
| `molecule-choice-word-pick-what-means` | 7 | `c(title!, subtitle)` |
| `molecule-choice-colour-pick-no-words` | 5 | `r(dot!*)` |
| `molecule-choice-checkbox-one-line` | 4 | `r(checkbox, label!, spacer, logo)` |
| `molecule-choice-word-pick-one-line` | 4 | `c(eyebrow, r(label, label!, label))` |
| `molecule-choice-checkbox-what-means` | 3 | `r(c(body, caption), spacer, checkbox!)` |
| `molecule-choice-colour-pick-one-line` | 2 | `c(r(label, value!), r(dot*))` |
| `molecule-choice-switch-one-line` | 2 | `r(label!, spacer, switch)` |

**Larger layouts: the whole block on a screen**

- `molecule-choice-cards` Cards to choose from. Two to five options as boxes; the chosen one has a strong edge. Good for: one choice with facts to weigh. Plan: `c(back:9, pad5(c(title:9, card(text*2), card(text*2), card(text*2), gap, btn:11)))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-choice__label` | 54% | middle left | 56% | 46% |
| `m-choice__caption` | 24% | bottom left | 55% |  |
| `m-choice__icon` | 17% | middle left | 75% |  |
| `m-choice__input-radio` | 17% | middle left | 50% |  |
| `m-choice__input-checkbox` | 17% | middle left | 50% |  |
| `m-choice__body` | 15% | middle centre | 57% |  |
| `m-choice__dot` | 15% | middle left | 57% | 11% |
| `m-choice__name` | 13% | top left | 100% | 13% |
| `m-choice__title` | 11% | top left | 80% | 11% |
| `m-choice__price` | 9% | top right | 50% |  |
| `m-choice__eyebrow` | 7% | top left | 100% |  |
| `m-choice__subtitle` | 4% | bottom left | 100% |  |

**Choices**

- Control: word to pick 26%, icon to pick 17%, radio 17%, checkbox 17%, colour to pick 15%, switch 4%, image to pick 2%.
- Text: one line 41%, with what it means 39%, no words 20%.
- Box: none 83%, in a box 17%.

Rules: FORM-7, HIER-9, FORM-5, AFFORD-4, TABLE-7, COMP-2, COMP-1.

## Pagination

`molecule-pagination` · class `m-pagination`. Goes to the next part of a set: page numbers, dots, arrows. Read 20 times on 20 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-pagination-arrows` | 5 | `r(avatar, avatar, z(avatar!, progress-ring@mm), avatar)` |
| `molecule-pagination-dots` | 5 | `r(dot!, dot*)` |
| `molecule-pagination-number-between-two-arrows` | 5 | `c(r(icon-button, label!, icon-button), grip)` |
| `molecule-pagination-numbers-dots` | 5 | `r(chevron, pager!, pager*, chevron)` |

**Larger layouts: the whole block on a screen**

- `molecule-pagination-set` Pages of a set. A fixed number of items, and the numbers of the pages at the foot. Good for: large sets where a place must be found again. Plan: `r(side:17, pad(c(head:11, rows5*8, r(gap, chips*5:46, gap):9)):83)`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-pagination__button-pager` | 30% | middle centre | 83% | 30% |
| `m-pagination__label` | 30% | middle left | 50% | 20% |
| `m-pagination__button-icon` | 30% | middle centre | 33% |  |
| `m-pagination__dot` | 25% | middle left | 80% | 25% |
| `m-pagination__chevron` | 15% | top centre | 33% |  |
| `m-pagination__caption` | 10% | middle right | 50% |  |
| `m-pagination__input-select` | 10% | middle left | 100% |  |

**Choices**

- Form: numbers or dots 25%, number between two arrows 25%, dots 25%, arrows 25%.

Rules: TABLE-4, NAV-1, AFFORD-6, COMP-2, COMP-1.

## Time scrubber

`molecule-time-scrubber` · class `m-time-scrubber`. A line of time with a handle that moves what is shown. Read 15 times on 15 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-time-scrubber-time-line-dates-along` | 11 | `c(slider!, r(label*))` |
| `molecule-time-scrubber-start-button-time-line-dates-along` | 2 | `z(c(r(spacer, time*), r(image*), r(spacer, r(grip, image!*))), divider@mm, icon-button@mr)` |
| `molecule-time-scrubber-time-line` | 2 | `c(dot!, divider)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-time-scrubber__label` | 47% | bottom left | 29% | 27% |
| `m-time-scrubber__time` | 33% | bottom centre | 60% |  |
| `m-time-scrubber__input-slider` | 27% | top centre | 75% | 27% |
| `m-time-scrubber__dot` | 20% | top left | 67% | 7% |
| `m-time-scrubber__caption` | 13% | bottom left | 50% |  |
| `m-time-scrubber__progress-bar` | 13% | top centre | 100% | 13% |
| `m-time-scrubber__image-photo` | 13% | middle right | 50% | 13% |
| `m-time-scrubber__button-icon` | 13% | middle right | 100% |  |

**Choices**

- Form: time line 87%, start button and time line 13%.
- Words: dates along it 87%, none 13%.

Rules: FEED-1, AFFORD-6, GEST-1, COMP-2, COMP-1.

## Upload

`molecule-upload` · class `m-upload`. Where a file goes in, and how far it is. Read 10 times on 10 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-upload-place-drop-file` | 3 | `c(r(icon, label!), caption)` |
| `molecule-upload-place-drop-file-one-button` | 2 | `c(c(title!, body), box(c(icon, r(body, link), caption)), r(caption, spacer, button), divider, r(icon, c(name, r(caption, dot, tag)), spacer, icon-button)*)` |
| `molecule-upload-place-drop-file-two-buttons` | 2 | `c(label!, r(button-primary, button), r(segment, segment), caption)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-upload__label` | 80% | top left | 50% | 30% |
| `m-upload__icon` | 70% | top left | 43% |  |
| `m-upload__caption` | 70% | bottom left | 71% |  |
| `m-upload__button-secondary` | 60% | middle left | 33% | 10% |
| `m-upload__title` | 40% | top left | 75% | 40% |
| `m-upload__button-icon` | 30% | middle left | 33% |  |
| `m-upload__button-primary` | 30% | bottom left | 67% |  |
| `m-upload__subtitle` | 30% | top left | 67% |  |
| `m-upload__name` | 30% | bottom left | 33% |  |
| `m-upload__body` | 20% | bottom centre | 50% |  |
| `m-upload__link` | 20% | middle right | 50% |  |
| `m-upload__tag` | 20% | bottom centre | 50% |  |

**Choices**

- Form: place to drop a file 70%, file on its way 30%.
- Act: none 40%, two buttons 30%, one button 30%.

Rules: FORM-12, FEED-2, ERR-3, AFFORD-16, COMP-2, COMP-1.

## Colour picker

`molecule-color-picker` · class `m-color-picker`. Colours to choose from, or a field of colour. Read 4 times on 4 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-color-picker-colours-row-grid` | 2 | `c(box(r(dot!*)), caption)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-color-picker__dot` | 75% | middle left | 33% | 50% |
| `m-color-picker__value` | 50% | middle left | 50% | 25% |
| `m-color-picker__button-icon` | 50% | middle centre | 50% |  |

**Choices**

- Form: colours in a row or grid 75%, field of colour with a handle 25%.
- Value: none 50%, code of the colour 50%.

Rules: COLOR-3, FORM-8, AFFORD-6, COMP-2, COMP-1.

