# Overlays

How to read a structure: `README.md` beside this file.

## Dialog

`organism-dialog` · class `o-dialog`. A window or sheet that is open on top. Read 108 times on 99 pictures; 5 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-dialog-question-message-no-button` | 16 | `c(r(icon, name!, spacer, icon-button*, close), image)` |
| `organism-dialog-form-buttons-side-side` | 15 | `c(title!, r(tab*), c(label, input), c(label, textarea), c(label, r(tag*, input)), r(r(checkbox, label), r(checkbox, label, icon)), r(spacer, button, button-primary))` |
| `organism-dialog-question-message-buttons-side-side` | 11 | `c(r(icon, title!, spacer, close), r(body, link, link), r(button, button-primary))` |
| `organism-dialog-search-results-no-button` | 11 | `c(r(icon, hint), divider, r(label!, spacer, r(key*))*, r(label, spacer, r(key*)), r(label, spacer, r(key*))*, divider, r(r(key*), label, key, label, key, label))` |
| `organism-dialog-form-no-button` | 10 | `c(grip, r(icon, title!, spacer, icon-button*), body*, box(r(icon-button, input, spacer, icon-button*)))` |
| `organism-dialog-list-things-no-button` | 8 | `c(r(icon, title!, spacer, close), body, g5(c(image, name, tags)*))` |
| `organism-dialog-question-message-one-button` | 8 | `r(c(logo, title!, body, spacer, button-primary), z(illustration, close@tr))` |
| `organism-dialog-form-one-button` | 5 | `z(c(r(checkbox, name!), body, r(icon, label, spacer, grip)*, r(tag, spacer, icon-button*), divider, r(icon, label, spacer, button-primary)), icon-button@tr)` |
| `organism-dialog-list-things-buttons-side-side` | 4 | `c(grip^, r(link, title!^), box(value), r(icon, label, spacer, value)*, r(label*), caption^, g7(c(value, dot)*), r(button, button-primary))` |
| `organism-dialog-list-things-one-button` | 4 | `c(c(title, subtitle), r(c(r(icon-button, title, icon-button), r(column-head*), g7(day-cell!*)), divider, r(c(label, label*), c(label, label*))), r(value, spacer, button-primary))` |
| `organism-dialog-icon-top-buttons-side-side` | 3 | `c(r(spacer, close), icon, c(title!, body), image, spacer, r(button, button-primary))` |
| `organism-dialog-image-top-one-button` | 3 | `c(image, title!^, body^, button-primary, link^)` |
| `organism-dialog-list-things-buttons-one-over-other` | 2 | `c(grip, title!^, body, r(label, body)*, r(body, link), button, button-primary)` |
| `organism-dialog-question-message-buttons-one-over-other` | 2 | `c(title!, body, button-primary, button, button)` |
| `organism-dialog-search-results-one-button` | 2 | `c(box(r(icon, hint)), r(tab*), r(label, spacer, button), r(avatar, name!, spacer, caption, icon), r(icon, label, spacer, caption)*, label, r(icon, label)*, label, r(avatar, name, spacer, tag)*, divider, r(label, key*, label, key, label, ...` |

**Larger layouts: the whole block on a screen**

- `organism-dialog-bottom-sheet` Sheet from the foot. A box that rises from the lower edge, with a grip; the page stays in view. Good for: choices and short tasks on a phone. Plan: `z(pad5(c(title:8, list*8)), dim, at[0 46 100 54](sheet(c(grip:5, title:13, setrows*4, btn:17))))`.
- `organism-dialog-form` Dialog with a form. Three to five fields in a box, the page stays behind. Good for: adding one thing from a list. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[28 12 44 76](sheet7(c(title:11, form*4, r(gap, ghost:24, btn:24):13))))`.
- `organism-dialog-split` Dialog in two halves. A wide box: words and act at the left, a picture or a live view at the right. Good for: a welcome, a new ability, a look at one item. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[16 14 68 72](sheet0(r(pad8(c(gap:8, lbig*2:26, text*3, lbtn:16)):48, pic:52))))`.
- `organism-dialog-centered` Dialog in the middle. A box over a dimmed page with a title, a few lines and one or two acts. Good for: one question that cannot wait. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[30 28 40 44](sheet7(c(title:16, text*3, r(gap, ghost:28, btn:28):22))))`.
- `organism-dialog-tall-sheet` Tall sheet over the page. A large sheet rises and leaves a strip of the page on top; it has steps inside. Good for: a task of some minutes that starts from a list. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[8 8 84 92](sheet0(r(panel6(vsteps*4):24, pad8(c(title:10, form*3, r(gap, ghost:16, btn:16):12)):76))))`.
- `organism-dialog-full-screen` Layer over the whole screen. It covers everything and has its own head with a way out. Good for: a longer task on a phone, a photo. Plan: `c(gap:2, r(gap:6, label:20, gap, btn:22, gap:6):7, pad5(c(title:8, form*5)))`.
- `organism-dialog-command-menu` Field over the page. A field in the upper middle; places and acts under it while one types. Good for: people who work with the keyboard. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[24 14 52 62](sheet4(c(find:16, label:8, list*4))))`.
- `organism-dialog-corner-window` Small window in the corner. A round button opens a small talk window that stays while the page moves. Good for: help on a site, an assistant in a product. Plan: `z(c(bar:8, pad(c(lbig*2:26, text*3:18, cards3*3))), at[68 30 28 58](sheet4(c(title:12, chat*3, composer:20))), at[90 90 8 9](fab))`.
- `organism-dialog-confirm` Dialog that asks twice. The box names what will be lost; the risky act has its own word and colour. Good for: deleting, sending to many, paying. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[32 30 36 38](sheet7(c(title:18, text*2, field:24, r(gap, ghost:28, btn:30):26))))`.
- `organism-dialog-action-sheet` List of acts from the foot. A few acts as lines, the risky one in its colour, the way out apart. Good for: what can be done with this item. Plan: `z(pad5(c(title:8, list*8)), dim, at[4 54 92 32](sheet4(c(ctext*1, ctext*1, ctext*1, ctext*1))), at[4 88 92 9](sheet3(ctext*1)))`.
- `organism-dialog-lightbox` Picture over a dark page. The picture large, with arrows and a way out. Good for: photos inside a page. Plan: `z(pad(tiles5*15), dim, at[14 10 72 80](pic))`.
- `organism-dialog-offer` Offer over the page. A box with a gain and a field, after some time or at the way out. Good for: a shop or a journal that wants a mail. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[26 18 48 64](sheet0(r(pic:44, pad6(c(gap:6, lbig*2:28, text*2, field:16, btn:16))))))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-dialog__title` | 71% | top left | 78% | 60% |
| `o-dialog__label` | 63% | middle left | 50% |  |
| `o-dialog__icon` | 58% | top left | 40% |  |
| `o-dialog__body` | 50% | middle centre | 52% |  |
| `o-dialog__button-secondary` | 44% | bottom left | 46% |  |
| `o-dialog__button-primary` | 44% | bottom left | 51% |  |
| `o-dialog__button-icon` | 40% | top right | 30% |  |
| `o-dialog__name` | 39% | middle left | 36% | 14% |
| `o-dialog__value` | 31% | middle right | 24% |  |
| `o-dialog__caption` | 31% | middle centre | 21% |  |
| `o-dialog__icon-close` | 31% | top right | 91% |  |
| `o-dialog__grip` | 24% | top left | 65% |  |

**Choices**

- Content: question or message 34%, form 28%, list of things 17%, search and results 13%, icon on top 5%, image on top 4%.
- Buttons: no button 43%, buttons side by side 32%, one button 21%, buttons one over the other 4%.
- Close: none 69%, close sign 31%.

Rules: COMP-3, COMP-4, CHOICE-9, DLG-2, DLG-3, DLG-8, DLG-10, DLG-4, DEPTH-5, DLG-7, COMP-2, COMP-1.

## Popover

`organism-popover` · class `o-popover`. A small card that hangs from a control. Read 42 times on 41 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-popover-words` | 9 | `c(r(avatar, c(name!, subtitle)), body, stars)` |
| `organism-popover-facts` | 6 | `c(r(label!, spacer, icon-button, value, icon-button)*)` |
| `organism-popover-list` | 6 | `c(r(icon, title!), r(icon, c(r(name, caption), body))*, divider, r(avatar, name, time))` |
| `organism-popover-facts-three-buttons-more` | 4 | `c(r(c(column-head, value!*)*, c(column-head, value*)), divider, r(button, spacer, button, button))` |
| `organism-popover-form-one-button` | 4 | `c(r(icon-button, title!, spacer, icon-button), r(label*), g7(day-cell*), r(c(label, select), c(label, select)), button-primary)` |
| `organism-popover-form` | 3 | `c(r(search!, icon-button), segment, r(logo, label, spacer, icon)*)` |
| `organism-popover-form-link` | 2 | `c(title!, r(label, chevron), r(icon, label, hint), r(icon, label, segment), r(icon, label, checkbox)*, r(icon, label, value)*, r(icon, label, segment)*, r(icon, label), r(chevron, label), divider, r(label, count, chevron), r(icon, link) ...` |
| `organism-popover-list-two-buttons` | 2 | `c(r(c(label*), divider, c(r(icon-button*, spacer, title), g7(label*, day-cell*)), divider, c(r(title, spacer, icon-button*), g7(label*, day-cell*))), divider, r(spacer, button, button-primary!))` |

**Larger layouts: the whole block on a screen**

- `organism-popover-card` Small card at a control. A card with a point towards the control that opened it. Good for: one short choice or explanation. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), at[60 18 30 44](sheet5(c(label:14, setrows*3, btn:18))))`.
- `organism-popover-selection-tools` Small tools at the selection. A short bar of acts floats right over the chosen words or thing. Good for: text, drawings, tables: acts close to the hand. Plan: `z(r(gap:22, pad(c(title:12, text*14)):56, gap:22), at[34 40 30 7](tint), at[36 26 34 11](dark2(logos*5)))`.
- `organism-popover-autocomplete` Table that drops from a field. A press on a field opens a small table with a search to take the value from. Good for: choosing a client, an article, an account out of thousands. Plan: `z(r(side:17, pad(c(head:12, form*5)):83), at[21 42 52 50](sheet4(c(find:18, rows4*5))))`.
- `organism-popover-coach-marks` Marks on the real screen. One part stays light, the rest goes dark; a small card explains it. Good for: showing a new ability in its place. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[70 6 20 10](btn), at[54 20 34 26](sheet5(c(title:24, text*2, r(gap, btn:30):28))))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-popover__label` | 69% | middle left | 34% | 10% |
| `o-popover__button-icon` | 48% | top centre | 35% |  |
| `o-popover__value` | 43% | middle centre | 50% | 19% |
| `o-popover__icon` | 38% | middle left | 38% |  |
| `o-popover__title` | 36% | top centre | 47% | 21% |
| `o-popover__button-secondary` | 24% | bottom left | 50% |  |
| `o-popover__caption` | 21% | bottom left | 33% |  |
| `o-popover__name` | 21% | top left | 89% | 19% |
| `o-popover__button-day` | 19% | middle centre | 50% |  |
| `o-popover__button-primary` | 17% | bottom left | 71% |  |
| `o-popover__avatar` | 14% | middle left | 50% |  |
| `o-popover__body` | 14% | middle centre | 83% |  |

**Choices**

- Content: facts 29%, words 26%, form 24%, list 21%.
- Act: none 57%, one button 14%, three buttons or more 12%, link 10%, two buttons 7%.

Rules: DLG-4, DLG-8, DLG-7, DEPTH-5, DLG-10, COMP-2, COMP-1.

## Menu

`organism-menu` · class `o-menu`. A list of acts or choices that dropped from a control. Read 31 times on 30 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-menu-words` | 13 | `c(label!, label*)` |
| `organism-menu-icons-words` | 9 | `c(r(icon, label!)*)` |
| `organism-menu-icons-words-groups` | 4 | `c(r(icon, label!, spacer, key)*, divider, r(icon, label))` |
| `organism-menu-faces-logos-groups` | 2 | `c(label, box(r(logo, name!, spacer, icon)), r(logo, name)*, r(icon, label), divider, r(icon, label, spacer, key), r(icon, label), r(icon, label, spacer, key), divider, r(icon, label))` |
| `organism-menu-icons-words-search-top` | 2 | `c(r(icon, hint, spacer, key), divider, r(label, spacer, count), r(icon, name!, spacer, label)*)` |

**Larger layouts: the whole block on a screen**

- `organism-menu-dropdown` Menu that drops. A short list of acts or choices under the control. Good for: 3 to 10 acts of one kind. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), at[68 20 24 48](sheet4(c(label, label, label, label, label))))`.
- `organism-menu-mega` Wide menu. A panel as wide as the page, with groups of links and one picture. Good for: a site or shop with many parts. Plan: `c(bar*5:9, card8(r(text*5, text*5, text*5, pic:26)):46, gap)`.
- `organism-menu-context` Menu at the pointer. The acts for the thing under the pointer, at its place. Good for: fast work with a mouse, a long press on a phone. Plan: `z(r(side:17, pad(c(head:12, cards4*8)):83), at[50 44 22 42](sheet4(c(label, label, label, label))))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-menu__label` | 94% | middle left | 86% | 81% |
| `o-menu__icon` | 58% | middle left | 61% |  |
| `o-menu__shortcut` | 23% | middle right | 43% |  |
| `o-menu__name` | 16% | middle left | 60% | 13% |
| `o-menu__dot` | 13% | middle left | 25% |  |
| `o-menu__caption` | 10% | top left | 67% |  |
| `o-menu__subtitle` | 10% | middle left | 67% |  |
| `o-menu__hint` | 10% | top left | 100% |  |
| `o-menu__body` | 6% | middle centre | 100% |  |
| `o-menu__chevron` | 6% | bottom right | 50% |  |
| `o-menu__count` | 6% | middle right | 50% |  |
| `o-menu__logo` | 6% | top left | 50% |  |

**Choices**

- Lines: icons and words 48%, words 42%, with faces or logos 10%.
- Order: none 71%, in groups 19%, search on top 10%.
- End: none 71%, shortcuts at the end 23%, arrows at the end 6%.

Rules: COMP-6, AFFORD-13, DLG-4, DENS-9, AFFORD-17, DEPTH-5, DLG-8, COMP-2, COMP-1.

## Tooltip

`molecule-tooltip` · class `m-tooltip`. A few words or values at the pointer. Read 24 times on 24 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-tooltip-one-word` | 16 | `r(dot, label!)` |
| `molecule-tooltip-values` | 6 | `c(label!, r(dot, label, spacer, value)*)` |
| `molecule-tooltip-words-more-than-one-line` | 2 | `c(title!, body, r(icon, label, time, spacer, avatar, name))` |

**Larger layouts: the whole block on a screen**

- `molecule-tooltip-text` Word at the pointer. One line that names or explains the thing under the pointer. Good for: a sign without a word, an exact value in a chart. Plan: `z(pad(c(head:12, card(chart))), at[46 34 22 14](dark3(plain)))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-tooltip__label` | 75% | middle left | 44% | 54% |
| `m-tooltip__dot` | 29% | middle left | 43% |  |
| `m-tooltip__caption` | 25% | bottom left | 50% |  |
| `m-tooltip__value` | 25% | bottom right | 50% | 12% |
| `m-tooltip__name` | 17% | top left | 50% | 12% |
| `m-tooltip__icon` | 12% | middle left | 67% |  |
| `m-tooltip__title` | 8% | top left | 50% | 8% |
| `m-tooltip__body` | 8% | middle centre | 50% |  |
| `m-tooltip__time` | 8% | bottom centre | 50% |  |

**Choices**

- Form: one word 67%, values 25%, words of more than one line 8%.

Rules: DLG-9, AFFORD-9, COLOR-6, DATA-14, COMP-2, COMP-1.

