# Frame

How to read a structure: `README.md` beside this file.

## Top bar

`organism-top-bar` · class `o-top-bar`. Where the person is, what they can search, who they are. Read 994 times on 961 pictures; 3 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-top-bar-logo-left-menu-button-right` | 212 | `r(logo!, spacer, label*, spacer, button)` |
| `organism-top-bar-back-menu-sign-left-signs-right` | 116 | `r(icon-button, spacer, title!, spacer, icon-button)` |
| `organism-top-bar-logo-left-button-right` | 57 | `r(icon-button, logo!, spacer, button-primary, button)` |
| `organism-top-bar-logo-left-menu` | 44 | `r(logo!, spacer, label*)` |
| `organism-top-bar-title-left-signs-right` | 35 | `r(icon, label!, spacer, icon-button*)` |
| `organism-top-bar-logo-left` | 32 | `r(logo!, spacer, link)` |
| `organism-top-bar-logo-left-menu-signs-right` | 31 | `r(label!*, spacer, logo, spacer, caption, box(r(flag, label)), icon-button*)` |
| `organism-top-bar-logo-left-signs-right` | 29 | `r(icon-button, spacer, logo!, spacer, icon-button)` |
| `organism-top-bar-back-menu-sign-left-avatar-right` | 23 | `r(icon-button, spacer, icon-button*, avatar!)` |
| `organism-top-bar-logo-left-avatar-right` | 23 | `r(logo, name!, spacer, icon-button, avatar)` |
| `organism-top-bar-title-left-button-right` | 22 | `r(icon, label!, spacer, button)` |
| `organism-top-bar-back-menu-sign-left-button-right` | 20 | `r(icon-button, spacer, button!, spacer, icon-button)` |
| `organism-top-bar-logo-left-tabs-button-right` | 19 | `r(logo, icon-button, name, subtitle, chevron, icon-button, spacer, segment, link, button-primary!)` |
| `organism-top-bar-title-left` | 19 | `title!` |
| `organism-top-bar-state-phone-left-signs-right` | 18 | `c(r(time, spacer, icon*), r(icon-button, title!, spacer, icon-button))` |
| `organism-top-bar-title-left-menu` | 16 | `r(label!, label, label, spacer, logo, spacer, r(dot, label))` |
| `organism-top-bar-logo-left-search-avatar-right` | 14 | `r(logo!, spacer, box(r(icon, hint)), spacer, r(icon, label), icon-button, avatar)` |
| `organism-top-bar-path-left-signs-right` | 14 | `r(icon, crumb!, spacer, icon-button*, more)` |
| `organism-top-bar-back-menu-sign-left-search-signs-right` | 13 | `r(icon-button, icon, title!, spacer, box(r(icon, hint)), icon-button, icon-button)` |
| `organism-top-bar-logo-left-menu-avatar-right` | 13 | `r(logo!, label, label, r(label, chevron), r(label, chevron), spacer, icon-button, icon-button, avatar)` |
| `organism-top-bar-logo-left-search-signs-right` | 12 | `r(icon-button, logo!, spacer, search, icon-button, icon-button)` |
| `organism-top-bar-title-left-menu-button-right` | 12 | `r(name!, spacer, label, label, label, spacer, r(icon, label, count), button)` |
| `organism-top-bar-path-left-button-right` | 10 | `r(icon, crumb, crumb!, spacer, avatar-group, button, icon-button)` |
| `organism-top-bar-person-left-avatar-right` | 10 | `r(avatar, title!, spacer, icon-button, icon-button)` |

37 more layouts were seen two to 8 times.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-top-bar__button-icon` | 58% | middle right | 49% |  |
| `o-top-bar__logo` | 54% | middle left | 93% | 26% |
| `o-top-bar__label` | 46% | middle centre | 66% | 10% |
| `o-top-bar__icon` | 31% | middle left | 37% |  |
| `o-top-bar__button-primary` | 27% | middle right | 99% | 7% |
| `o-top-bar__name` | 24% | middle left | 76% | 18% |
| `o-top-bar__button-secondary` | 22% | middle right | 86% |  |
| `o-top-bar__title` | 19% | middle centre | 44% | 19% |
| `o-top-bar__chevron` | 19% | middle centre | 49% |  |
| `o-top-bar__avatar` | 18% | middle right | 78% |  |
| `o-top-bar__link` | 17% | middle right | 48% |  |
| `o-top-bar__hint` | 9% | middle centre | 40% |  |

**Choices**

- Left: logo at the left 53%, back or menu sign at the left 20%, title at the left 15%, path at the left 6%, state of the phone at the left 3%, person at the left 2%, search at the left 2%.
- Middle: none 49%, menu 35%, search 10%, tabs 6%.
- Right: button at the right 39%, signs at the right 30%, avatar at the right 15%, none 14%, button and avatar at the right 3%.

Rules: COMP-4, NAV-1, NAV-4, NAV-5, XCON-7, CHOICE-5, AFFORD-10, DENS-6, NAV-10, COMP-2, COMP-1.

## Side navigation

`organism-side-nav` · class `o-side-nav`. The places of the product, in groups. Read 476 times on 432 pictures; 4 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-side-nav-icons-words-one-list` | 87 | `c(logo!, select, r(icon, label)*, label, r(icon, label)*)` |
| `organism-side-nav-icons-words-named-groups` | 84 | `c(select, label, r(icon, label!), r(icon, label)*, label, r(icon, label)*, label, r(icon, label)*, label, r(icon, label))` |
| `organism-side-nav-icons-words-two-blocks-settings-foot` | 62 | `c(r(logo, name!, spacer, chevron), r(icon, label)*, label, r(icon, label), spacer, r(icon, label)*)` |
| `organism-side-nav-icons-words-two-blocks-person-foot` | 39 | `c(r(logo, title!), button-primary, r(icon, label)*, divider, r(icon, label)*, divider, r(icon, label)*, r(avatar, name))` |
| `organism-side-nav-icons-words-named-groups-settings-foot` | 32 | `c(r(logo, name!, spacer, icon-button), label, r(icon, label)*, label, r(icon, label)*, label, r(icon, label)*, spacer, r(icon-button)*)` |
| `organism-side-nav-icons-only-one-list` | 29 | `c(icon-button!*)` |
| `organism-side-nav-icons-words-named-groups-person-foot` | 28 | `c(r(logo, name), label, r(icon, label)*, label, r(dot, label!, spacer, crumb)*, spacer, r(icon, label)*, r(avatar, c(name, subtitle), spacer, chevron))` |
| `organism-side-nav-icons-only-two-blocks-settings-foot` | 26 | `c(logo!, icon-button*, spacer, icon-button*)` |
| `organism-side-nav-icons-only-two-blocks-person-foot` | 23 | `c(logo!, icon-button*, spacer, avatar)` |
| `organism-side-nav-icons-words-named-groups-card-foot` | 20 | `c(r(logo, name, spacer, icon-button), box(r(icon, hint, spacer, key, key)), label, r(icon, label!)*, label, r(icon, label)*, label, r(icon, label), spacer, box(c(title, body, link)), r(icon-button*))` |
| `organism-side-nav-icons-words-two-blocks` | 14 | `c(r(logo, title), divider, r(icon, label!), r(icon, label)*, label, r(icon, label)*)` |
| `organism-side-nav-icons-only-two-blocks` | 8 | `c(icon!, icon*, divider, icon*, divider, icon, icon)` |
| `organism-side-nav-icons-words-two-blocks-card-foot` | 6 | `c(r(icon, label)*, label, r(icon, label), r(chevron, icon, label!), r(image, label)*, r(icon, label)*, spacer, box(c(label, caption, progress-bar)), r(dot, label, spacer, caption))` |
| `organism-side-nav-icons-words-one-list-card-foot` | 4 | `c(r(icon, label)*, label, r(icon, label!), r(chevron, icon, label), r(image, label)*, r(icon, label)*, box(c(label, caption, progress-bar)), r(dot, label, spacer, caption))` |
| `organism-side-nav-words-only-named-groups` | 4 | `c(label*, label, r(label, tag), label*, label!, label*)` |
| `organism-side-nav-icons-only-one-list-person-foot` | 2 | `c(avatar*, avatar!, avatar*)` |
| `organism-side-nav-icons-words-one-list-person-foot` | 2 | `c(logo, box(r(icon, hint)), r(icon, label!)*, box(c(label, r(avatar, name, time)*)))` |
| `organism-side-nav-words-only-named-groups-card-foot` | 2 | `c(name!, label*, divider, label*, spacer, box(c(logo, eyebrow, body, button-primary)))` |
| `organism-side-nav-words-only-one-list` | 2 | `c(r(label!, count), r(label, count)*)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-side-nav__icon` | 83% | middle left | 86% | 6% |
| `o-side-nav__label` | 80% | middle left | 90% | 57% |
| `o-side-nav__logo` | 53% | top left | 95% | 6% |
| `o-side-nav__button-icon` | 52% | top right | 34% | 10% |
| `o-side-nav__name` | 46% | top left | 54% | 16% |
| `o-side-nav__chevron` | 42% | middle right | 28% |  |
| `o-side-nav__avatar` | 28% | bottom left | 61% |  |
| `o-side-nav__caption` | 19% | bottom left | 39% |  |
| `o-side-nav__count` | 17% | middle right | 52% |  |
| `o-side-nav__dot` | 15% | bottom left | 36% |  |
| `o-side-nav__subtitle` | 14% | bottom left | 39% |  |
| `o-side-nav__title` | 11% | top left | 55% |  |

**Choices**

- Lines: icons and words 79%, icons only 18%, words only 2%.
- Order: in two blocks 38%, in named groups 36%, one list 26%.
- Foot: none 48%, settings at the foot 25%, person at the foot 20%, card at the foot 7%.
- Head: none 37%, logo at the top 26%, workspace to switch at the top 17%, search at the top 14%, person at the top 5%.
- Counts: none 74%, counts in the lines 26%.

Rules: COMP-9, CHOICE-5, NAV-2, NAV-3, NAV-5, GEST-6, XCON-7, LAY-5, CRAFT-13, COMP-2, COMP-1.

## Toolbar

`organism-toolbar` · class `o-toolbar`. The tools of the work, always at the same place. Read 445 times on 368 pictures; 4 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-toolbar-signs-only-line` | 123 | `r(icon-button!, icon-button*)` |
| `organism-toolbar-buttons-words-line` | 66 | `r(icon-button, button!*)` |
| `organism-toolbar-values-set-line` | 58 | `r(icon-button, value!, icon-button, icon-button, icon-button, icon-button)` |
| `organism-toolbar-main-button-tools-line` | 48 | `r(icon-button, divider, button, search!, button, button-primary)` |
| `organism-toolbar-views-modes-line` | 47 | `r(button!, button, button, icon-button, icon-button, spacer, segment)` |
| `organism-toolbar-words-line` | 33 | `r(dot, label!, spacer, caption)` |
| `organism-toolbar-name-tools-line` | 21 | `r(icon, name, caption, spacer, icon-button!, icon-button)` |
| `organism-toolbar-icons-words-line` | 19 | `r(box(r(icon, label!, spacer, chevron)), label*)` |
| `organism-toolbar-path-tools-line` | 11 | `r(crumb, crumb!, spacer, icon-button*)` |
| `organism-toolbar-signs-only-column` | 9 | `c(icon-button!*, divider, icon-button)` |
| `organism-toolbar-buttons-words-column` | 3 | `c(label, divider, icon-button!*)` |
| `organism-toolbar-icons-words-column` | 3 | `c(r(icon, label!), r(icon, label), r(icon, label))` |

**Larger layouts: the whole block on a screen**

- `organism-toolbar-selection-bar` Bar for what is chosen. When lines are ticked, a bar with the count and the acts floats at the foot. Good for: one act on many lines. Plan: `z(r(side:17, pad(c(head:12, rows5*9)):83), at[34 84 46 12](dark3(r(label, gap, label, label, label))))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-toolbar__button-icon` | 70% | middle left | 37% | 29% |
| `o-toolbar__icon` | 26% | middle left | 48% |  |
| `o-toolbar__label` | 24% | middle left | 36% | 13% |
| `o-toolbar__button-secondary` | 18% | middle right | 43% |  |
| `o-toolbar__button-primary` | 14% | middle right | 69% | 10% |
| `o-toolbar__input-select` | 10% | middle left | 48% |  |
| `o-toolbar__chevron` | 10% | middle left | 42% |  |
| `o-toolbar__caption` | 10% | middle left | 37% |  |
| `o-toolbar__button-segment` | 9% | middle right | 33% |  |
| `o-toolbar__value` | 8% | middle left | 51% |  |
| `o-toolbar__count` | 7% | middle left | 67% |  |
| `o-toolbar__icon-more` | 6% | middle right | 65% |  |

**Choices**

- Tools: signs only 30%, buttons with words 16%, values to set 13%, main button and tools 11%, views or modes 11%, words 7%, name and tools 5%.
- Direction: in a line 96%, in a column 4%.

Rules: COMP-4, AFFORD-9, AFFORD-13, DLG-9, DENS-9, AFFORD-17, CRAFT-13, COMP-2, COMP-1.

## Page header

`organism-page-header` · class `o-page-header`. The name of the place with its main act. Read 417 times on 398 pictures; 6 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-page-header-title-second-line` | 83 | `c(title!, subtitle)` |
| `organism-page-header-title` | 73 | `r(icon, title!)` |
| `organism-page-header-title-signs-right` | 49 | `r(title!, spacer, icon-button)` |
| `organism-page-header-path-label-then-title` | 40 | `c(r(crumb, icon, label), title!)` |
| `organism-page-header-title-note-one-line` | 28 | `r(title!, spacer, r(icon, caption))` |
| `organism-page-header-title-second-line-button-right` | 22 | `r(c(title!, subtitle), spacer, button)` |
| `organism-page-header-title-second-line-main-button-more-right` | 22 | `r(c(title!, subtitle), spacer, button, button-primary)` |
| `organism-page-header-title-second-line-signs-right` | 15 | `r(avatar, c(name!, subtitle), spacer, icon-button*)` |
| `organism-page-header-title-button-right` | 13 | `r(title!, spacer, button)` |
| `organism-page-header-title-main-button-more-right` | 11 | `r(title!, spacer, button, button-primary)` |
| `organism-page-header-title-choice-right` | 10 | `r(logo, title!, spacer, select, select)` |
| `organism-page-header-path-label-then-title-button-right` | 8 | `c(crumb, r(title!, spacer, icon-button, button, icon-button, icon-button, icon-button))` |
| `organism-page-header-title-second-line-choice-right` | 8 | `r(c(title!, subtitle), spacer, segment)` |
| `organism-page-header-path-label-then-title-main-button-more-right` | 7 | `c(r(link, spacer), r(c(title!, subtitle), badge, spacer, button, button-primary), body)` |
| `organism-page-header-title-note-one-line-signs-right` | 7 | `r(image, title!, caption, spacer, icon-button)` |
| `organism-page-header-path-label-then-title-signs-right` | 6 | `r(icon, chevron, crumb, chevron, title!, spacer, icon-button)` |
| `organism-page-header-title-note-one-line-choice-right` | 5 | `r(icon, title!, tag, caption, spacer, segment)` |
| `organism-page-header-title-note-one-line-main-button-more-right` | 5 | `c(illustration, r(title!, subtitle, spacer, button, button-primary))` |
| `organism-page-header-title-note-one-line-button-right` | 4 | `r(title!, scope, spacer, button*, button)` |
| `organism-page-header-path-label-then-title-choice-right` | 1 | `c(r(link, link), r(title!, spacer, button-group), r(search, tags))` |

**Larger layouts: the whole block on a screen**

- `organism-page-header-inner-page` Title band of an inner page. Trail, title, one sentence and perhaps a small picture; lower than a first band. Good for: every page that is not the home page. Plan: `panel10(c(gap:6, label:12, lbig*1:30, text*2:26, gap))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-page-header__title` | 95% | middle left | 39% | 95% |
| `o-page-header__subtitle` | 32% | bottom left | 83% |  |
| `o-page-header__button-icon` | 23% | middle right | 58% |  |
| `o-page-header__icon` | 23% | middle left | 34% |  |
| `o-page-header__button-secondary` | 16% | middle right | 71% |  |
| `o-page-header__button-primary` | 13% | middle right | 79% |  |
| `o-page-header__label` | 13% | middle right | 31% |  |
| `o-page-header__caption` | 10% | bottom left | 30% |  |
| `o-page-header__body` | 8% | bottom centre | 63% |  |
| `o-page-header__crumb` | 7% | top left | 62% |  |
| `o-page-header__chevron` | 7% | middle right | 25% |  |
| `o-page-header__logo` | 6% | top left | 41% |  |

**Choices**

- Words: title 37%, title and second line 36%, path or label, then title 15%, title and note in one line 12%.
- Right end: none 54%, signs at the right 18%, button at the right 11%, main button and more at the right 11%, choice at the right 6%.
- Sign: none 64%, with an icon 27%, with an avatar 7%, tabs under it 2%.

Rules: COMP-3, COMP-4, NAV-1, NAV-6, HIER-5, HIER-12, AFFORD-10, COPY-1, A11Y-3, COMP-2, COMP-1.

## Section header

`molecule-section-header` · class `m-section-header`. The title line of a block, outside of a box. Read 355 times on 292 pictures; 9 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-section-header-title` | 147 | `title!` |
| `molecule-section-header-small-label-then-title` | 56 | `c(eyebrow, title!, body)` |
| `molecule-section-header-title-second-line` | 56 | `c(title!, body)` |
| `molecule-section-header-title-note-one-line` | 22 | `r(chevron, title!, count)` |
| `molecule-section-header-title-sign-right` | 22 | `r(title!, spacer, icon-button)` |
| `molecule-section-header-title-link-right` | 14 | `r(title!, spacer, link, chevron)` |
| `molecule-section-header-title-button-right` | 8 | `r(title!, spacer, button)` |
| `molecule-section-header-title-second-line-choice-right` | 7 | `r(c(title!, subtitle), spacer, segment)` |
| `molecule-section-header-title-choice-right` | 5 | `r(title!, spacer, segment)` |
| `molecule-section-header-title-note-one-line-link-right` | 4 | `r(label, count, spacer, link!)` |
| `molecule-section-header-title-second-line-button-right` | 4 | `r(c(title!, body), spacer, button)` |
| `molecule-section-header-title-second-line-link-right` | 3 | `c(r(title!, spacer, icon-button), body, r(link, chevron))` |
| `molecule-section-header-title-note-one-line-sign-right` | 2 | `r(chevron, icon, title!, icon, count, spacer, icon-button)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-section-header__title` | 86% | middle centre | 32% | 85% |
| `m-section-header__body` | 15% | bottom centre | 72% |  |
| `m-section-header__subtitle` | 13% | bottom left | 73% |  |
| `m-section-header__label` | 12% | middle left | 43% | 9% |
| `m-section-header__eyebrow` | 12% | top left | 75% |  |
| `m-section-header__icon` | 10% | middle left | 57% |  |
| `m-section-header__chevron` | 8% | middle right | 37% |  |
| `m-section-header__button-icon` | 8% | middle right | 83% |  |
| `m-section-header__tag` | 7% | top left | 48% |  |
| `m-section-header__count` | 7% | middle centre | 54% |  |
| `m-section-header__link` | 6% | middle right | 73% |  |

**Choices**

- Words: title 55%, title and second line 20%, small label, then title 17%, title and note in one line 8%.
- Right end: none 79%, sign at the right 7%, link at the right 6%, button at the right 4%, choice at the right 4%.

Rules: COMP-3, COMP-4, HIER-13, HIER-12, HIER-5, SPACE-4, COPY-2, A11Y-3, COMP-2, COMP-1.

## Bottom navigation

`organism-bottom-nav` · class `o-bottom-nav`. Three to five places, within reach of the thumb. Read 116 times on 110 pictures; 2 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-bottom-nav-icons-words` | 66 | `r(c(icon!, label), c(icon, label)*)` |
| `organism-bottom-nav-icons-only` | 43 | `r(icon!, icon*)` |
| `organism-bottom-nav-only-chosen-place-has-word` | 7 | `r(c(icon!, label), icon*)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-bottom-nav__icon` | 89% | top centre | 35% | 62% |
| `o-bottom-nav__label` | 63% | bottom centre | 59% | 24% |
| `o-bottom-nav__button-icon` | 22% | middle centre | 52% | 12% |
| `o-bottom-nav__badge` | 16% | top centre | 28% |  |
| `o-bottom-nav__avatar` | 9% | top right | 30% |  |

**Choices**

- Places: icons and words 57%, icons only 37%, only the chosen place has its word 6%.
- Main act: none 100%.

Rules: CHOICE-5, NAV-3, NAV-5, LAY-13, SPACE-6, CRAFT-13, COMP-2, COMP-1.

## Floating button

`molecule-floating-button` · class `m-floating-button`. One act that stays over the page. Read 86 times on 76 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-floating-button-sign-only` | 67 | `icon-button!` |
| `molecule-floating-button-sign-word` | 19 | `r(icon, label!)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-floating-button__icon` | 50% | middle centre | 60% | 34% |
| `m-floating-button__button-icon` | 44% | middle centre | 92% | 43% |
| `m-floating-button__label` | 20% | middle left | 76% | 20% |
| `m-floating-button__chevron` | 5% | bottom left | 75% |  |

**Choices**

- Form: sign only 78%, sign and word 22%.

Rules: AFFORD-2, AFFORD-6, AFFORD-9, COMP-2, COMP-1.

## Breadcrumb

`molecule-breadcrumb` · class `m-breadcrumb`. The path to this place. Read 48 times on 48 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-breadcrumb-whole-path` | 22 | `r(crumb, crumb, label!)` |
| `molecule-breadcrumb-whole-path-icons` | 13 | `r(icon, crumb, chevron, icon, label!)` |
| `molecule-breadcrumb-one-step-back-icons` | 9 | `r(icon, crumb!)` |
| `molecule-breadcrumb-one-step-back` | 4 | `r(chevron, crumb!)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-breadcrumb__crumb` | 88% | middle left | 83% | 38% |
| `m-breadcrumb__label` | 50% | middle centre | 62% | 48% |
| `m-breadcrumb__icon` | 40% | middle left | 95% |  |
| `m-breadcrumb__chevron` | 33% | middle left | 62% |  |
| `m-breadcrumb__button-icon` | 10% | middle left | 60% |  |
| `m-breadcrumb__link` | 8% | middle left | 100% | 8% |
| `m-breadcrumb__dot` | 4% | middle right | 50% |  |
| `m-breadcrumb__avatar` | 4% | middle left | 100% |  |

**Choices**

- Form: whole path 73%, one step back 27%.
- Sign: none 54%, with icons 46%.

Rules: NAV-1, NAV-9, NAV-6, LAY-9, COMP-2, COMP-1.

## Status bar

`molecule-status-bar` · class `m-status-bar`. A thin line at the edge with the state of the work. Read 48 times on 45 pictures; 3 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-status-bar-state-acts-two-ends` | 34 | `r(time!, spacer, icon, icon, icon)` |
| `molecule-status-bar-state-acts` | 5 | `r(caption!, link)` |
| `molecule-status-bar-state-only-two-ends` | 5 | `r(dot, label!, spacer, caption)` |
| `molecule-status-bar-state-only` | 4 | `c(caption!, caption)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-status-bar__icon` | 73% | middle right | 86% |  |
| `m-status-bar__time` | 71% | middle left | 88% | 67% |
| `m-status-bar__label` | 25% | middle left | 50% | 12% |
| `m-status-bar__caption` | 17% | middle left | 50% | 10% |
| `m-status-bar__value` | 17% | middle right | 100% |  |
| `m-status-bar__link` | 8% | middle centre | 100% |  |
| `m-status-bar__dot` | 6% | middle left | 67% |  |

**Choices**

- Holds: state and acts 81%, state only 19%.
- Split: two ends 81%, none 19%.

Rules: FEED-1, HIER-4, COMP-2, COMP-1.

## Panel

`organism-panel` · class `o-panel`. A column beside the work with the facts or settings of the chosen thing. Read 36 times on 34 pictures; 1 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-panel-settings-tabs-top` | 4 | `c(label, r(c(image!, label)*), label, r(dot*), label, segment, label, segment, label, r(label, spacer, switch)*, label, select)` |
| `organism-panel-facts-title-top` | 3 | `c(box(caption^), r(icon, c(label, box(r(avatar, name!))), spacer, chevron), r(icon, c(label, box(r(icon, name)))), r(icon, c(label, value), spacer, chevron), r(c(label, value), divider, c(label, value)), c(label, body, body), c(label, v ...` |
| `organism-panel-facts-title-top-one-button` | 3 | `c(title, divider, r(image, c(name!, r(icon, caption), r(icon, caption))), divider, r(c(label, caption), spacer, value), r(icon, label), divider, label, divider, r(label, spacer, value), label, r(input, button), help, r(label, spacer, va ...` |
| `organism-panel-facts-title-top-link` | 2 | `c(title, r(image, c(eyebrow, name!, caption), spacer, price), c(r(label, spacer, value), r(label, spacer, icon, value), r(label, spacer, value), r(label, spacer, value)), divider, r(label, spacer, value), r(label, link, link))` |
| `organism-panel-list-title-close-sign` | 2 | `c(r(icon-button, spacer, icon-button), r(icon, name!, subtitle, spacer, tag), body, divider, title, label, box(r(icon, label, spacer, chevron)), divider, title, body, box(r(icon, name, spacer, close)), box(r(icon, label, hint)))` |
| `organism-panel-settings-tabs-top-link` | 2 | `c(r(icon, title!, badge, spacer, icon-button, icon-button), search, r(chevron, label, spacer, close, link), segment, search, r(checkbox, label, spacer, count)*, link, r(chevron, label, icon), r(checkbox, label, spacer, count)*, r(chevro ...` |
| `organism-panel-words-title-top` | 2 | `r(box(plot-area), c(box(c(eyebrow, title, r(value!, spacer, caption), progress-bar), box(r(box(icon), c(label, value))))))` |

**Larger layouts: the whole block on a screen**

- `organism-panel-drawer` Panel from the side. A panel comes from the right edge over the page and holds one thing. Good for: details or a form without leaving the list. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[62 0 38 100](sheet7(c(title:9, setrows*5, r(ghost, btn):12))))`.
- `organism-panel-docked` Panel that stays beside. The panel takes its own room; the page gets narrower and stays usable. Good for: going through many lines with their details open. Plan: `r(side:15, pad(c(head:11, rows4*9)):56, panel6(c(title:9, pic:26, setrows*4)):29)`.
- `organism-panel-notifications` Panel of notices. The last notices by day, opened from the bell, with read and unread. Good for: a look without leaving the work. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), at[60 10 38 84](sheet5(c(r(title, ghost:26):11, tabs*3:9, list*6))))`.
- `organism-panel-cart` Basket from the side. The goods, the sum and the way to pay, over the shop. Good for: adding and going on. Plan: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[64 0 36 100](sheet6(c(title:8, r(pic:30, text*2):18, r(pic:30, text*2):18, gap, setrows*2:16, btn:11))))`.
- `organism-panel-filters` Panel of filters. Groups of choices at the side or over the list, with the number of results. Good for: sets with 4 filters or more. Plan: `r(side:15, panel5(c(title:8, setrows*7, btn:10)):25, pad(c(head:11, cards3*6)):60)`.
- `organism-panel-bottom-panel` Panel at the foot. A panel comes up from the lower edge and can be made taller. Good for: code, faults, the parts of a chosen line. Plan: `c(r(side:17, pad(c(head:16, rows5*6)):83):64, panel5(c(tabs*3:20, code*6)))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-panel__label` | 92% | middle left | 70% | 6% |
| `o-panel__title` | 72% | top left | 69% | 31% |
| `o-panel__icon` | 69% | middle left | 52% |  |
| `o-panel__value` | 61% | bottom right | 27% | 14% |
| `o-panel__caption` | 61% | bottom left | 27% |  |
| `o-panel__name` | 53% | top left | 53% | 31% |
| `o-panel__button-icon` | 44% | top right | 44% |  |
| `o-panel__image-photo` | 36% | top centre | 38% | 6% |
| `o-panel__body` | 36% | middle centre | 46% |  |
| `o-panel__link` | 28% | top right | 20% |  |
| `o-panel__chevron` | 25% | middle right | 33% |  |
| `o-panel__avatar` | 22% | top left | 38% |  |

**Choices**

- Content: facts 36%, settings 22%, words 17%, image and words 14%, list 11%.
- Head: title on top 39%, title and close sign 31%, tabs on top 25%, none 6%.
- Foot: none 53%, link 22%, one button 17%, two buttons 6%, three buttons or more 3%.

Rules: COMP-3, COMP-4, NAV-1, DENS-1, GEST-1, CHOICE-5, COMP-2, COMP-1.

