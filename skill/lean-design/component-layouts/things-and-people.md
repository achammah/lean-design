# Things and people

How to read a structure: `README.md` beside this file.

## Card

`molecule-card` · class `m-card`. One thing in a box: its image, its name, a few facts, its act. Read 871 times on 573 pictures; 23 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-card-words-only` | 53 | `c(title!, body)` |
| `molecule-card-image-top` | 38 | `c(image!, name, subtitle)` |
| `molecule-card-words-only-small-note` | 34 | `r(badge, c(name!, caption), spacer, dot)` |
| `molecule-card-plot-card` | 28 | `c(r(box(icon), label), box(r(c(value!, r(delta, compare)), spacer, plot-spark)))` |
| `molecule-card-figure-first` | 26 | `r(c(value!, label), c(value, label))` |
| `molecule-card-icon-left` | 25 | `r(icon, c(title!, body))` |
| `molecule-card-words-only-sign-act` | 24 | `c(title!, g2(icon-button*))` |
| `molecule-card-words-only-tags` | 24 | `c(name!, tag, r(icon, label, spacer, badge, avatar))` |
| `molecule-card-image-top-tags` | 23 | `c(z(image!, tag@tl), name, subtitle)` |
| `molecule-card-plot-card-small-note` | 23 | `c(r(icon, label, spacer, value!), plot-spark, r(caption, spacer, caption))` |
| `molecule-card-plot-card-tags` | 21 | `c(r(plot-bars*, dot), body!, r(label, tag), body)` |
| `molecule-card-figure-first-small-note` | 15 | `c(r(icon, spacer, caption, value!, unit), label)` |
| `molecule-card-icon-top` | 15 | `c(icon, title!, body)` |
| `molecule-card-words-only-one-button` | 15 | `c(title!, body, button-primary)` |
| `molecule-card-image-top-small-note` | 13 | `c(z(image, logo@bm), name!, subtitle, caption)` |
| `molecule-card-figure-first-tags` | 12 | `c(r(label, spacer, tag), value!, divider, r(avatar-group, count, spacer, caption))` |
| `molecule-card-words-image` | 12 | `z(illustration, c(icon, title!)@tl, label@br)` |
| `molecule-card-icon-left-small-note` | 11 | `r(icon, c(title!, caption))` |
| `molecule-card-words-only-one-button-small-note` | 11 | `c(title, name!, caption, button-primary)` |
| `molecule-card-words-only-sign-act-tags` | 11 | `c(name!, body, tags, r(time, spacer, icon-button*))` |
| `molecule-card-image-top-sign-act-tags` | 10 | `c(image, name!, tags, r(caption, dot, time, spacer, icon-button*))` |
| `molecule-card-image-under-words` | 10 | `c(c(title!, body), image)` |
| `molecule-card-words-only-two-buttons-more` | 10 | `c(icon-button, title!, body, r(button-primary, button))` |
| `molecule-card-control-card` | 9 | `r(label!, c(title, r(checkbox, body), r(checkbox, body)))` |

94 more layouts were seen two to 9 times.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-card__title` | 44% | top left | 70% | 34% |
| `m-card__icon` | 41% | top left | 33% |  |
| `m-card__label` | 40% | middle left | 27% |  |
| `m-card__name` | 38% | top left | 45% | 27% |
| `m-card__body` | 36% | bottom centre | 39% |  |
| `m-card__value` | 34% | middle left | 26% | 19% |
| `m-card__caption` | 33% | bottom left | 35% |  |
| `m-card__image-photo` | 24% | top centre | 39% | 7% |
| `m-card__tag` | 19% | top left | 26% |  |
| `m-card__subtitle` | 18% | top left | 41% |  |
| `m-card__button-icon` | 13% | top right | 30% |  |
| `m-card__button-secondary` | 10% | bottom left | 46% |  |

**Choices**

- Body: words only 26%, image on top 15%, plot in the card 12%, figure first 11%, icon at the left 8%, image at the left 6%, image under the words 5%.
- Foot: none 61%, sign to act 16%, one button 13%, link 6%, two buttons or more 4%.
- Extra: none 45%, small note 25%, tags 21%, progress 6%, price 3%.
- Text: running text 36%, second line 35%, name only 28%.

Rules: COMP-4, COMP-5, GEST-5, SPACE-4, HIER-1, AFFORD-2, DEPTH-3, LAY-9, DENS-3, COMP-2, COMP-1.

## Media

`molecule-media` · class `m-media`. An image or video with what lies on it. Read 299 times on 276 pictures; 3 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-media-image-nothing` | 145 | `image!` |
| `molecule-media-illustration-nothing` | 31 | `illustration!` |
| `molecule-media-image-words-bottom-left` | 13 | `z(image!, c(caption, title)@bl)` |
| `molecule-media-image-sign-top-left` | 9 | `z(image!, icon-button@tl, icon-button@tr)` |
| `molecule-media-image-words-top-left` | 8 | `z(image!, caption@tl, caption@tr, caption@bl, caption@br)` |
| `molecule-media-image-words-middle` | 7 | `z(image, c(label, value!, button)@mm)` |
| `molecule-media-large-image-small-ones-nothing` | 6 | `r(image!*)` |
| `molecule-media-illustration-words-middle` | 5 | `z(illustration, c(tag, box(r(avatar, c(name!, caption), spacer, value)))@mm)` |
| `molecule-media-illustration-words-top-left` | 5 | `z(illustration!, c(value, caption)@tl)` |
| `molecule-media-image-tag-top-left` | 5 | `z(image!, tag@tl)` |
| `molecule-media-image-sign-bottom-right` | 4 | `z(image!, avatar@bl, icon-button@br)` |
| `molecule-media-image-words-top` | 4 | `z(image, r(logo, c(name!, link))@tm, tag@bl, tag@mr)` |
| `molecule-media-video-words-bottom-left` | 4 | `z(video!, c(box(r(icon, label)), name, caption)@bl)` |
| `molecule-media-illustration-words-top` | 3 | `z(illustration!, title@tm)` |
| `molecule-media-image-sign-middle` | 3 | `z(image!, icon@mm)` |
| `molecule-media-image-sign-top-right` | 3 | `z(image!, icon-button@tr)` |
| `molecule-media-image-words-under` | 3 | `c(image!, caption, caption)` |
| `molecule-media-video-sign-middle` | 3 | `z(video!, play@mm)` |
| `molecule-media-illustration-tag-top-right` | 2 | `z(image!, tag@tr, tag@bl, illustration@br, r(dot*, spacer, icon-button*)@tl)` |
| `molecule-media-image-tag-bottom-left` | 2 | `z(image!, tag@bl, button-primary@br)` |
| `molecule-media-image-tag-middle` | 2 | `z(image!, tag@mm)` |
| `molecule-media-image-tag-top-right` | 2 | `z(image!, tag@tr, tag@bl)` |
| `molecule-media-image-words-bottom` | 2 | `z(image!, r(icon, label, time)@bm)` |
| `molecule-media-image-words-over` | 2 | `c(box(r(label, value, label, value)), r(icon, caption), image!)` |

2 more layouts were seen two to 2 times.

**Larger layouts: the whole block on a screen**

- `molecule-media-cover` One large cover. One item in front, its neighbours cut at the sides. Good for: a chosen few: films, cards, wallets. Plan: `c(back:9, pad4(c(r(pic:8, pic, pic:8):56, cbig*1:8, ctext*2:10, gap, btn:11)))`.
- `molecule-media-before-after` Two states under one divider. Two pictures lie on each other; the hand moves the line between them. Good for: before and after, old and new. Plan: `pad(z(pic, at[50 0 50 100](panel(gap)), at[49.4 0 1.2 100](accent), at[46 42 8 16](fab)))`.
- `molecule-media-hotspots` Picture with points. Points on a picture; a press on one shows what the thing is. Good for: a room to buy, a machine to explain. Plan: `z(pic, at[24 40 4 6](accent), at[52 62 4 6](accent), at[68 30 4 6](accent), at[56 34 26 30](card3(c(title:24, text*2, btn:28))))`.
- `molecule-media-scrub` One thing moved through time. The thing stands large; a ruler under it has one mark for each date; the hand draws it along. Good for: growth, versions, years of work. Plan: `pad10(c(pic:74, gap:7, ruler:7, gap:5, r(gap:34, btn:18, gap):9))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-media__image-photo` | 79% | middle centre | 96% | 76% |
| `m-media__image-illustration` | 17% | middle centre | 90% | 14% |
| `m-media__caption` | 11% | bottom left | 39% |  |
| `m-media__tag` | 9% | top left | 36% |  |
| `m-media__label` | 9% | top left | 27% |  |
| `m-media__button-icon` | 8% | top centre | 28% |  |
| `m-media__icon` | 7% | middle centre | 32% |  |
| `m-media__title` | 5% | middle left | 38% |  |
| `m-media__value` | 5% | middle centre | 36% |  |
| `m-media__name` | 4% | bottom left | 33% |  |

**Choices**

- Form: image 75%, illustration 17%, video 4%, large image with small ones 3%, map picture 1%.
- On it: nothing on it 62%, words bottom left 6%, words top left 4%, words middle 4%, sign top left 3%, tag top left 2%, words top 2%.

Rules: COLOR-9, CRAFT-9, LAY-12, A11Y-2, PERF-6, LAY-8, COMP-2, COMP-1.

## Card grid

`organism-card-grid` · class `o-card-grid`. Cards of equal rank, side by side. Read 0 times on 155 pictures; 0 design systems publish it.


**Layouts: the whole block on a screen**

- `organism-card-grid-plain` Cards. Each item is a box with a picture or sign, a name and one or two facts. Good for: items a person picks by look and one fact. Plan: `r(side:17, pad(c(head:11, cards4*8)):83)`.
- `organism-card-grid-wide-rows` Cards as wide rows. Picture at the left, words in the middle, price or act at the right. Good for: homes, trips, jobs: each item has 4 to 6 facts. Plan: `pad(c(head:11, card3(r(pic:24, text*4, c(figure, btn):16)), card3(r(pic:24, text*4, c(figure, btn):16)), card3(r(pic:24, text*4, c(figure, btn):16))))`.
- `organism-card-grid-categories` Kinds as tiles. Large tiles with a picture and a word lead into the parts of the shop. Good for: a way in for people who browse. Plan: `pad6(r(z(pic, at[8 72 60 16](big)):40, g2(pic*4):60))`.
- `organism-card-grid-versions` Versions side by side. Two or four versions of one result in a small grid, each with its own acts. Good for: choosing among drafts, pictures, titles. Plan: `r(side:17, pad(c(gap:4, g2(card3(c(pic, label:12))*4), composer:15)):83)`.
- `organism-card-grid-articles` Articles. Three cards with picture, title and date. Good for: a way on for readers. Plan: `pad8(cards3*3)`.
- `organism-card-grid-people` Portraits. Portraits in a grid, with name and role. Good for: faces behind a service. Plan: `pad8(g5(c(face:60, ctext*2)*5))`.
- `organism-card-grid-products` Row of goods. Product cards that move sideways, with price and a quick act. Good for: a shop or a page that sells things. Plan: `pad6(c(title:16, peek*5))`.

Rules: CHOICE-7, LAY-11, SPACE-4, LAY-5, COMP-2, COMP-1.

## Record header

`organism-record-header` · class `o-record-header`. The head of one record: a product, a company, a place. Read 93 times on 88 pictures; 3 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-record-header-icon-left-tags` | 11 | `r(icon, name!, tag, icon, value, icon, time)` |
| `organism-record-header-words-only` | 9 | `c(title!, caption)` |
| `organism-record-header-icon-left` | 7 | `r(logo, c(title!, subtitle), spacer, avatar-group, count)` |
| `organism-record-header-words-only-price-value` | 6 | `c(title, r(price!, old-price))` |
| `organism-record-header-words-only-tags` | 5 | `r(c(title!, subtitle), spacer, label, value, tag)` |
| `organism-record-header-icon-left-price-value` | 4 | `c(title!, price, r(icon, label))` |
| `organism-record-header-icon-left-facts-under-name` | 3 | `r(logo, c(name!, subtitle), spacer, box(value)*)` |
| `organism-record-header-icon-left-signs-act` | 3 | `c(r(icon, title!, spacer, more), r(avatar-group, caption), body)` |
| `organism-record-header-image-left` | 3 | `r(image, c(caption, name!, r(icon, caption)))` |
| `organism-record-header-image-top` | 3 | `c(image, name!, subtitle)` |
| `organism-record-header-avatar-left` | 2 | `c(r(title!, spacer, box(r(label, chevron))), r(box(r(icon, label)), box(r(icon, label)), box(r(avatar, name)), box(r(icon, time)), box(r(icon, label))))` |
| `organism-record-header-icon-left-tags-three-buttons-more` | 2 | `r(icon, crumb, name!, tag, spacer, button*)` |
| `organism-record-header-image-left-facts-under-name` | 2 | `c(r(image, c(name!, subtitle)), divider, r(c(r(icon, label), r(value, unit)), c(r(icon, label), value), c(r(icon, label), r(value, unit))))` |
| `organism-record-header-image-left-signs-act` | 2 | `r(image, c(name!, body, spacer, caption), spacer, more)` |
| `organism-record-header-image-top-three-buttons-more` | 2 | `c(image, name!, caption, r(button*))` |
| `organism-record-header-words-only-one-button` | 2 | `c(r(name!, time, subtitle), r(c(eyebrow, body), spacer, c(button, caption)))` |
| `organism-record-header-words-only-price-value-link` | 2 | `c(title!, r(value, stars, count), r(label, link))` |
| `organism-record-header-words-only-tags-signs-act` | 2 | `r(c(name!, r(tag*)), spacer, c(label, box(r(icon-button, value, icon-button))))` |
| `organism-record-header-image-top-price-value-one-button` | 1 | `c(image, r(stars, count), title!, r(price, spacer, button-primary))` |
| `organism-record-header-image-top-tags-one-button` | 1 | `c(z(image, tag@tl, icon@tr), r(title!, spacer, price), body, button-primary)` |
| `organism-record-header-image-under-words-price-value-one-button` | 1 | `c(title, image!, price, button-primary)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-record-header__title` | 55% | top left | 65% | 51% |
| `o-record-header__name` | 46% | top left | 47% | 40% |
| `o-record-header__icon` | 37% | middle left | 32% |  |
| `o-record-header__subtitle` | 32% | bottom left | 53% |  |
| `o-record-header__tag` | 31% | middle right | 24% |  |
| `o-record-header__value` | 31% | bottom left | 31% | 5% |
| `o-record-header__label` | 26% | bottom left | 38% |  |
| `o-record-header__caption` | 26% | bottom left | 50% |  |
| `o-record-header__image-photo` | 26% | top centre | 50% |  |
| `o-record-header__body` | 22% | bottom centre | 50% |  |
| `o-record-header__logo` | 14% | middle left | 54% |  |
| `o-record-header__time` | 14% | bottom left | 31% |  |

**Choices**

- Form: icon at the left 38%, words only 30%, image on top 14%, image at the left 11%, avatar at the left 5%, image at the right 1%, image under the words 1%.
- Facts: none 40%, tags 32%, price or value 20%, facts under the name 8%.
- Act: none 65%, signs to act 14%, one button 9%, three buttons or more 8%, link 5%.

Rules: COMP-3, NAV-1, HIER-5, AFFORD-10, HIER-4, NAV-9, DENS-3, COMP-2, COMP-1.

## Carousel

`organism-carousel` · class `o-carousel`. Cards or images in a row, part of them out of view. Read 89 times on 64 pictures; 2 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-carousel-images-words` | 39 | `r(c(image!, name)*)` |
| `organism-carousel-cards-words` | 18 | `r(box(c(name!, subtitle))*)` |
| `organism-carousel-images-words-arrows` | 17 | `r(c(z(image!, icon-button@tr), name, r(price, caption, stars, value))*)` |
| `organism-carousel-images` | 5 | `r(image!*)` |
| `organism-carousel-images-arrows` | 4 | `r(z(image!, icon-button@tr)*)` |
| `organism-carousel-images-dots` | 3 | `c(z(image!, caption@tl), caption^, pager^)` |
| `organism-carousel-cards-words-arrows-dots` | 2 | `c(r(box(c(stars, r(icon, body!, icon), spacer, r(avatar, label)))*), r(icon-button, pager, icon-button)^)` |

**Larger layouts: the whole block on a screen**

- `organism-carousel-plain` Carousel. One row moves sideways; the cut item at the edge shows that there is more. Good for: a short set beside other blocks. Plan: `pad5(c(title:8, peek*1:50, dots*4:5, text*4))`.
- `organism-carousel-stack` Pile of cards. One card lies on top; a move to the left or right decides and shows the next. Good for: quick yes or no on many items. Plan: `z(at[14 14 72 58](card(gap)), at[10 17 80 58](card(gap)), at[6 20 88 58](card3(c(pic:74, text*2))), at[20 83 60 12](ctrls*3))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-carousel__image-photo` | 69% | middle centre | 62% | 45% |
| `o-carousel__name` | 54% | bottom centre | 46% | 18% |
| `o-carousel__caption` | 29% | bottom centre | 54% |  |
| `o-carousel__title` | 26% | top left | 78% | 19% |
| `o-carousel__icon` | 24% | top centre | 43% |  |
| `o-carousel__label` | 22% | bottom centre | 50% |  |
| `o-carousel__button-icon` | 21% | top right | 42% |  |
| `o-carousel__value` | 18% | bottom centre | 44% |  |
| `o-carousel__tag` | 15% | top centre | 62% |  |
| `o-carousel__subtitle` | 12% | top left | 36% |  |
| `o-carousel__body` | 10% | bottom centre | 44% |  |
| `o-carousel__image-illustration` | 9% | middle centre | 100% | 8% |

**Choices**

- Item: images with words 64%, cards of words 22%, images 13%.
- Move: none 70%, arrows 24%, dots 3%, arrows and dots 3%.

Rules: FEED-14, AFFORD-6, GEST-1, COMP-2, COMP-1.

## Pricing card

`organism-pricing-card` · class `o-pricing-card`. A plan or an offer: its name, its price, what it holds, its act. Read 68 times on 31 pictures; 7 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-pricing-card-one-plan-button-under-what-holds` | 36 | `c(name, body, r(price!, caption), r(icon, label)*, button)` |
| `organism-pricing-card-one-plan-button-over-what-holds` | 24 | `c(name, subtitle, r(price!, unit), caption, button-primary, r(icon, label)*)` |
| `organism-pricing-card-one-plan-no-button` | 7 | `c(price!, name, caption, divider, r(icon, body)*, box(r(label^, icon-button)))` |
| `organism-pricing-card-plans-side-side-button-under-what-holds` | 1 | `r(c(name, price!, label*, button-primary)*)` |

**Larger layouts: the whole block on a screen**

- `organism-pricing-card-side-by-side` Plans. Two to four plans side by side, one of them raised, one act each. Good for: price inside a page. Plan: `pad8(prices*3)`.
- `organism-pricing-card-comparison-table` Plans line by line. Abilities down, plans across, marks in the cells. Good for: a choice that needs every detail. Plan: `pad8(rows4*7)`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-pricing-card__price` | 97% | top left | 74% | 74% |
| `o-pricing-card__label` | 88% | bottom left | 60% |  |
| `o-pricing-card__name` | 76% | top left | 96% | 24% |
| `o-pricing-card__caption` | 76% | top left | 35% |  |
| `o-pricing-card__icon` | 75% | middle left | 57% |  |
| `o-pricing-card__body` | 66% | top centre | 67% |  |
| `o-pricing-card__button-secondary` | 47% | middle left | 50% |  |
| `o-pricing-card__button-primary` | 44% | middle left | 43% |  |
| `o-pricing-card__tag` | 38% | top right | 38% |  |
| `o-pricing-card__unit` | 29% | top left | 90% |  |
| `o-pricing-card__subtitle` | 13% | top left | 89% |  |
| `o-pricing-card__input-checkbox` | 12% | bottom left | 62% |  |

**Choices**

- Count: one plan 99%, plans side by side 1%.
- Button: button under what it holds 54%, button over what it holds 35%, no button 10%.
- Contents: signs in the list 87%, words only 10%, none 3%.
- Mark: none 60%, one plan marked 40%.

Rules: COMP-12, HIER-9, DATA-7, DATA-8, AFFORD-10, FORM-5, COPY-5, COMP-2, COMP-1.

## Profile

`organism-profile` · class `o-profile`. A person or a firm as a whole: image, avatar, name, facts, acts. Read 52 times on 33 pictures; 8 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-profile-name-beside-avatar-text-about-person` | 6 | `c(r(avatar, c(name!, subtitle)), body, tags)` |
| `organism-profile-person-cover-image-counts-one-button` | 6 | `c(z(image, avatar@bl), c(name!, subtitle), body, r(box(c(value, label))*), button-primary)` |
| `organism-profile-name-beside-avatar` | 5 | `r(avatar, name!)` |
| `organism-profile-name-under-avatar-text-about-person-signs-act` | 4 | `c(avatar!, name, body, r(icon-button*))` |
| `organism-profile-name-under-avatar-text-about-person` | 3 | `c(label, body, avatar!, c(name, subtitle))` |
| `organism-profile-name-beside-avatar-counts-two-buttons` | 2 | `c(r(avatar, c(name!, subtitle)), body, divider, r(c(value, label)*), divider, r(button-primary, button))` |
| `organism-profile-name-under-avatar` | 2 | `c(z(image, badge@tr), name!, subtitle, r(icon*))` |
| `organism-profile-name-under-avatar-text-about-person-link` | 2 | `c(avatar, name!, caption, body, r(icon-button*), r(caption, spacer, icon, link))` |
| `organism-profile-person-cover-image-tags` | 2 | `z(image, c(name!, subtitle, r(tag*))@bl)` |
| `organism-profile-words-only` | 2 | `r(dot, name!)` |
| `organism-profile-name-under-avatar-counts-one-button` | 1 | `c(z(avatar, button-primary@br), name!, c(r(r(icon, label), spacer, value)*))` |
| `organism-profile-name-under-avatar-link` | 1 | `c(image, name!, subtitle, link)` |
| `organism-profile-name-under-avatar-one-button` | 1 | `c(avatar, name!, subtitle, button-primary)` |
| `organism-profile-name-under-avatar-two-buttons` | 1 | `c(z(box(more), more@tr), avatar, name!, subtitle, r(button-primary, button))` |
| `organism-profile-person-cover-image` | 1 | `z(image, box(c(name!, subtitle))@bl)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-profile__name` | 92% | top left | 44% | 83% |
| `o-profile__avatar` | 67% | top left | 66% | 8% |
| `o-profile__subtitle` | 60% | middle left | 39% |  |
| `o-profile__body` | 44% | middle centre | 61% |  |
| `o-profile__image-photo` | 38% | top centre | 70% |  |
| `o-profile__label` | 35% | bottom left | 33% |  |
| `o-profile__icon` | 29% | bottom left | 40% |  |
| `o-profile__button-primary` | 27% | bottom left | 93% |  |
| `o-profile__value` | 25% | bottom left | 31% |  |
| `o-profile__button-icon` | 25% | top right | 46% |  |
| `o-profile__button-secondary` | 15% | bottom left | 88% |  |
| `o-profile__caption` | 13% | top centre | 29% |  |

**Choices**

- Form: name under the avatar 38%, name beside the avatar 35%, person on a cover image 21%, words only 6%.
- Facts: text about the person 37%, none 33%, counts 23%, tags 8%.
- Act: none 46%, one button 17%, signs to act 15%, two buttons 12%, link 6%, three buttons or more 4%.

Rules: HIER-1, HIER-4, CRAFT-9, AFFORD-10, TABLE-1, A11Y-2, COMP-2, COMP-1.

## Gallery

`organism-gallery` · class `o-gallery`. Several images of equal weight, as a grid or a strip. Read 40 times on 38 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-gallery-images-grid` | 13 | `g4(image!*)` |
| `organism-gallery-images-columns` | 7 | `image!*` |
| `organism-gallery-images-grid-words-under` | 6 | `c(label!, g6(image*))` |
| `organism-gallery-images-columns-words-under` | 4 | `c(z(image!, icon-button@tr, pager@bm), r(name, spacer, r(icon, value)), subtitle, caption, price)` |
| `organism-gallery-images-grid-words` | 3 | `g2(z(image!, box(r(name, more))@bl)*)` |
| `organism-gallery-images-line` | 3 | `r(image!, z(image, count@mm))` |
| `organism-gallery-images-columns-words` | 2 | `c(z(image, tag@tl), name!, r(caption, dot, caption, dot, caption), price)` |
| `organism-gallery-images-line-words` | 2 | `r(z(image!, icon-button@tr, tag@tl)*)` |

**Larger layouts: the whole block on a screen**

- `organism-gallery-thumbnails` Wall of pictures. Pictures of one size, edge to edge or with a thin gap, no words. Good for: photos, posters, covers, designs. Plan: `c(back:9, tiles3*18)`.
- `organism-gallery-mosaic` Pictures in a pattern. Large and small pictures lock together in a pattern that repeats. Good for: a set where some pictures deserve more room. Plan: `pad4(r(pic:50, c(pic, pic):25, c(pic, pic):25))`.
- `organism-gallery-full-band` Pictures. A grid or a moving strip of pictures. Good for: the thing speaks for itself. Plan: `pad4(mix5*15)`.
- `organism-gallery-scattered` Things strewn on open ground. Cut-out things lie at free places and sizes on one ground that the hand can move. Good for: a small set that should be discovered, a brand with a playful tone. Plan: `z(plain, at[6 10 16 30](pic), at[30 22 12 22](pic), at[48 6 20 34](pic), at[76 18 14 26](pic), at[14 54 18 32](pic), at[40 52 14 28](pic), at[62 56 22 34](pic))`.
- `organism-gallery-shelf` Shelf of spines. Thin upright backs stand side by side; one comes out, turns and opens. Good for: books, records, magazines. Plan: `pad(c(gap:12, r(backs*9:44, gap:2, pic:22, gap:2, backs*6:30):70, gap))`.
- `organism-gallery-expanding-panels` Panels that widen. Tall panels side by side; the one under the hand takes the room and shows its picture. Good for: four to six places, services, people. Plan: `pad(r(panel(gap):12, gap:1, pic:58, gap:1, panel(gap):12, gap:1, panel(gap):12))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-gallery__image-photo` | 95% | middle centre | 87% | 85% |
| `o-gallery__name` | 15% | bottom centre | 33% |  |
| `o-gallery__tag` | 15% | middle centre | 33% |  |
| `o-gallery__icon` | 12% | middle right | 40% |  |
| `o-gallery__label` | 12% | top left | 40% |  |
| `o-gallery__caption` | 12% | bottom centre | 40% |  |
| `o-gallery__button-icon` | 10% | middle right | 50% |  |
| `o-gallery__icon-more` | 5% | bottom centre | 50% |  |
| `o-gallery__value` | 5% | middle right | 50% |  |
| `o-gallery__price` | 5% | bottom left | 100% |  |
| `o-gallery__title` | 5% | top left | 100% |  |
| `o-gallery__count` | 5% | middle right | 100% |  |

**Choices**

- Form: images in a grid 55%, images in columns 32%, images in a line 12%.
- Words: none 58%, words under them 25%, words on them 18%.

Rules: LAY-5, SPACE-4, CRAFT-9, PERF-1, COMP-2, COMP-1.

## Player

`molecule-player` · class `m-player`. Start, stop, the time gone and the time left. Read 34 times on 34 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-player-cover-left-time-line` | 11 | `c(r(image, c(name!, subtitle, r(icon-button, play, icon-button))), progress-bar, r(time, spacer, time))` |
| `molecule-player-cover-top-time-line` | 8 | `c(image, c(progress-bar!, r(time, spacer, time)), r(icon-button, play, icon-button), r(icon-button, icon-button, icon-button))` |
| `molecule-player-no-cover-time-line` | 7 | `r(play!, c(r(label, time), progress-bar), spacer, icon, slider)` |
| `molecule-player-cover-top` | 6 | `z(video!, tag@tl, logo@bl)` |
| `molecule-player-no-cover` | 2 | `r(play!, label, time, link)` |

**Larger layouts: the whole block on a screen**

- `molecule-player-picture-in-picture` Small film that stays. A small picture of the film or call moves along in a corner. Good for: watching or talking while doing something else. Plan: `z(c(back:9, pad5(c(title:8, list*9))), at[46 66 48 20](film))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-player__time` | 68% | bottom centre | 30% |  |
| `m-player__button-icon` | 65% | middle right | 27% |  |
| `m-player__button-play` | 65% | bottom left | 27% | 15% |
| `m-player__image-photo` | 50% | middle left | 47% |  |
| `m-player__name` | 50% | middle left | 59% | 38% |
| `m-player__progress-bar` | 50% | bottom centre | 41% |  |
| `m-player__subtitle` | 38% | middle left | 46% |  |
| `m-player__input-slider` | 32% | middle centre | 55% | 6% |
| `m-player__icon` | 21% | middle centre | 43% |  |
| `m-player__image-video` | 21% | middle centre | 100% | 21% |
| `m-player__label` | 18% | middle left | 50% | 6% |
| `m-player__tag` | 18% | top centre | 33% |  |

**Choices**

- Form: cover on top 41%, cover at the left 32%, no cover 26%.
- Time: time line 76%, none 24%.

Rules: AFFORD-7, FEED-14, AFFORD-6, A11Y-1, AFFORD-16, COMP-2, COMP-1.

## Review

`molecule-review` · class `m-review`. What a person says about a thing, with a score. Read 28 times on 19 pictures; 5 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-review-score-first-stars` | 10 | `c(stars, body!, r(avatar, name, dot, caption))` |
| `molecule-review-one-line` | 5 | `c(avatar-group, r(value!, caption), body)` |
| `molecule-review-person-first` | 4 | `c(r(avatar, c(name!, subtitle)), body)` |
| `molecule-review-person-first-stars` | 4 | `c(r(r(avatar, c(name, subtitle)), spacer, stars), body!, divider, r(caption, spacer, link))` |
| `molecule-review-one-line-stars` | 2 | `r(stars!, icon, spacer, name, avatar)` |
| `molecule-review-words-first` | 2 | `c(box(c(body!, r(avatar, c(name, subtitle)))), button-group)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-review__body` | 86% | middle centre | 42% | 39% |
| `m-review__name` | 79% | top left | 41% | 29% |
| `m-review__avatar` | 68% | bottom left | 42% |  |
| `m-review__stars` | 61% | top left | 59% | 7% |
| `m-review__subtitle` | 54% | bottom left | 33% |  |
| `m-review__icon` | 32% | top left | 33% |  |
| `m-review__caption` | 29% | bottom centre | 25% |  |
| `m-review__label` | 18% | bottom left | 40% |  |
| `m-review__avatar-group` | 14% | top left | 50% |  |
| `m-review__title` | 11% | middle left | 67% | 7% |
| `m-review__value` | 11% | middle left | 67% | 7% |
| `m-review__image-photo` | 11% | middle left | 67% |  |

**Choices**

- First: score first 36%, person first 29%, in one line 25%, words first 11%.
- Score: with stars 61%, none 39%.

Rules: COMP-6, DATA-12, HIER-1, COPY-5, SHOW-3, COMP-2, COMP-1.

## User

`molecule-user` · class `m-user`. A small sign of a person: avatar, name, role. Read 23 times on 23 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-user-name-beside-avatar-two-lines` | 8 | `c(divider, r(avatar, c(name!, subtitle)))` |
| `molecule-user-name-under-avatar-two-lines` | 4 | `c(avatar, name!, subtitle)` |
| `molecule-user-name-beside-avatar-one-line` | 3 | `r(avatar, label!)` |
| `molecule-user-name-beside-avatar-one-line-button-end` | 2 | `r(avatar, name!, count, spacer, button-primary)` |
| `molecule-user-name-only-two-lines` | 2 | `r(icon, c(value, name!))` |
| `molecule-user-name-under-avatar-one-line` | 2 | `c(avatar!, r(name, label))` |

**Larger layouts: the whole block on a screen**

- `molecule-user-avatar-group` Faces in a row. Round pictures in one line; a ring or dot shows who is new or here. Good for: stories, team members, who is online. Plan: `pad10(faces*9)`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-user__name` | 87% | top left | 40% | 74% |
| `m-user__avatar` | 83% | middle left | 63% | 13% |
| `m-user__subtitle` | 43% | bottom left | 90% |  |
| `m-user__icon` | 22% | top centre | 40% |  |
| `m-user__value` | 17% | top left | 50% |  |
| `m-user__tag` | 13% | middle left | 33% |  |
| `m-user__label` | 13% | top right | 33% |  |
| `m-user__count` | 13% | middle centre | 67% |  |
| `m-user__avatar-group` | 9% | middle left | 100% |  |
| `m-user__body` | 9% | middle centre | 100% |  |
| `m-user__time` | 9% | bottom left | 100% |  |
| `m-user__button-primary` | 9% | middle right | 100% |  |

**Choices**

- Form: name beside the avatar 65%, name under the avatar 26%, name only 9%.
- Lines: two lines 70%, one line 30%.
- End: none 83%, button at the end 9%, tag at the end 4%, sign at the end 4%.

Rules: COMP-6, HIER-1, CRAFT-9, A11Y-2, LAY-9, COMP-2, COMP-1.

