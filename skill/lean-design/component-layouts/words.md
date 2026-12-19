# Words

How to read a structure: `README.md` beside this file.

## Alert

`molecule-alert` · class `m-alert`. A banner, an alert, a toast. Read 238 times on 190 pictures; 12 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-alert-one-line-icon` | 39 | `r(icon, body!)` |
| `molecule-alert-title-text-icon` | 32 | `r(icon, c(r(title!, spacer, time), body))` |
| `molecule-alert-one-line-link` | 23 | `r(body!, link)` |
| `molecule-alert-one-line` | 22 | `body!` |
| `molecule-alert-title-text` | 15 | `c(title!, body)` |
| `molecule-alert-title-text-icon-button` | 15 | `r(icon, c(name!, body), spacer, button, close)` |
| `molecule-alert-title-text-icon-only-close-sign` | 13 | `r(icon, c(title!, body), spacer, close)` |
| `molecule-alert-one-line-only-close-sign` | 11 | `r(body!, spacer, close)` |
| `molecule-alert-one-line-button` | 9 | `r(body, link!, button)` |
| `molecule-alert-one-line-icon-button` | 9 | `r(icon, body!, button, spacer, close)` |
| `molecule-alert-one-line-icon-link` | 8 | `r(spacer, icon, body!, link, spacer, close)` |
| `molecule-alert-title-text-link` | 7 | `c(body!, r(body, link))` |
| `molecule-alert-title-text-icon-link` | 6 | `r(icon, c(title!, body, r(link, link)))` |
| `molecule-alert-title-text-only-close-sign` | 6 | `c(r(title!, spacer, close), body)` |
| `molecule-alert-one-line-tag` | 5 | `r(tag, label!, chevron)` |
| `molecule-alert-title-text-button` | 4 | `r(plot-units, c(name!, body), spacer, button, close)` |
| `molecule-alert-one-line-icon-only-close-sign` | 3 | `r(icon, title!, spacer, close)` |
| `molecule-alert-title-text-image-only-close-sign` | 3 | `r(avatar, c(title!, body), spacer, close)` |
| `molecule-alert-title-text-image-button` | 2 | `r(image, c(title!, body, box(c(r(label, value)*)), r(button-primary, button)))` |
| `molecule-alert-one-line-tag-button` | 1 | `r(title!, badge, spacer, button)` |

**Larger layouts: the whole block on a screen**

- `molecule-alert-announcement-bar` Thin line of news. One sentence and a link over the bar of the site. Good for: one thing that is true for a few weeks. Plan: `c(dark2(ctext*1):12, bar:14, pad(plain))`.
- `molecule-alert-toast` Short message at an edge. One line that comes and goes, with an undo. Good for: a thing that went well and needs no answer. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), at[62 82 34 12](dark3(r(label, gap, label))))`.
- `molecule-alert-cookie-consent` Question about cookies. A bar or card at the lower edge with two equal answers. Good for: the first visit to a site. Plan: `z(c(bar:8, pad(c(lbig*2:26, text*3:18, cards3*3))), at[4 78 92 18](sheet5(r(text*2, ghost:16, btn:16))))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-alert__body` | 78% | middle centre | 51% | 40% |
| `m-alert__icon` | 47% | middle left | 77% |  |
| `m-alert__title` | 32% | top left | 86% | 30% |
| `m-alert__icon-close` | 26% | middle right | 84% |  |
| `m-alert__link` | 20% | middle right | 44% |  |
| `m-alert__label` | 18% | middle left | 40% | 10% |
| `m-alert__button-secondary` | 12% | middle right | 59% |  |
| `m-alert__time` | 11% | top right | 48% |  |
| `m-alert__name` | 11% | top left | 62% | 11% |
| `m-alert__button-primary` | 8% | middle right | 58% |  |
| `m-alert__logo` | 6% | middle left | 93% |  |
| `m-alert__caption` | 6% | bottom left | 43% |  |

**Choices**

- Lines: one line 56%, title and text 44%.
- Sign: icon 53%, none 41%, tag 3%, image 3%.
- Act: none 48%, link 19%, button 17%, only a close sign 16%.

Rules: COMP-4, COMP-10, ERR-3, DLG-9, FEED-9, COLOR-7, HIER-10, A11Y-5, COPY-3, COMP-2, COMP-1.

## Message

`molecule-message` · class `m-message`. One turn of a talk, or one letter. Read 174 times on 98 pictures; 4 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-message-words-only-page` | 49 | `body!` |
| `molecule-message-words-only-bubble` | 38 | `box(body!)` |
| `molecule-message-avatar-left-page` | 22 | `r(avatar, c(r(name!, time), body, r(tag*)))` |
| `molecule-message-avatar-left-bubble` | 16 | `r(avatar, c(r(name, time), box(body!)))` |
| `molecule-message-avatar-left-page-acts` | 10 | `c(r(avatar, c(name!, r(subtitle, chevron)), spacer, icon-button, icon-button), body)` |
| `molecule-message-avatar-left-bubble-acts` | 8 | `r(avatar, c(r(name!, time), body, box(r(icon, c(name, caption))), r(box(r(icon*, count)), box(r(icon, count)), icon-button)))` |
| `molecule-message-words-only-page-acts` | 7 | `c(body!, body, r(icon-button*))` |
| `molecule-message-name-words-bubble` | 4 | `box(c(box(c(name, body)), body!, r(box(r(icon, count))*), r(spacer, time, icon)))` |
| `molecule-message-name-words-page-acts` | 4 | `c(r(name!, spacer, more, time), subtitle, body, r(caption, icon))` |
| `molecule-message-words-only-bubble-acts` | 4 | `c(body!, title, box(r(icon, c(value, caption), spacer, icon-button)), r(dot, body)*, title)` |
| `molecule-message-avatar-bubble` | 3 | `c(name>, r(box(c(body!, icon)), avatar), time>)` |
| `molecule-message-avatar-page` | 3 | `r(play, c(r(dot, plot-bars!), r(caption, spacer, time)), z(avatar, icon@br))` |
| `molecule-message-name-words-page` | 3 | `c(r(c(name!, caption, caption), spacer, time), divider, body, r(icon, c(name, caption), spacer, chevron))` |
| `molecule-message-avatar-page-acts` | 2 | `c(title!, r(avatar, c(name, subtitle, subtitle), spacer, time), body, button)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-message__body` | 94% | middle centre | 76% | 72% |
| `m-message__name` | 37% | top left | 80% | 20% |
| `m-message__time` | 36% | top right | 25% |  |
| `m-message__avatar` | 33% | middle left | 70% |  |
| `m-message__icon` | 26% | bottom left | 24% |  |
| `m-message__caption` | 18% | bottom left | 32% |  |
| `m-message__label` | 14% | top left | 36% |  |
| `m-message__button-icon` | 14% | bottom left | 33% |  |
| `m-message__tag` | 9% | bottom left | 40% |  |
| `m-message__dot` | 8% | middle left | 50% |  |
| `m-message__subtitle` | 7% | top left | 54% |  |
| `m-message__link` | 7% | bottom left | 33% |  |

**Choices**

- Person: words only 56%, avatar at the left 32%, name and words 6%, with an avatar 5%.
- Ground: on the page 57%, in a bubble 43%.
- Act: none 79%, with acts 21%.
- Time: none 55%, with its time 45%.

Rules: COMP-6, GEN-1, GEN-2, GEST-1, AFFORD-7, LOC-1, TYPE-4, COMP-2, COMP-1.

## Text block

`molecule-text-block` · class `m-text-block`. A title and running text. Read 98 times on 95 pictures; 1 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-text-block-one-title-text` | 21 | `c(title!, body)` |
| `molecule-text-block-text-alone` | 18 | `c(body!, body)` |
| `molecule-text-block-several-titles-text-points` | 12 | `c(title!, r(icon, link, time), body, body, title, body, r(dot, body)*, body*)` |
| `molecule-text-block-one-title-text-points` | 11 | `c(title!, body*, label, r(dot, body)*)` |
| `molecule-text-block-one-title-text-image` | 6 | `c(time, title!, caption, caption, body, body, image, icon-button^)` |
| `molecule-text-block-one-title-text-small-line-top` | 6 | `c(caption, title!, body*)` |
| `molecule-text-block-several-titles-text-image` | 6 | `c(title!, body, tag, box(c(r(icon, label), body)), title, r(checkbox, body)*, image)` |
| `molecule-text-block-text-alone-button-link` | 4 | `c(label!, body*, label, body, label, link)` |
| `molecule-text-block-several-titles-text-small-line-top` | 3 | `c(r(avatar, name, time), body, body, body, body, body, body, box(body), body, title!, body, caption)` |
| `molecule-text-block-text-alone-small-line-top` | 3 | `c(caption, body, body!, body*)` |
| `molecule-text-block-one-title-text-button-link` | 2 | `c(r(title!, tag, spacer, button), body*, r(button, button, spacer, button))` |
| `molecule-text-block-several-titles-text` | 2 | `c(title!, body, title, body*, title, body*)` |
| `molecule-text-block-several-titles-text-button-link` | 2 | `c(crumb, r(title!, spacer, button), title, r(link, body)*, title, body, link*)` |
| `molecule-text-block-text-alone-points` | 2 | `c(body!, r(dot, body)*, caption*, button-primary)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-text-block__body` | 96% | middle centre | 79% | 29% |
| `m-text-block__title` | 70% | top left | 81% | 67% |
| `m-text-block__caption` | 22% | bottom left | 41% |  |
| `m-text-block__label` | 21% | middle left | 38% |  |
| `m-text-block__tag` | 14% | top left | 43% |  |
| `m-text-block__icon` | 14% | top left | 43% |  |
| `m-text-block__link` | 14% | bottom left | 36% |  |
| `m-text-block__dot` | 14% | middle left | 86% |  |
| `m-text-block__time` | 10% | top left | 50% |  |
| `m-text-block__image-photo` | 10% | bottom centre | 50% |  |
| `m-text-block__subtitle` | 9% | top left | 78% |  |
| `m-text-block__name` | 8% | middle left | 50% |  |

**Choices**

- Form: one title with text 47%, text alone 28%, several titles with text 26%.
- Extra: none 42%, points 26%, small line on top 12%, image 12%, button or link 8%.

Rules: COMP-3, TYPE-4, TYPE-2, TYPE-3, HIER-2, COPY-2, SPACE-4, TYPE-6, COMP-2, COMP-1.

## Empty state

`molecule-empty-state` · class `m-empty-state`. What will stand here, and the one act that fills it. Read 63 times on 38 pictures; 12 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-empty-state-icon-top-one-button` | 10 | `c(icon, title!, body, button-primary)` |
| `molecule-empty-state-illustration-top-two-buttons` | 9 | `c(illustration, title!, body, r(button-primary, button))` |
| `molecule-empty-state-words-only-no-act` | 9 | `c(title!, body)` |
| `molecule-empty-state-icon-top-no-act` | 7 | `c(icon, title!, body)` |
| `molecule-empty-state-illustration-top-no-act` | 6 | `c(image, title!, body, button-group)` |
| `molecule-empty-state-illustration-top-one-button` | 6 | `c(illustration, title!, body, button-primary)` |
| `molecule-empty-state-icon-top-two-buttons` | 5 | `c(icon, title!, body, r(button-primary, button))` |
| `molecule-empty-state-words-only-one-button` | 5 | `c(avatar-group, title!, body, button-primary)` |
| `molecule-empty-state-words-only-two-buttons` | 3 | `c(avatar-group, c(title!, body), r(button, button-primary))` |
| `molecule-empty-state-icon-top-link` | 2 | `c(c(title, body, link), tab, r(c(r(dot, value), label)*), c(icon, title!, body))` |
| `molecule-empty-state-words-only-link` | 1 | `c(c(title!, body), search, link)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-empty-state__title` | 87% | middle left | 49% | 81% |
| `m-empty-state__body` | 83% | middle centre | 60% | 6% |
| `m-empty-state__button-primary` | 51% | bottom left | 97% |  |
| `m-empty-state__icon` | 43% | top left | 67% |  |
| `m-empty-state__button-secondary` | 35% | bottom left | 95% |  |
| `m-empty-state__image-illustration` | 25% | top centre | 94% |  |
| `m-empty-state__label` | 11% | top left | 43% |  |
| `m-empty-state__button-group` | 10% | bottom left | 83% |  |
| `m-empty-state__image-photo` | 8% | top centre | 60% |  |
| `m-empty-state__avatar-group` | 8% | top left | 100% |  |
| `m-empty-state__caption` | 6% | middle left | 50% |  |
| `m-empty-state__value` | 6% | top left | 50% |  |

**Choices**

- On top: icon on top 38%, illustration on top 33%, words only 29%.
- Act: no act 35%, one button 33%, two buttons 27%, link 5%.
- Text: text under the title 92%, none 8%.

Rules: COMP-11, EMPTY-1, EMPTY-2, COPY-3, AFFORD-10, COMP-2, COMP-1.

## Feed

`organism-feed` · class `o-feed`. Posts or events, the newest first. Read 0 times on 45 pictures; 0 design systems publish it.


**Layouts: the whole block on a screen**

- `organism-feed-activity` Who did what. Short lines: a face, a sentence, how long ago. Good for: following a team or a record. Plan: `c(back:9, pad5(c(title:8, list*9)))`.
- `organism-feed-stream` Stream of posts. One column of cards, the newest first, without an end. Good for: new things from many sources. Plan: `c(back:9, pad5(c(r(face:16, text*2):10, pic:32, r(face:16, text*2):10, pic:32)), tabbar:11)`.
- `organism-feed-full-screen` One post per screen. One film or picture fills the screen; a swipe up brings the next. Good for: short films. Plan: `z(film, at[84 42 12 40](c(face, face, face, face)), at[6 82 70 12](text*2), at[0 92 100 8](tabbar))`.

Rules: COMP-6, CHOICE-8, FEED-1, COMP-2, COMP-1.

## Conversation

`organism-conversation` · class `o-conversation`. Messages of two or more, in order. Read 0 times on 44 pictures; 0 design systems publish it.


**Layouts: the whole block on a screen**

- `organism-conversation-bubbles` Bubbles. My words stand at the right, theirs at the left, in the order of time. Good for: people who talk in turns. Plan: `c(back:9, pad5(c(chat*6, composer:12)))`.
- `organism-conversation-threaded` Answers under answers. An answer is moved in under what it answers; a line joins them. Good for: public talk with side topics. Plan: `c(back:9, pad5(c(r(face:12, text*3):18, r(gap:10, face:12, text*3):18, r(gap:20, face:12, text*2):14, r(face:12, text*3):18, r(gap:10, face:12, text*2))))`.
- `organism-conversation-comments` Comments. Short texts with face, name and time, and a field on top. Good for: an article, a product, a task. Plan: `pad8(c(r(face:7, field):24, r(face:7, text*2), r(gap:7, face:7, text*2)))`.

Rules: COMP-6, CHOICE-8, GEST-1, COMP-2, COMP-1.

## Quote

`molecule-quote` · class `m-quote`. The words of one person, set apart. Read 34 times on 28 pictures; 4 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-quote-words-first-avatar` | 15 | `c(body!, r(avatar, c(name, subtitle)))` |
| `molecule-quote-words-first` | 6 | `c(body!, name, subtitle)` |
| `molecule-quote-person-beside-words-image` | 4 | `z(image, box(c(name!, subtitle, body, r(icon-button*)))@mr)` |
| `molecule-quote-person-beside-words-avatar` | 3 | `r(avatar, c(name, subtitle, body!))` |
| `molecule-quote-person-logo-first` | 2 | `c(icon, body!, caption, spacer, r(icon, link))` |
| `molecule-quote-person-logo-first-avatar` | 2 | `c(r(avatar, c(name!, subtitle), spacer, icon), body)` |
| `molecule-quote-words-first-image` | 2 | `r(image, c(icon, body!, c(name, subtitle), r(icon-button, icon-button)))` |

**Larger layouts: the whole block on a screen**

- `molecule-quote-single-large` One voice, large. One sentence of a customer, with face, name and role. Good for: one strong voice. Plan: `pad10(r(gap:14, quote, gap:14))`.
- `molecule-quote-wall` Wall of voices. Many short quotes as cards, in columns of different height. Good for: many people, many fields. Plan: `pad6(r(c(card3(text*3):44, card3(text*4)), c(card3(text*5):58, card3(text*2)), c(card3(text*2):36, card3(text*5)), c(card3(text*4):52, card3(text*3))))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-quote__body` | 100% | top centre | 59% | 79% |
| `m-quote__name` | 85% | bottom left | 52% | 12% |
| `m-quote__subtitle` | 68% | bottom left | 57% |  |
| `m-quote__avatar` | 59% | bottom left | 60% |  |
| `m-quote__icon` | 29% | top left | 70% |  |
| `m-quote__image-photo` | 18% | middle centre | 33% |  |
| `m-quote__button-icon` | 12% | bottom left | 50% |  |
| `m-quote__label` | 9% | bottom left | 33% |  |
| `m-quote__dot` | 9% | bottom left | 67% |  |
| `m-quote__caption` | 9% | bottom left | 33% |  |
| `m-quote__value` | 6% | bottom left | 100% |  |
| `m-quote__button-pager` | 6% | bottom centre | 50% |  |

**Choices**

- First: words first 68%, person beside the words 21%, person or logo first 12%.
- Sign: avatar 59%, none 24%, image 18%.

Rules: TYPE-4, HIER-1, DATA-12, TYPE-8, COMP-2, COMP-1.

## Document

`organism-document` · class `o-document`. A sheet as it is printed or sent: an invoice, a receipt, a letter. Read 28 times on 28 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-document-running-text-title-top` | 9 | `z(c(title!, c(title, body)*), illustration@tr)` |
| `organism-document-lines-amounts-title-top` | 7 | `c(title!, c(r(label, value)*), r(c(name, body*), c(label, name, body*)), value, c(r(column-head*), r(name, value, label, value*)), c(r(label, value)*))` |
| `organism-document-lines-amounts` | 5 | `c(c(name, caption), divider, c(label, time), divider, r(label, spacer, value)*, divider, r(label, spacer, value)*, r(label, spacer, total!), divider, image, caption, label)` |
| `organism-document-lines-amounts-logo-top` | 2 | `c(r(logo, spacer, tag), title!, tags, body, label, r(box(c(image, r(name, price), caption, tag))*), r(box(c(r(icon, label), name, body))*), box(c(r(label, value)*, divider, r(label, value), box(r(icon, caption)))))` |
| `organism-document-titles-facts-title-top` | 2 | `c(r(c(name!, subtitle), spacer, c(title, caption)), divider, r(c(label, value), c(label, value), c(label, value)), r(c(label, avatar, name, caption*), c(label, avatar, name, caption*)), divider, label, caption)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-document__title` | 75% | top left | 71% | 61% |
| `o-document__label` | 75% | middle left | 71% |  |
| `o-document__body` | 68% | middle centre | 74% |  |
| `o-document__caption` | 64% | bottom left | 39% |  |
| `o-document__value` | 61% | middle right | 41% |  |
| `o-document__name` | 61% | middle left | 47% | 14% |
| `o-document__image-photo` | 39% | bottom centre | 45% | 7% |
| `o-document__icon` | 29% | middle left | 50% |  |
| `o-document__total` | 29% | middle right | 50% | 14% |
| `o-document__column-head` | 25% | top centre | 43% |  |
| `o-document__subtitle` | 21% | top left | 83% |  |
| `o-document__time` | 14% | top left | 50% |  |

**Choices**

- Content: lines with amounts 50%, running text 36%, titles and facts 14%.
- Head: title on top 64%, none 25%, logo on top 11%.

Rules: COMP-3, DATA-2, TYPE-1, TABLE-5, COMP-2, COMP-1.

## Code block

`molecule-code-block` · class `m-code-block`. Lines of code or a terminal. Read 26 times on 25 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-code-block-code-alone` | 8 | `c(body!*)` |
| `molecule-code-block-name-top` | 7 | `r(label*, body!*)` |
| `molecule-code-block-name-top-sign-copy` | 6 | `c(r(icon, name, spacer, icon, label), r(c(count*), body!))` |
| `molecule-code-block-tabs-top-sign-copy` | 5 | `c(r(dot*, tab, icon-button), body!, r(spacer, logo))` |

**Larger layouts: the whole block on a screen**

- `molecule-code-block-numbered-lines` Numbered lines of code. Lines with their numbers; added and removed ones carry a ground; a title and a copy act on top. Good for: a change to read, a piece to copy. Plan: `pad10(card(c(r(label:30, gap, btn:10):10, code)))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-code-block__body` | 100% | middle centre | 77% | 92% |
| `m-code-block__label` | 35% | middle left | 44% |  |
| `m-code-block__button-icon` | 31% | top right | 100% |  |
| `m-code-block__count` | 23% | middle left | 100% |  |
| `m-code-block__name` | 23% | top left | 67% |  |
| `m-code-block__dot` | 19% | top left | 100% |  |
| `m-code-block__caption` | 15% | top centre | 25% |  |
| `m-code-block__icon` | 15% | top left | 50% |  |
| `m-code-block__logo` | 15% | bottom right | 100% |  |
| `m-code-block__button-tab` | 12% | top centre | 100% |  |
| `m-code-block__title` | 8% | top left | 100% |  |
| `m-code-block__tag` | 8% | top right | 50% |  |

**Choices**

- Head: name on top 50%, code alone 31%, tabs on top 19%.
- Act: none 58%, sign to copy 42%.

Rules: TYPE-5, LAY-9, COLOR-6, AFFORD-9, COMP-2, COMP-1.

## Post

`organism-post` · class `o-post`. Who, when, the words, the image, the ways to answer. Read 22 times on 16 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-post-words-only-ways-answer` | 9 | `r(avatar, c(r(name, spacer, r(count, icon), time), body!, body, body*, r(r(icon, count), spacer, icon-button, icon-button)))` |
| `organism-post-words-only-person-top-ways-answer` | 3 | `c(r(avatar, name!, time, spacer, button-primary), body, plot-hbars, caption, r(r(icon, count), r(icon, count), icon-button, icon-button))` |
| `organism-post-words-then-image` | 2 | `c(r(logo, label, spacer, time), r(c(title!, body, spacer, caption), image))` |
| `organism-post-words-then-image-ways-answer` | 2 | `c(r(time, spacer, icon-button, more), r(body!, tag), image, r(icon, caption), r(box(r(icon, count))*), c(r(eyebrow, count, spacer, link), r(avatar, name, body)*))` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-post__body` | 100% | middle centre | 55% | 32% |
| `o-post__time` | 82% | top right | 33% |  |
| `o-post__name` | 77% | top left | 82% | 41% |
| `o-post__avatar` | 73% | middle left | 44% |  |
| `o-post__icon` | 68% | bottom left | 40% |  |
| `o-post__count` | 55% | bottom centre | 33% |  |
| `o-post__icon-more` | 45% | top right | 100% |  |
| `o-post__button-icon` | 41% | top right | 56% |  |
| `o-post__caption` | 41% | middle left | 33% |  |
| `o-post__subtitle` | 32% | top centre | 57% |  |
| `o-post__tag` | 27% | top right | 50% |  |
| `o-post__label` | 27% | bottom left | 50% |  |

**Choices**

- Order: words only 64%, words, then image 27%, image, then words 9%.
- Person: none 68%, person on top 32%.
- Answers: ways to answer 77%, none 23%.

Rules: HIER-1, SPACE-4, AFFORD-3, AFFORD-13, LOC-1, COMP-2, COMP-1.

## Accordion

`organism-accordion` · class `o-accordion`. Lines that open to show their text. Read 15 times on 12 pictures; 3 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-accordion-sign-right` | 7 | `c(r(label!, spacer, chevron), divider)*` |
| `organism-accordion-sign-left` | 4 | `r(icon, name!, tag, spacer, label, chevron)` |
| `organism-accordion-no-sign-one-open` | 2 | `c(box(c(title!, body)), c(label, divider)*)` |
| `organism-accordion-sign-right-one-open` | 2 | `c(title!, subtitle, search, c(box(r(title, spacer, chevron))*))` |

**Larger layouts: the whole block on a screen**

- `organism-accordion-faq` Questions. Questions as lines that open; the first one is open. Good for: the last doubts before the act. Plan: `pad8(r(lbig*2:34, c(panel2(title):20, text*2:26, panel2(title):20, panel2(title):20)))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-accordion__label` | 73% | middle left | 73% | 47% |
| `o-accordion__chevron` | 73% | middle right | 55% |  |
| `o-accordion__title` | 40% | top left | 67% | 40% |
| `o-accordion__icon` | 40% | middle left | 50% |  |
| `o-accordion__body` | 20% | bottom centre | 67% |  |
| `o-accordion__link` | 13% | bottom left | 50% | 7% |

**Choices**

- Sign: sign at the right 60%, sign at the left 27%, no sign 13%.
- Text: none 73%, one open 27%.
- Head: none 80%, title on top 20%.

Rules: COMP-6, DENS-1, AFFORD-2, COMP-2, COMP-1.

## Skeleton

`molecule-skeleton` · class `m-skeleton`. Grey shapes where the content will stand. Read 4 times on 3 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-skeleton-shapes-images-lines` | 3 | `c(caption, r(image!*), caption, caption, g6(image*))` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-skeleton__image-photo` | 50% | middle centre | 100% | 50% |
| `m-skeleton__caption` | 50% | top left | 50% |  |

**Choices**

- Form: shapes of images and lines 75%, lines 25%.

Rules: COMP-11, FEED-1, PERF-1, COMP-2, COMP-1.

