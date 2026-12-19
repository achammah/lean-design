# Data

How to read a structure: `README.md` beside this file.

## List

`organism-list` · class `o-list`. A titled block of list items that are not all alike, or with its own head and foot. Read 591 times on 474 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-list-icon-first-one-line` | 65 | `c(c(title, divider), r(flag, label!)*)` |
| `organism-list-words-only-one-line` | 26 | `c(c(name, image!)*)` |
| `organism-list-words-only-two-lines` | 26 | `c(eyebrow, c(name!, caption)*)` |
| `organism-list-items-boxes-two-lines` | 23 | `c(title!, r(box(c(label, value)))*)` |
| `organism-list-icon-first-two-lines` | 22 | `c(title!, r(icon, c(name, caption), chevron)*)` |
| `organism-list-plot-item-one-line-value-end` | 17 | `c(c(title, subtitle), c(r(dot, label, spacer, value), progress-bar!)*)` |
| `organism-list-items-boxes-one-line` | 16 | `c(title, r(box(r(icon, label!))*))` |
| `organism-list-words-only-two-lines-sign-end` | 16 | `c(r(title, spacer, icon-button), r(icon, image, name!, spacer, icon))` |
| `organism-list-checkbox-first-one-line` | 15 | `c(title!, r(switch, label)*)` |
| `organism-list-words-only-three-lines-more` | 15 | `r(c(label, value!), c(box(title), box(c(title, time))*, box(z(illustration, c(title, time, caption)@ml))))*` |
| `organism-list-items-boxes-three-lines-more` | 14 | `c(r(label!, count), box(c(tag, name, body, avatar>))*, r(icon, label))` |
| `organism-list-avatar-first-two-lines` | 13 | `c(r(title!, spacer, icon-button), r(avatar, c(r(name, subtitle, time), body))*)` |
| `organism-list-icon-first-one-line-sign-end` | 13 | `c(r(flag!, name, spacer, chevron)*)` |
| `organism-list-icon-first-one-line-value-end` | 13 | `c(r(tab*, spacer, icon, label), r(flag, name!, spacer, value)*)` |
| `organism-list-icon-first-one-line-count-end` | 11 | `c(r(title!, spacer, icon-button*), r(chevron, icon, name), r(chevron, icon, name, spacer, more, count), r(icon, name, spacer, count)*)` |
| `organism-list-dot-first-one-line` | 10 | `c(label, r(dot, avatar, r(name!, body))*)` |
| `organism-list-image-first-two-lines-value-end` | 10 | `c(r(image, c(name!, subtitle), spacer, c(price, count))*, divider, link^)` |
| `organism-list-words-only-one-line-sign-end` | 10 | `c(r(title!, spacer, icon-button), divider, link*)` |
| `organism-list-icon-first-one-line-time-end` | 9 | `c(divider, r(label, count), r(icon, name!, spacer, time, chevron)*)` |
| `organism-list-image-first-two-lines` | 9 | `r(image, c(eyebrow, name!, caption), spacer, grip)*` |
| `organism-list-words-only-two-lines-value-end` | 9 | `c(eyebrow, title!, r(label, c(name, subtitle), spacer, value)*, body)` |
| `organism-list-avatar-first-one-line` | 8 | `c(r(title!, badge), r(avatar, name, subtitle)*)` |
| `organism-list-dot-first-two-lines` | 8 | `c(r(icon, title!), r(dot, c(r(label, tag), time))*)` |
| `organism-list-time-first-one-line` | 8 | `c(title!, r(time, dot, body)*)` |

49 more layouts were seen two to 8 times.

**Larger layouts: the whole block on a screen**

- `organism-list-leading-visual` Lines that start with an object. A picture or sign, a name with a second line, and one value at the right end. Good for: most lists on a phone and most side lists. Plan: `c(back:9, pad5(c(title:8, list*9)))`.
- `organism-list-sticky-sections` Lines under sticky heads. Lines stand in groups; the head of the group stays at the top while its lines pass. Good for: a set that splits by day, letter, state or owner. Plan: `c(back:9, pad5(c(panel2(label):7, list*3, panel2(label):7, list*4)))`.
- `organism-list-checklist` Lines to tick. An empty box or circle starts each line; a done line goes pale or away. Good for: tasks, shopping, steps before a launch. Plan: `c(back:9, pad5(c(title:8, ticks*9)))`.
- `organism-list-plain` Plain lines. One line of words for each item, nothing else. Good for: short names that a person knows. Plan: `pad5(c(title:8, r(gap:2, text*16)))`.
- `organism-list-files` Folders and files. Folders and files as tiles or lines, with a tree of folders at the side. Good for: documents that live in folders. Plan: `r(panel4(tree*12):22, pad(c(r(label, gap, find:30):9, cards5*10)):78)`.
- `organism-list-log` Log lines. Dense lines of one height: time, source, text; the newest comes in at one end. Good for: machines, audits, support cases. Plan: `r(side:17, pad(c(head:11, r(find:50, chips*3):9, panel3(code*14))):83)`.
- `organism-list-letter-index` Lines with a letter index. The alphabet stands at the edge; a touch jumps to the letter. Good for: people, cities, artists: long sets known by name. Plan: `c(back:9, r(pad5(c(panel2(label):7, list*4, panel2(label):7, list*4)):92, letters*16:8))`.
- `organism-list-swipe-actions` Lines with acts behind. A swipe on a line shows its acts as a block at the edge. Good for: the same 1 or 2 acts on many lines of a phone. Plan: `c(back:9, pad5(c(title:8, list*3, r(list*1:72, accent:28):10, list*4)))`.
- `organism-list-ranking` Ranking. A number, a face, a name and the score on each line; the first three stand out. Good for: games, sales, stores. Plan: `c(back:9, pad5(c(r(c(gap:30, face), face, c(gap:30, face)):22, list*6)))`.
- `organism-list-queue` Things in line. The first one is large and ready; the others wait in order. Good for: calls, prints, songs, cases. Plan: `c(back:9, pad5(c(card(r(pic:30, text*3)):22, label:6, list*7)))`.
- `organism-list-transfer` Two lists with a move between. What can be taken at the left, what is taken at the right. Good for: building a set out of a large one. Plan: `pad(r(card(c(find:12, list*6)), c(gap, btn:12, ghost:12, gap):12, card(c(title:12, list*4))))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-list__name` | 63% | middle left | 74% | 38% |
| `o-list__title` | 54% | top left | 97% | 36% |
| `o-list__icon` | 54% | middle left | 56% |  |
| `o-list__label` | 52% | middle left | 55% | 12% |
| `o-list__caption` | 29% | middle left | 26% |  |
| `o-list__time` | 26% | middle right | 40% |  |
| `o-list__value` | 23% | middle right | 53% |  |
| `o-list__subtitle` | 22% | middle left | 40% |  |
| `o-list__body` | 22% | middle centre | 62% |  |
| `o-list__count` | 19% | top right | 22% |  |
| `o-list__chevron` | 18% | middle right | 30% |  |
| `o-list__dot` | 17% | middle left | 39% |  |

**Choices**

- Item: icon first 29%, words only 24%, items in boxes 12%, avatar first 8%, checkbox first 7%, plot in each item 5%, image first 5%.
- Lines: one line 49%, two lines 40%, three lines or more 11%.
- End: none 51%, value at the end 15%, sign at the end 12%, time at the end 8%, tag at the end 5%, count at the end 4%, button at the end 3%.
- Head: no title 43%, title 30%, title and its act 25%, small label 3%.

Rules: COMP-3, COMP-4, COMP-6, TABLE-1, TABLE-2, TABLE-6, CHOICE-8, HIER-13, DENS-2, EMPTY-1, COMP-2, COMP-1.

## Chart

`organism-chart` · class `o-chart`. One picture of the data, with its words. Read 485 times on 309 pictures; 15 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-chart-bars-title-top` | 46 | `c(r(label, chevron), r(axis-y, plot-bars!), axis-x)` |
| `organism-chart-bars-figure-top` | 27 | `c(title, label, value!, r(axis-y, plot-bars), r(logo*))` |
| `organism-chart-area-title-top` | 26 | `c(r(title, scope), z(plot-area!, callout@tm), axis-x)` |
| `organism-chart-area-figure-top` | 25 | `c(r(c(eyebrow, r(value!, delta)), spacer, more), r(axis-y, plot-area), axis-x)` |
| `organism-chart-line-title-top` | 25 | `c(r(title!, spacer, button-group), subtitle, r(axis-y, plot-line), axis-x)` |
| `organism-chart-ring-title-top` | 24 | `c(c(title, subtitle), z(plot-ring!, c(label, value)@mm, callout@br), box(g2(r(dot, label, value)*)))` |
| `organism-chart-bars-no-title` | 23 | `c(r(axis-y, z(divider, plot-bars!)), axis-x)` |
| `organism-chart-line-no-title` | 21 | `c(r(axis-y, plot-line!), axis-x)` |
| `organism-chart-area-no-title` | 13 | `c(r(axis-y, plot-area!), axis-x)` |
| `organism-chart-line-figure-top` | 12 | `c(r(value!, spacer, button, button), r(axis-y, plot-line))` |
| `organism-chart-radar-title-top` | 12 | `c(c(title!, subtitle), plot-radar, r(label, icon), subtitle)` |
| `organism-chart-lying-bars-title-top` | 11 | `c(r(title, spacer, more), r(axis-y, z(plot-hbars!, callout@mr)), axis-x)` |
| `organism-chart-bars-title-top-legend-top` | 10 | `c(r(c(title, subtitle), spacer, legend), r(axis-y, plot-bars!), axis-x, r(icon, caption))` |
| `organism-chart-area-title-top-legend-top` | 8 | `c(c(title, subtitle), r(legend, spacer, segment), r(axis-y, z(plot-area!, plot-line)), axis-x)` |
| `organism-chart-stacked-bars-title-top-legend-top` | 8 | `c(r(c(title, subtitle), spacer, select), legend, r(axis-y, z(plot-stack!, callout@tm)), axis-x)` |
| `organism-chart-gauge-title-top` | 7 | `c(r(dot, label, spacer, link), z(plot-gauge!, c(value, caption)@mm), r(dot, label, value, dot, label, value))` |
| `organism-chart-line-title-top-legend-top` | 7 | `c(title, legend, r(axis-y, plot-line!), axis-x)` |
| `organism-chart-bars-figure-top-legend-top` | 6 | `c(r(c(label, r(value!, delta), compare), spacer, legend), r(axis-y, plot-bars), axis-x)` |
| `organism-chart-heat-grid-figure-top-legend-under` | 6 | `c(r(c(title!, subtitle), spacer, r(c(label, value)*)), r(axis-y, c(plot-heat, axis-x)), r(caption, spacer, legend))` |
| `organism-chart-ring-title-top-legend-side` | 6 | `c(r(title, spacer, more), r(z(plot-ring!, c(value, caption)@mm), legend))` |
| `organism-chart-units-figure-top` | 6 | `c(r(title, spacer, more), r(value!, caption), g2(r(label, plot-units)*))` |
| `organism-chart-bars-title-top-legend-under` | 5 | `c(c(title, subtitle), plot-bars!, axis-x, legend)` |
| `organism-chart-heat-grid-no-title-legend-under` | 5 | `c(axis-x, r(axis-y, plot-heat!), r(spacer, legend))` |
| `organism-chart-heat-grid-title-top` | 5 | `c(c(title, subtitle), r(axis-y, plot-heat!), axis-x, r(title, icon), caption)` |

43 more layouts were seen two to 5 times.

**Larger layouts: the whole block on a screen**

- `organism-chart-single-large` One large chart. One picture of the data with its words and its range. Good for: one question about one measure. Plan: `r(side:17, pad(c(head:11, chips*4:9, card(chart))):83)`.
- `organism-chart-parts-of-total` Parts of one total. One bar or ring is cut in parts; a list names them with their share. Good for: what a sum is made of. Plan: `c(back:9, pad5(c(ring:40, list*5)))`.
- `organism-chart-small-multiples` Small copies of one chart. The same small chart for each item, on the same scale. Good for: comparing the shape of many lines. Plan: `pad(c(head:10, g4(card3(c(label:16, chart))*12)))`.
- `organism-chart-heat-map` Heat map. A grid of cells, darker for more. Good for: patterns by hour and day, or two facts. Plan: `r(side:17, pad(c(head:11, r(text*8:12, heat16*8))):83)`.
- `organism-chart-funnel` Funnel. Stages of falling width, with the share that goes on. Good for: sales, sign-ups, hiring: where people are lost. Plan: `pad(c(head:12, hbars*5))`.
- `organism-chart-unit-grid` One mark for each thing. Small equal squares or dots, one for each thing or each day; the shade of a mark tells its state. Good for: a whole that a person can count, up to about 100. Plan: `pad5(r(c(figure:34, text*3:26, gap):34, gap:4, units*64:62))`.
- `organism-chart-word-cloud` Words by weight. Words in one area, larger for more. Good for: a first look at what people talk about. Plan: `pad10(c(r(gap:14, big:30, label:12, big:20, gap:8), r(label:14, big:40, big:24, label:10), r(gap:10, big:22, label:14, big:34, gap:6)))`.
- `organism-chart-sankey` Streams. Bands run from sources at the left to targets at the right; width is the amount. Good for: where money, energy or people go. Plan: `pad(c(head:12, sankey))`.
- `organism-chart-shared-axis` Charts over one time line. Several charts stand one under another and share the time at the foot. Good for: events that hit several measures at once. Plan: `pad(c(head:10, chart, bars*14, area))`.
- `organism-chart-scatter` Dots on two scales. Each item is a dot; its place gives two values. Good for: finding the odd ones. Plan: `pad(c(head:10, dotsxy))`.
- `organism-chart-treemap` Boxes in boxes. Areas fill the whole; the size of a box is its amount. Good for: parts of a whole with many parts. Plan: `r(side:17, pad(c(head:11, chips*3:9, treemap)):83)`.
- `organism-chart-quadrants` Four fields. Two scales cut the area in four fields with names; items stand in them. Good for: first things first: effort against gain. Plan: `pad(c(head:10, r(c(panel(c(label:20, list*2)), panel(c(label:20, list*1))), c(panel(c(label:20, list*2)), panel(c(label:20, list*2))))))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-chart__title` | 61% | top left | 95% | 18% |
| `o-chart__axis-bottom` | 55% | bottom centre | 90% |  |
| `o-chart__axis-left` | 44% | middle left | 90% |  |
| `o-chart__label` | 39% | top left | 28% |  |
| `o-chart__value` | 37% | top left | 42% | 19% |
| `o-chart__caption` | 29% | bottom left | 35% |  |
| `o-chart__plot-bars` | 28% | middle centre | 84% | 17% |
| `o-chart__legend` | 25% | bottom left | 30% |  |
| `o-chart__subtitle` | 23% | top left | 91% |  |
| `o-chart__callout` | 22% | middle centre | 36% |  |
| `o-chart__icon` | 20% | top left | 43% |  |
| `o-chart__plot-line` | 17% | middle centre | 90% | 10% |

**Choices**

- Plot: bars 26%, area 16%, line 14%, ring 9%, stacked bars 6%, heat grid 5%, radar 4%.
- Head: title on top 51%, its figure on top 24%, no title 21%, its figure in the middle 3%, title under it 1%.
- Legend: none 75%, legend on top 12%, legend under it 10%, legend at the side 3%.
- Axes: both axes 40%, no axis 38%, bottom axis only 15%, side axis only 6%.
- Control: none 72%, menu sign 10%, choice in a list 9%, period as joined choices 9%.
- Callout: none 78%, value printed on the plot 22%.

Rules: COMP-3, COMP-8, DATA-11, DATA-4, HIER-13, DATA-1, DATA-16, DATA-15, DATA-14, DATA-10, COLOR-3, COLOR-8, COMP-2, COMP-1.

## Stat

`molecule-stat` · class `m-stat`. One number with its label and what it is compared with. Read 320 times on 243 pictures; 10 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-stat-value-under-label` | 94 | `c(label, value!)` |
| `molecule-stat-value-over-label` | 44 | `c(value!, label)` |
| `molecule-stat-value-under-label-change-under` | 43 | `c(r(icon, label, spacer, more), value!, delta)` |
| `molecule-stat-value-under-label-change-under-plot` | 29 | `r(c(label, value!, r(delta, compare)), spacer, plot-spark)` |
| `molecule-stat-value-under-label-change-beside` | 25 | `c(label, r(value!, delta))` |
| `molecule-stat-value-under-label-plot` | 14 | `c(r(icon, label, spacer, tag), value!, box(plot-area))` |
| `molecule-stat-value-under-label-change-beside-plot` | 12 | `c(r(label, spacer, caption), r(value!, delta), plot-spark)` |
| `molecule-stat-value-beside-label` | 11 | `r(value!, label)` |
| `molecule-stat-value-alone` | 10 | `c(value!, unit)` |
| `molecule-stat-value-alone-plot` | 7 | `z(plot-ring!, value@mm)` |
| `molecule-stat-value-under-label-change-over` | 6 | `c(r(label, spacer, delta), value!)` |
| `molecule-stat-value-under-label-progress` | 5 | `c(r(label, icon), value!, caption, progress-bar)` |
| `molecule-stat-value-over-label-plot` | 4 | `c(value!, plot-bars, label)` |
| `molecule-stat-value-over-label-change-beside-plot` | 3 | `c(r(value!, delta), label, plot-stack)` |
| `molecule-stat-value-alone-change-under` | 2 | `c(r(eyebrow, spacer, illustration), value!, subtitle, divider, r(compare, spacer, delta))` |
| `molecule-stat-value-over-label-change-under` | 2 | `c(icon, value!, label, caption, delta)` |
| `molecule-stat-value-under-label-change-over-plot` | 2 | `c(r(label, spacer, c(box(r(icon, delta)), compare)), r(value!, unit), plot-area, axis-x)` |
| `molecule-stat-value-under-label-change-under-progress` | 2 | `c(r(label, icon), r(value!, unit), r(delta, caption), progress-bar)` |
| `molecule-stat-value-alone-progress` | 1 | `r(progress-ring, c(eyebrow, value!))` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-stat__value` | 100% | middle left | 42% | 98% |
| `m-stat__label` | 85% | top left | 69% |  |
| `m-stat__delta` | 39% | bottom left | 52% |  |
| `m-stat__icon` | 33% | top left | 46% |  |
| `m-stat__caption` | 23% | bottom left | 68% |  |
| `m-stat__comparison` | 18% | bottom left | 65% |  |
| `m-stat__plot-sparkline` | 12% | bottom left | 49% |  |
| `m-stat__unit` | 9% | middle left | 47% |  |
| `m-stat__tag` | 8% | top right | 32% |  |
| `m-stat__title` | 6% | top left | 78% |  |
| `m-stat__button-icon` | 5% | top right | 44% |  |
| `m-stat__icon-more` | 4% | top right | 86% |  |

**Choices**

- Order: value under its label 73%, value over its label 17%, value alone 7%, value beside its label 4%.
- Change: none 60%, change under it 25%, change beside it 13%, change over it 2%.
- Plot: none 74%, with a plot 23%, with its progress 3%.
- Icon: none 66%, icon over the value 21%, icon at the left 5%, icon at the right 4%, icon 3%.
- Box: none 99%, in a box 1%.

Rules: COMP-5, DATA-2, DATA-3, HIER-13, HIER-4, DATA-8, CHOICE-7, DATA-4, TYPE-1, COMP-2, COMP-1.

## Table

`organism-table` · class `o-table`. Many records, one line each, the same facts in columns. Read 296 times on 217 pictures; 21 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-table-plain-lines-column-heads` | 84 | `c(r(column-head*), r(c(name!, caption), value, value, value>)*, link)` |
| `organism-table-lines-select-column-heads` | 30 | `c(r(checkbox, column-head*), r(checkbox, name!, tag, time, time, value, label, icon-button*)*)` |
| `organism-table-plain-lines-column-heads-title-top` | 26 | `c(title!, r(column-head*), r(label, name, label, tag, time>)*)` |
| `organism-table-plain-lines-no-column-heads` | 19 | `r(name!, value>, value>, value>)*` |
| `organism-table-sign-first-column-heads` | 18 | `c(r(column-head, column-head, column-head, column-head>), r(r(icon, label), chevron, name!, avatar-group, time>)*)` |
| `organism-table-plain-lines-column-heads-tools-top` | 13 | `c(r(search, spacer, tags), r(column-head, column-head, column-head>), r(name!, tag, value>)*, pager)` |
| `organism-table-plot-lines-column-heads` | 13 | `c(r(column-head, column-head, spacer, column-head, column-head, column-head), r(c(name!, subtitle), plot-hbars, value, value>, value>, value>)*, axis-x)` |
| `organism-table-sign-first-column-heads-tools-top` | 13 | `c(title!, r(tab, tab, tab), r(column-head, spacer, column-head), r(icon, label, spacer, value, divider, value)*)` |
| `organism-table-plot-lines-column-heads-title-top` | 10 | `c(r(title, spacer, column-head*), r(icon, name!, spacer, progress-bar, value*)*)` |
| `organism-table-plot-lines-column-heads-tools-top` | 10 | `c(r(tab, tab!, r(tab, chevron), spacer, icon-button), r(column-head, spacer, column-head>), z(plot-hbars, r(icon, label, spacer, value>))*)` |
| `organism-table-sign-first-column-heads-title-top` | 9 | `c(r(title, spacer, icon-button), r(column-head, column-head, column-head), r(r(icon, name!), value, tag, more)*)` |
| `organism-table-plain-lines-no-column-heads-title-top` | 7 | `c(r(icon, title), caption, r(label, name!, spacer, value, value)*)` |
| `organism-table-lines-select-column-heads-tools-top` | 6 | `c(r(select, select, spacer, button), r(checkbox, column-head*), r(checkbox, name!, link, label, c(plot-units, caption), delta, body, label, label, link)*)` |
| `organism-table-plot-lines-no-column-heads` | 6 | `r(icon, name!, value>, plot-spark)*` |
| `organism-table-sign-first-no-column-heads` | 6 | `c(r(avatar, name, subtitle, spacer, caption, icon, value, label), r(icon, name!, body, spacer, time)*)` |
| `organism-table-faces-images-first-column-heads` | 5 | `c(r(column-head, column-head, column-head), r(r(avatar, c(name!, subtitle)), r(icon, label), tag)*)` |
| `organism-table-lines-select-column-heads-title-top` | 5 | `c(r(title!, spacer, box(r(icon, hint)), button), r(checkbox, column-head*, spacer), r(checkbox, label, r(icon, name), value, r(dot, label), time, more)*)` |
| `organism-table-faces-images-first-column-heads-title-top` | 4 | `c(r(c(title, subtitle), spacer, button), r(column-head, column-head, column-head, column-head>, column-head>, column-head>), r(r(avatar, name!), label, label, value>, value>, time>)*)` |
| `organism-table-cells-fill-column-heads-title-top` | 2 | `c(column-head*, r(title, spacer, caption)*, r(label, name!, plot-units, input, caption, tag, r(icon, link), time, avatar)*)` |
| `organism-table-faces-images-first-column-heads-tools-top` | 2 | `c(r(title, count, spacer, segment), r(column-head, column-head, column-head>, column-head, column-head), r(r(avatar, name!), label, value>, label, tag)*)` |
| `organism-table-sign-first-no-column-heads-title-top` | 2 | `c(r(chevron, title), r(spacer, axis-x, callout), r(chevron, badge, dot, name!, subtitle, spacer, icon-button, icon-button, plot-time), r(dot, name, subtitle, spacer, plot-time)*)` |
| `organism-table-lines-open-column-heads-tools-top` | 1 | `c(r(checkbox, search, button-group, spacer, pager), r(chevron, checkbox, column-head, column-head, column-head>, column-head), r(chevron, checkbox, name!, value>, tag, more)*, pager)` |
| `organism-table-lines-select-no-column-heads` | 1 | `c(button-group, r(checkbox, name!, value>)*)` |
| `organism-table-lines-select-no-column-heads-tools-top` | 1 | `c(r(checkbox, search, tags, button-group, spacer, pager), r(checkbox, chevron, c(name!, subtitle), value, spacer, button-group)*, pager)` |

**Larger layouts: the whole block on a screen**

- `organism-table-plain` Table. Names at the left, one column for each fact, heads on top. Good for: comparing many records on the same facts. Plan: `r(side:17, pad(c(head:11, chips*4:9, rows5*9)):83)`.
- `organism-table-grouped-sums` Table with groups and sums. Lines are gathered under group lines that carry the count and the sum. Good for: money, hours or stock by team, month or state. Plan: `r(side:17, pad(c(head:11, panel2(r(label, gap, figure:14)):10, rows4*3, panel2(r(label, gap, figure:14)):10, rows4*4)):83)`.
- `organism-table-nested-rows` Table with nested lines. A line opens to show the lines it contains, moved in by one step. Good for: parts of parts: accounts, tasks, parts lists. Plan: `r(side:17, pad(c(head:11, r(tree*12:34, rows3*11))):83)`.
- `organism-table-spreadsheet` Sheet of cells. Every cell can be typed in; columns have letters or names, rows have numbers. Good for: people who type or paste many values. Plan: `c(bar:8, r(gap:1, label:20, gap):7, rows6*14)`.
- `organism-table-fixed-columns` Table with fixed columns. The name column and the head stay; the other columns move sideways under them. Good for: more facts than the width can hold. Plan: `r(side:17, pad(c(head:11, r(panel2(list*8):28, rows5*9))):83)`.
- `organism-table-expandable-rows` Table whose line opens. A press opens a band of details under the line, with its own acts. Good for: a quick look without leaving the table. Plan: `r(side:17, pad(c(head:11, rows5*3:34, panel4(r(chart:40, text, text)):30, rows5*3)):83)`.
- `organism-table-pivot` Cross table. One fact gives the rows, another the columns; each cell holds the sum of both. Good for: a total by two facts, such as region and month. Plan: `r(side:15, pad(c(head:11, r(panel2(text*8):22, rows6*8))):66, panel4(form*4):19)`.
- `organism-table-matrix` Matrix of ticks. Things down, features across, a mark where they meet. Good for: plans, rights and roles, skills. Plan: `pad(c(head:11, marks4*9))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-table__column-head` | 85% | top centre | 73% |  |
| `o-table__value` | 77% | middle right | 45% |  |
| `o-table__name` | 74% | middle left | 64% | 61% |
| `o-table__label` | 55% | middle centre | 34% | 6% |
| `o-table__icon` | 38% | middle left | 43% |  |
| `o-table__title` | 35% | top left | 96% | 19% |
| `o-table__tag` | 30% | middle right | 36% |  |
| `o-table__caption` | 26% | middle left | 19% |  |
| `o-table__time` | 19% | middle right | 43% |  |
| `o-table__input-checkbox` | 16% | middle left | 87% |  |
| `o-table__button-icon` | 16% | top right | 41% |  |
| `o-table__subtitle` | 15% | top left | 36% |  |

**Choices**

- Line: plain lines 50%, sign first 16%, lines to select 15%, plot in the lines 14%, faces or images first 4%, cells to fill 1%, lines that open 1%.
- Column heads: column heads 85%, no column heads 15%.
- Head: none 62%, title on top 22%, tools on top 16%.
- State: none 67%, a tag in each line 33%.
- Act: none 79%, menu sign in the line 10%, button in the line 7%, arrow in the line 3%.
- Foot: none 93%, page numbers 6%, totals 1%.

Rules: COMP-3, COMP-4, COMP-7, TABLE-1, TABLE-5, TABLE-3, TABLE-4, TABLE-2, TABLE-6, TABLE-7, TABLE-8, DATA-8, TYPE-3, COMP-2, COMP-1.

## List item

`molecule-list-item` · class `m-list-item`. One thing of a list, on one or two lines. Read 269 times on 199 pictures; 15 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-list-item-icon-first-one-line` | 15 | `r(icon, name!)` |
| `molecule-list-item-image-first-three-lines-more` | 11 | `r(image, c(name!, r(icon, caption), r(icon, caption)))` |
| `molecule-list-item-words-only-three-lines-more` | 11 | `c(name!, body, caption)` |
| `molecule-list-item-avatar-first-three-lines-more` | 9 | `r(avatar, c(r(name!, spacer, time), subtitle, body))` |
| `molecule-list-item-avatar-first-two-lines` | 9 | `r(z(avatar, icon@br), c(name!, r(subtitle, time)))` |
| `molecule-list-item-words-only-one-line` | 9 | `c(r(name!, subtitle), divider)` |
| `molecule-list-item-words-only-two-lines` | 9 | `r(icon-button, c(name!, caption))` |
| `molecule-list-item-icon-first-one-line-sign-end` | 8 | `r(icon, name!, spacer, chevron)` |
| `molecule-list-item-icon-first-two-lines` | 8 | `r(icon, c(name!, r(time, subtitle)), spacer, image)` |
| `molecule-list-item-image-first-two-lines` | 8 | `r(image, c(name!, price, r(button, button)))` |
| `molecule-list-item-avatar-first-two-lines-value-end` | 7 | `r(avatar, c(name!, subtitle), spacer, value>)` |
| `molecule-list-item-icon-first-two-lines-time-end` | 7 | `r(logo, c(name!, subtitle), spacer, time)` |
| `molecule-list-item-words-only-two-lines-value-end` | 7 | `r(c(name!, subtitle), spacer, plot-area, c(value, delta))` |
| `molecule-list-item-checkbox-first-one-line` | 6 | `r(radio, name!, value, time)` |
| `molecule-list-item-icon-first-two-lines-value-end` | 6 | `r(icon, c(label, name!), spacer, value, chevron)` |
| `molecule-list-item-image-first-two-lines-value-end` | 6 | `r(image, c(eyebrow, name!, caption), spacer, price)` |
| `molecule-list-item-icon-first-two-lines-button-end` | 5 | `r(icon, c(title!, subtitle), spacer, button-primary)` |
| `molecule-list-item-icon-first-two-lines-sign-end` | 5 | `r(icon, c(name!, subtitle), spacer, icon, close)` |
| `molecule-list-item-image-first-two-lines-sign-end` | 5 | `r(image, c(name!, subtitle, stars), spacer, more)` |
| `molecule-list-item-avatar-first-two-lines-sign-end` | 4 | `r(avatar, c(name!, subtitle*), spacer, chevron)` |
| `molecule-list-item-icon-first-two-lines-tag-end` | 4 | `r(icon, c(name!, r(caption, dot, caption)), spacer, tag)` |
| `molecule-list-item-words-only-one-line-sign-end` | 4 | `r(label!, spacer, chevron)` |
| `molecule-list-item-words-only-two-lines-time-end` | 4 | `r(c(name!, r(tag, tag, tag)), spacer, time)` |
| `molecule-list-item-avatar-first-two-lines-time-end` | 3 | `r(z(avatar, icon@br), c(name!, body), spacer, time)` |

30 more layouts were seen two to 3 times.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-list-item__name` | 72% | top left | 57% | 68% |
| `m-list-item__icon` | 43% | middle left | 53% |  |
| `m-list-item__time` | 33% | middle right | 31% |  |
| `m-list-item__label` | 30% | middle left | 45% | 14% |
| `m-list-item__body` | 29% | middle centre | 47% |  |
| `m-list-item__subtitle` | 29% | bottom left | 65% |  |
| `m-list-item__caption` | 25% | bottom left | 40% |  |
| `m-list-item__avatar` | 23% | middle left | 84% |  |
| `m-list-item__image-photo` | 21% | middle left | 71% |  |
| `m-list-item__tag` | 16% | middle right | 45% |  |
| `m-list-item__value` | 16% | middle right | 52% |  |
| `m-list-item__dot` | 12% | middle left | 52% |  |

**Choices**

- Start: icon first 26%, words only 23%, avatar first 16%, image first 16%, checkbox first 8%, dot first 6%, time first 2%.
- Lines: two lines 49%, one line 32%, three lines or more 19%.
- End: none 42%, sign at the end 16%, time at the end 13%, value at the end 13%, tag at the end 6%, button at the end 6%, switch at the end 3%.

Rules: COMP-6, CHOICE-8, TABLE-1, TABLE-3, HIER-1, HIER-4, SPACE-4, LAY-14, AFFORD-2, COMP-2, COMP-1.

## Stat row

`organism-stat-row` · class `o-stat-row`. Several stats side by side, read as one line. Read 0 times on 138 pictures; 0 design systems publish it.


**Layouts: the whole block on a screen**

- `organism-stat-row-even` Row of figures. Three to six figures with their names, on one line. Good for: the answer before the detail. Plan: `pad(c(gap, kpi*4:34, gap))`.
- `organism-stat-row-large-numbers` Large numbers. Three or four numbers with a few words each. Good for: facts that can be checked. Plan: `pad10(c(gap:24, r(c(figure, label:30), c(figure, label:30), c(figure, label:30), c(figure, label:30)), gap:24))`.

Rules: COMP-5, HIER-4, DATA-2, SPACE-4, COMP-2, COMP-1.

## Description list

`molecule-description-list` · class `m-description-list`. Short facts: a label at one side, its value at the other. Read 103 times on 84 pictures; 5 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-description-list-value-beside-label` | 32 | `c(r(label, value!)*)` |
| `molecule-description-list-value-beside-label-signs` | 25 | `c(r(label, r(icon, value!))*)` |
| `molecule-description-list-value-beside-label-title-top` | 15 | `c(title, r(label, value!)*)` |
| `molecule-description-list-value-under-label-signs` | 10 | `c(r(label!, spacer, icon-button*), r(icon, value)*, r(icon, value), label)` |
| `molecule-description-list-value-under-label` | 7 | `r(c(label, value!), spacer, c(label>, value>))` |
| `molecule-description-list-value-beside-label-signs-title-top` | 5 | `c(title!, r(label, r(icon, value))*, r(label, r(avatar, value))*, r(label, value), r(label, r(icon, value)))` |
| `molecule-description-list-value-under-label-title-top` | 3 | `c(title!, r(c(label, value), spacer, link)*)` |
| `molecule-description-list-icon-place-label` | 2 | `c(r(icon, hint), divider, r(icon!, value), divider, r(icon, tag))` |

**Larger layouts: the whole block on a screen**

- `molecule-description-list-name-value` Names and values. Two columns: the name of the fact in grey, its value in ink. Good for: the facts of one thing. Plan: `pad(c(head:11, pairs*8))`.
- `molecule-description-list-order-summary` Box with the sum. The lines of goods or fees, then the total in strong ink, then the act. Good for: beside a form to pay, at the end of a basket. Plan: `pad6(r(gap:30, card6(c(setrows*3, figure:24, btn:20)), gap:30))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-description-list__label` | 95% | middle left | 79% | 12% |
| `m-description-list__value` | 86% | middle left | 33% | 56% |
| `m-description-list__icon` | 36% | middle left | 62% |  |
| `m-description-list__title` | 25% | top left | 92% | 17% |
| `m-description-list__link` | 11% | middle right | 36% |  |
| `m-description-list__avatar` | 11% | middle left | 45% |  |
| `m-description-list__name` | 9% | middle centre | 33% |  |
| `m-description-list__body` | 8% | middle centre | 62% |  |
| `m-description-list__caption` | 8% | bottom left | 38% |  |
| `m-description-list__tag` | 7% | middle centre | 29% |  |

**Choices**

- Place of the value: value beside its label 75%, value under its label 20%, icon in place of the label 3%, value alone 2%.
- Signs: none 60%, with signs 40%.
- Head: none 75%, title on top 25%.
- Act: none 84%, with an act 16%.

Rules: HIER-4, TABLE-5, TYPE-3, DATA-8, GEST-1, COMP-2, COMP-1.

## Calendar

`organism-calendar` · class `o-calendar`. Days, weeks or hours as a grid. Read 92 times on 87 pictures; 1 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-calendar-month-days-arrows-move` | 45 | `c(r(icon-button, title!, spacer, icon-button), r(label*), g7(day-cell*))` |
| `organism-calendar-month-days` | 10 | `c(r(c(label, day-cell!, dot)*), grip)` |
| `organism-calendar-month-days-buttons` | 8 | `c(r(icon-button, title!, scope, spacer, icon-button, icon-button), r(button*), r(column-head*), g7(day-cell*), divider, r(c(label, r(value, caption)), spacer, button, button-primary))` |
| `organism-calendar-row-days` | 7 | `c(r(label*), caption^, g7(c(value!, dot)*))` |
| `organism-calendar-days-hours` | 5 | `r(c(label*), z(c(box(r(dot, name!, spacer, time))*), r(dot, divider)@ml))` |
| `organism-calendar-bars-heat-over-days` | 4 | `c(r(c(caption, value!)*), r(box(label)*), r(axis-y, z(plot-time, box(r(icon, name))@mm*)))` |
| `organism-calendar-days-hours-buttons` | 4 | `c(r(tag, c(value, caption), c(value!, caption), c(value, caption)*), label, r(axis-y, r(box(c(icon, name, time, avatar-group, button)))*))` |
| `organism-calendar-days-hours-arrows-move` | 2 | `c(r(box(icon), c(title!, subtitle), spacer, icon-button), r(c(label, value, dot)*), box(r(c(time*), c(box(r(checkbox, name, spacer, dot, time)), box(r(c(name, r(icon, caption)), spacer, avatar))))))` |
| `organism-calendar-row-days-arrows-move` | 2 | `c(r(title!, spacer, icon-button, icon-button), r(c(label, value, avatar-group, caption)*))` |

**Larger layouts: the whole block on a screen**

- `organism-calendar-agenda` List by day. The date starts a group; its events follow as lines. Good for: the next few days on a phone. Plan: `c(back:9, pad5(c(title:8, r(c(figure:8, gap):20, list*3):32, r(c(figure:8, gap):20, list*2):24, r(c(figure:8, gap):20, list*3))))`.
- `organism-calendar-month` Month. Seven columns of days; events are short bars on their days. Good for: a view of a month of few events. Plan: `r(side:17, pad(c(head:11, month)):83)`.
- `organism-calendar-week` Week by hours. Days across, hours down; an event is as tall as it is long. Good for: meetings and visits with a start and an end. Plan: `r(side:17, pad(c(head:11, week5)):83)`.
- `organism-calendar-people-by-time` People by time. One row per person or room, time across; a bar is a shift, a visit, a stay. Good for: who works when, which room is free. Plan: `r(side:17, pad(c(head:11, sched*8)):83)`.
- `organism-calendar-day` Day by hours. One column of hours, with a line for now. Good for: one person's day. Plan: `c(back:9, pad5(c(chips*4:8, day)))`.
- `organism-calendar-year` Year of days. One small square per day, darker for more. Good for: habits, work or calm over a year. Plan: `pad(c(head:14, heat26*7:50, kpi*4))`.
- `organism-calendar-day-by-person` Day with one column per person. Hours down, one column for each person or room. Good for: a salon, a practice, courts to book. Plan: `r(side:15, pad(c(head:10, faces*5:10, week5)):85)`.
- `organism-calendar-capacity` Load against room. One row per person, one cell per week; the colour tells too much or too little. Good for: planning without overload. Plan: `r(side:17, pad(c(head:11, r(list*8:24, heat10*8))):83)`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-calendar__label` | 78% | top centre | 40% | 7% |
| `o-calendar__button-day` | 70% | bottom left | 41% | 26% |
| `o-calendar__button-icon` | 63% | top centre | 41% |  |
| `o-calendar__title` | 62% | top left | 75% | 41% |
| `o-calendar__column-head` | 32% | middle centre | 48% |  |
| `o-calendar__value` | 22% | middle centre | 30% | 9% |
| `o-calendar__caption` | 20% | top centre | 33% |  |
| `o-calendar__name` | 20% | middle centre | 61% | 9% |
| `o-calendar__button-secondary` | 16% | bottom centre | 27% |  |
| `o-calendar__icon` | 14% | middle centre | 46% |  |
| `o-calendar__dot` | 14% | bottom centre | 38% |  |
| `o-calendar__time` | 14% | middle left | 46% |  |

**Choices**

- Grid: month of days 70%, days with hours 12%, row of days 11%, bars or heat over days 8%.
- Extra: arrows to move 54%, none 28%, buttons 15%, choice of the view 2%.

Rules: COMP-3, LAY-5, TABLE-1, FORM-8, LOC-1, GEST-1, COMP-2, COMP-1.

## Map

`organism-map` · class `o-map`. Things at their place. Read 68 times on 67 pictures; 1 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-map-cards-marks-map` | 30 | `z(map!, tag*)` |
| `organism-map-controls-map` | 15 | `z(map!, icon-button@tl, icon*)` |
| `organism-map-cards-controls-map` | 11 | `z(map!, badge@mm, callout@mm, icon-button@mr, button-group@br, caption@bl)` |
| `organism-map-map-alone` | 9 | `z(map!, dot@mm)` |
| `organism-map-controls-map-title-top` | 2 | `c(title, divider, z(map!, icon-button@tl, dot@mm))` |

**Larger layouts: the whole block on a screen**

- `organism-map-pins` Map with pins. Each item is a pin; a press shows its card. Good for: things with an address. Plan: `z(map, at[2 4 30 12](card2(find)), at[34 56 26 30](card3(c(pic:56, text*2))))`.
- `organism-map-route` Route. One line through its stops on the map, the stops as a list beside it. Good for: a trip, a delivery round. Plan: `r(pad4(c(form*2:34, line*4)):32, route:68)`.
- `organism-map-with-list` Map and list together. The list and the map show the same items; a press on one marks the other. Good for: choosing a place by where it is and by its facts. Plan: `r(pad4(c(find:10, chips*4:8, list*6)):38, map*4:62)`.
- `organism-map-areas` Coloured areas. Regions take a colour by value. Good for: a rate by country, region or district. Plan: `r(side:15, z(pad(areas), at[4 82 26 13](card2(slider))):85)`.
- `organism-map-floor-plan` Places in a room. The real plan of the room; free places can be pressed. Good for: cinema, train, tables, desks. Plan: `c(back:9, pad5(c(panel2(label):7, heat9*9:48, chips*3:8, list*2, btn:11)))`.
- `organism-map-address` Map with an address. The place at one side, address and hours at the other. Good for: a shop or an office to visit. Plan: `r(map:60, pad8(c(gap:8, title:18, text*3, lbtn:22)):40)`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-map__image-map` | 97% | middle centre | 100% | 94% |
| `o-map__tag` | 34% | middle centre | 78% |  |
| `o-map__button-icon` | 32% | middle right | 27% |  |
| `o-map__icon` | 31% | middle centre | 48% |  |
| `o-map__caption` | 16% | bottom centre | 55% |  |
| `o-map__label` | 10% | top left | 29% |  |
| `o-map__button-secondary` | 10% | bottom left | 43% |  |
| `o-map__dot` | 7% | middle centre | 60% |  |
| `o-map__badge` | 6% | middle centre | 100% |  |
| `o-map__button-group` | 6% | top right | 50% |  |
| `o-map__title` | 6% | top left | 75% |  |
| `o-map__callout` | 4% | middle centre | 67% |  |

**Choices**

- On it: cards or marks on the map 46%, controls on the map 25%, cards and controls on the map 16%, map alone 13%.
- Beside it: none 96%, title on top 4%.

Rules: COMP-3, DATA-17, DATA-15, COLOR-9, DATA-6, A11Y-2, COMP-2, COMP-1.

## Progress

`molecule-progress` · class `m-progress`. How far something is, against its limit. Read 60 times on 54 pictures; 3 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-progress-bar-words-over` | 33 | `c(r(icon, label, value!, caption), progress-bar)` |
| `molecule-progress-ring-value` | 7 | `z(progress-ring!, c(value, label)@mm)` |
| `molecule-progress-bar-no-words` | 6 | `r(tag, c(caption, progress-bar!))` |
| `molecule-progress-ring-words-beside` | 4 | `r(progress-ring, c(label, value!))` |
| `molecule-progress-bar-words-beside` | 3 | `r(dot, label, progress-bar!, value)` |
| `molecule-progress-words-only-words-beside` | 3 | `c(r(r(value!, delta), spacer, icon), compare, plot-stack, r(c(label, value, count)*))` |
| `molecule-progress-bar-words-under` | 2 | `c(progress-bar!, r(time, value, time))` |

**Larger layouts: the whole block on a screen**

- `molecule-progress-against-limit` Bars against a limit. One bar per line, with a mark for the limit or the plan. Good for: budgets, stock, goals. Plan: `c(back:9, pad5(c(title:8, c(label, meter), c(label, meter), c(label, meter), c(label, meter), c(label, meter))))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-progress__progress-bar` | 73% | bottom centre | 57% | 35% |
| `m-progress__label` | 65% | top left | 59% | 10% |
| `m-progress__value` | 63% | middle left | 24% | 30% |
| `m-progress__caption` | 40% | bottom left | 21% |  |
| `m-progress__progress-ring` | 22% | middle centre | 54% | 12% |
| `m-progress__icon` | 13% | top left | 50% |  |
| `m-progress__title` | 13% | top left | 88% | 8% |
| `m-progress__dot` | 8% | middle left | 60% |  |
| `m-progress__button-icon` | 7% | top right | 50% |  |
| `m-progress__count` | 7% | bottom left | 50% |  |
| `m-progress__unit` | 7% | middle left | 50% |  |
| `m-progress__subtitle` | 5% | top left | 33% |  |

**Choices**

- Form: bar 73%, ring 22%, words only 5%.
- Words: words over it 57%, words beside it 17%, no words 12%, value in it 12%, words under it 3%.
- Limit: none 57%, what is left 43%.

Rules: COMP-5, DATA-15, DATA-4, DATA-3, COLOR-7, DATA-13, COMP-2, COMP-1.

## Stepper

`molecule-stepper` · class `m-stepper`. Where a person stands in an order. Read 53 times on 47 pictures; 2 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-stepper-steps-line-icons-two-lines-words` | 8 | `r(c(icon, label!, subtitle)*)` |
| `molecule-stepper-steps-line-numbers-one-line-words` | 8 | `r(c(badge!, label)*)` |
| `molecule-stepper-steps-line-icons-one-line-words` | 5 | `c(r(icon!, divider, icon, divider, icon, divider, icon), label)` |
| `molecule-stepper-steps-line-bars-two-lines-words` | 3 | `c(r(r(dot!, progress-bar)*, dot), r(c(label, caption)*))` |
| `molecule-stepper-steps-line-dots-no-words` | 3 | `c(dot!*)` |
| `molecule-stepper-steps-line-numbers-two-lines-words` | 3 | `r(r(badge, c(label!, caption))*)` |
| `molecule-stepper-steps-line-words-no-words` | 3 | `r(icon-button, value!, icon-button)` |
| `molecule-stepper-steps-line-words-one-line-words` | 3 | `r(c(value!, label), divider, c(value, label), divider, c(value, label), divider, c(value, label))` |
| `molecule-stepper-steps-line-words-two-lines-words` | 3 | `r(c(name!, help), spacer, tag)` |
| `molecule-stepper-steps-column-icons-two-lines-words` | 2 | `c(r(title!, spacer, tag), progress-bar, r(box(icon), c(label, caption))*)` |
| `molecule-stepper-steps-column-numbers-one-line-words` | 2 | `c(r(badge, label!), r(badge, label), r(badge, label))` |
| `molecule-stepper-steps-line-dots-one-line-words` | 2 | `c(label, r(dot!, label, spacer, time)*)` |
| `molecule-stepper-steps-line-numbers-no-words` | 2 | `r(icon*, dot!, badge)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-stepper__label` | 66% | middle left | 34% | 36% |
| `m-stepper__icon` | 30% | middle left | 50% |  |
| `m-stepper__caption` | 26% | bottom centre | 43% |  |
| `m-stepper__badge` | 23% | middle centre | 33% | 8% |
| `m-stepper__progress-bar` | 23% | top centre | 75% | 6% |
| `m-stepper__dot` | 19% | middle left | 60% | 13% |
| `m-stepper__title` | 17% | top left | 56% | 17% |
| `m-stepper__name` | 11% | top centre | 33% | 9% |
| `m-stepper__count` | 9% | bottom left | 80% |  |
| `m-stepper__tag` | 9% | middle right | 60% |  |
| `m-stepper__time` | 9% | middle centre | 20% |  |
| `m-stepper__value` | 9% | middle left | 40% | 8% |

**Choices**

- Direction: steps in a line 87%, steps in a column 13%.
- Sign: numbers 30%, icons 28%, words 19%, dots 13%, bars 9%.
- Words: one line of words 42%, two lines of words 40%, no words 19%.

Rules: NAV-8, EMPTY-4, FEED-9, COPY-6, COMP-2, COMP-1.

## Canvas

`organism-canvas` · class `o-canvas`. A free area on which a person draws, places or edits. Read 46 times on 46 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-canvas-image-words-tools` | 14 | `z(image!*, tag)` |
| `organism-canvas-one-large-image` | 13 | `image!` |
| `organism-canvas-image-words-tools-tools` | 7 | `z(illustration!, icon-button@mr, caption@bm, icon-button@br)` |
| `organism-canvas-page-write` | 6 | `c(r(title!, spacer, logo), c(r(label, value)*), r(c(label, name, body), c(label, name, body)), box(caption), c(r(label, value)*))` |
| `organism-canvas-boxes-ground-tools` | 3 | `z(input, box(r(name!, icon-button))@tl)` |
| `organism-canvas-boxes-ground` | 2 | `c(g6(c(icon!, name)*), spacer, caption)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-canvas__image-photo` | 54% | middle centre | 88% | 46% |
| `o-canvas__image-illustration` | 26% | middle centre | 83% | 15% |
| `o-canvas__button-icon` | 26% | bottom right | 25% |  |
| `o-canvas__caption` | 26% | middle centre | 33% |  |
| `o-canvas__body` | 24% | middle centre | 45% |  |
| `o-canvas__title` | 20% | top left | 33% | 13% |
| `o-canvas__label` | 17% | middle left | 38% |  |
| `o-canvas__name` | 17% | middle centre | 50% | 9% |
| `o-canvas__value` | 17% | middle right | 25% |  |
| `o-canvas__icon` | 17% | top left | 25% |  |
| `o-canvas__button-primary` | 13% | bottom left | 50% |  |
| `o-canvas__button-secondary` | 13% | bottom left | 33% |  |

**Choices**

- Content: image with words or tools 46%, one large image 28%, page to write 15%, boxes on a ground 11%.
- Tools: none 76%, tools on it 24%.

Rules: AFFORD-16, LAY-8, AFFORD-13, DLG-7, ERR-6, COMP-2, COMP-1.

## Event

`molecule-event` · class `m-event`. One thing with a time: in a calendar, on a time line, in a feed. Read 41 times on 27 pictures; 2 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-event-time-right-icon` | 9 | `c(r(icon, label, spacer, time), box(c(r(icon, name!), time)))` |
| `molecule-event-no-time-icon` | 5 | `r(icon, box(body!))` |
| `molecule-event-no-time` | 3 | `r(box(c(label, value)), c(name!, subtitle), spacer, icon-button)` |
| `molecule-event-time-left-dot` | 3 | `r(c(time!, tag), c(title, r(dot, label, time, caption), body)*)` |
| `molecule-event-time-over-name-dot` | 3 | `r(c(dot!, divider), c(time, title, body))` |
| `molecule-event-time-over-name-icon` | 3 | `r(c(icon, divider), c(r(time, tag), name!, body))` |
| `molecule-event-time-under-name` | 3 | `c(name!, time)` |
| `molecule-event-time-left` | 2 | `r(c(time, caption), divider, c(name!, subtitle), spacer, tag)` |
| `molecule-event-time-left-icon` | 2 | `r(time, z(icon, divider@bm), box(c(name!, body, r(icon, caption), r(icon, link))))` |
| `molecule-event-time-right-dot` | 2 | `r(c(dot, divider), c(r(name!, time), body))` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-event__time` | 76% | top left | 23% | 15% |
| `m-event__name` | 56% | top centre | 26% | 54% |
| `m-event__icon` | 49% | middle left | 45% |  |
| `m-event__label` | 41% | top left | 41% |  |
| `m-event__body` | 39% | bottom centre | 44% | 15% |
| `m-event__dot` | 27% | middle left | 45% |  |
| `m-event__caption` | 22% | middle centre | 33% |  |
| `m-event__tag` | 22% | middle left | 22% |  |
| `m-event__link` | 20% | bottom centre | 38% |  |
| `m-event__subtitle` | 20% | bottom centre | 38% |  |
| `m-event__title` | 15% | top centre | 50% |  |
| `m-event__value` | 12% | middle left | 60% |  |

**Choices**

- Time: time at the right 29%, no time 24%, time over the name 20%, time at the left 17%, time under the name 10%.
- Start: with an icon 46%, none 22%, with a dot 20%, with people 10%, with an image 2%.

Rules: COMP-6, LOC-1, HIER-1, LAY-9, COLOR-7, COMP-2, COMP-1.

## Diagram

`organism-diagram` · class `o-diagram`. Boxes and lines: a process, a tree, a network. Read 36 times on 34 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-diagram-from-top-bottom-icons` | 13 | `c(g2(box(c(r(icon, label!), caption))*), box(r(icon, label)))` |
| `organism-diagram-drawing-words` | 9 | `z(illustration!, icon-button@mm*)` |
| `organism-diagram-boxes-joined-lines` | 5 | `c(box(label), plot-flow, box(label!), plot-flow, box(label), plot-flow, r(box(label), box(label)), plot-flow, box(label), plot-flow, box(label))` |
| `organism-diagram-boxes-joined-lines-icons` | 3 | `c(box(r(icon, label, value)), plot-flow!, r(box(c(r(label, dot, value), r(label, value), r(icon, label, value)*))*), plot-flow, r(box(c(r(label, value)*))*))` |
| `organism-diagram-drawing-words-icons` | 3 | `z(illustration!, label*, avatar@mm)` |

**Larger layouts: the whole block on a screen**

- `organism-diagram-flow` Flow of steps. Boxes in order joined by lines; the state of each box is marked. Good for: a document or order that passes many hands. Plan: `r(side:17, pad(c(head:11, graph)):83)`.
- `organism-diagram-data-model` Tables joined by their keys. Each kind of thing is a box with its fields; a line joins the field that both hold. Good for: how the data of a product hangs together. Plan: `pad(r(c(card(list*4):44, gap:8, card(list*3)):27, arrow:9, c(gap:16, card(list*5):60, gap):27, arrow:9, c(card(list*3):36, gap:10, card(list*4)):28))`.
- `organism-diagram-network` Network. Dots and lines without a fixed order; close dots belong together. Good for: finding groups and key links. Plan: `r(side:15, pad(net):62, panel5(c(title:10, setrows*4)):23)`.
- `organism-diagram-org-chart` Organisation chart. Boxes of people under their head, joined by lines. Good for: who reports to whom. Plan: `r(side:17, pad(c(head:11, org)):83)`.
- `organism-diagram-mind-map` Mind map. Ideas branch out from the middle. Good for: thinking out loud, a plan of a text. Plan: `z(plain, pad(mind))`.
- `organism-diagram-swimlanes` Process in lanes. One lane across for each owner, the steps run from left to right, a step moves down when the owner changes. Good for: work that goes from hand to hand. Plan: `pad(c(r(gap:14, label:20, gap:7, label:20, gap:7, label:20, gap):8, r(label:12, card(gap):20, arrow:7, card(gap):20, gap):25, gap:4, r(label:12, gap:27, card(gap):20, arrow:7, card(gap):20, gap):25, gap:4, r(label:12, gap:54, card(gap):20, gap):25, gap))`.
- `organism-diagram-state-machine` States with their ways. The usual states on one line; the ways back and the stops as curves and boxes beside it. Good for: an order, a ticket, a machine. Plan: `pad(c(gap:26, r(card(gap):18, arrow:9, card(gap):18, arrow:9, accent:18, arrow:9, card(gap):18):18, gap:14, r(gap:27, card(gap):18, arrowl:9, gap:0.1, card(gap):18, gap):18, gap))`.
- `organism-diagram-sequence` Messages between parties. The parties stand on top; time runs down; each arrow goes from one to another. Good for: what is sent, in which order. Plan: `pad(z(c(gap:15, life*4), c(r(gap:3.5, card(gap):18, gap:7, card(gap):18, gap:7, card(gap):18, gap:7, card(gap):18, gap:3.5):15, gap:9, r(gap:13, arrow:24, gap):5, gap:8, r(gap:38, arrow:24, gap):5, gap:8, r(gap:63, arrow:24, gap):5, gap:8, r(gap:38, arrowl:24, gap):5, gap:8, r(gap:13, arrowl:24, gap):5, gap)))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-diagram__label` | 56% | middle centre | 55% | 17% |
| `o-diagram__icon` | 53% | middle left | 53% |  |
| `o-diagram__name` | 33% | middle left | 42% | 31% |
| `o-diagram__caption` | 33% | middle centre | 50% |  |
| `o-diagram__image-illustration` | 31% | middle centre | 100% | 28% |
| `o-diagram__tag` | 28% | top left | 30% |  |
| `o-diagram__plot-flow` | 22% | middle centre | 100% | 14% |
| `o-diagram__button-icon` | 14% | top centre | 40% |  |
| `o-diagram__value` | 14% | bottom centre | 40% |  |
| `o-diagram__body` | 11% | bottom centre | 50% |  |
| `o-diagram__subtitle` | 8% | middle right | 33% |  |
| `o-diagram__title` | 8% | top left | 67% |  |

**Choices**

- Form: from top to bottom 39%, drawing with words 33%, boxes joined by lines 22%, from left to right 6%.
- Signs: with icons 56%, none 44%.

Rules: DIAG-1, DIAG-2, DIAG-3, DIAG-4, CRAFT-6, A11Y-2, COMP-2, COMP-1.

## Kanban board

`organism-kanban` · class `o-kanban`. Columns of states, with the things of each state as cards. Read 11 times on 11 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-kanban-cards-people-count-head` | 5 | `r(c(r(icon, title!, count), box(c(name, r(icon, label, spacer, time, avatar)))*)*)` |
| `organism-kanban-cards-words-count-head` | 4 | `r(c(r(title!, count, icon-button, icon-button), c(box(c(label, title, time))*)), c(title, body))` |

**Larger layouts: the whole block on a screen**

- `organism-kanban-columns` Board of columns. One column per state; a card moves from column to column. Good for: work that passes through 3 to 6 states. Plan: `r(side:17, pad(c(head:11, board*5)):83)`.
- `organism-kanban-swimlanes` Board with rows. Columns are states, rows are owners or projects. Good for: a board that several teams share. Plan: `pad(c(head:10, label:5, board*4:42, label:5, board*4))`.
- `organism-kanban-owner-boxes` One box per owner. Each person has a box with their items; an item is dragged to another box. Good for: sharing work between people. Plan: `pad(g3(card4(c(r(face:14, label):22, list*2))*6))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-kanban__title` | 82% | top centre | 67% | 82% |
| `o-kanban__name` | 82% | middle centre | 89% |  |
| `o-kanban__count` | 73% | top centre | 88% |  |
| `o-kanban__icon` | 64% | middle centre | 71% |  |
| `o-kanban__label` | 55% | middle centre | 50% | 9% |
| `o-kanban__avatar` | 45% | middle centre | 80% |  |
| `o-kanban__time` | 45% | middle centre | 60% |  |
| `o-kanban__caption` | 36% | top right | 25% |  |
| `o-kanban__button-icon` | 36% | top centre | 100% |  |
| `o-kanban__tag` | 27% | middle centre | 67% | 9% |
| `o-kanban__icon-more` | 27% | top centre | 67% |  |
| `o-kanban__dot` | 18% | top left | 50% |  |

**Choices**

- Card: cards with people 45%, cards of words 36%, cards with images 9%, cards with tags 9%.
- Column head: count in the head 82%, name in the head 9%, none 9%.
- Act: add a card 55%, none 45%.

Rules: GEST-1, TABLE-8, DENS-2, LAY-14, CHOICE-8, COMP-2, COMP-1.

## Timeline

`organism-timeline` · class `o-timeline`. Things in the order of time, along one line. Read 0 times on 17 pictures; 0 design systems publish it.


**Layouts: the whole block on a screen**

- `organism-timeline-vertical` Vertical line of events. Dots on one line, the newest on top; each dot has a date and a sentence. Good for: what happened to one thing. Plan: `c(back:9, pad5(c(title:8, line*7)))`.
- `organism-timeline-bars` Bars on a time line. Each item is a bar from its start to its end. Good for: plans and releases over weeks or months. Plan: `r(side:17, pad(c(head:11, gantt*8)):83)`.
- `organism-timeline-trace` Steps inside steps over time. A tree of steps at the left; at the right one bar for each, on one time axis. Good for: finding the slow step of a run. Plan: `pad(r(tree:30, c(label:8, gap:3, r(accent:96, gap):7, gap:5, r(gap:4, tint:30, gap):7, gap:5, r(gap:34, tint:46, gap):7, gap:5, r(gap:40, tint:18, gap):7, gap:5, r(gap:80, tint:16, gap):7, gap)))`.
- `organism-timeline-gantt` Bars with a table and links. A table of tasks at the left; bars and arrows of dependence at the right. Good for: projects where one task waits on another. Plan: `c(bar:8, r(pad4(rows3*9):34, split:1, pad4(gantt*9):65))`.
- `organism-timeline-two-sided` Events on both sides of a line. The line stands in the middle; events lie left and right in turn. Good for: a story told on a wide page. Plan: `pad(spine*4)`.
- `organism-timeline-horizontal` Dates on a line. Years or versions on one line, across or down. Good for: a history, a plan. Plan: `pad10(c(steps*5:30, cols*5))`.

Rules: COMP-6, CHOICE-8, DATA-11, COMP-2, COMP-1.

## Legend block

`molecule-legend-block` · class `m-legend-block`. A legend that stands outside its chart. Read 16 times on 9 pictures; 5 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-legend-block-line` | 6 | `r(dot, label!)*` |
| `molecule-legend-block-line-value` | 4 | `r(dot, label!, value, time)` |
| `molecule-legend-block-column` | 3 | `c(r(dot, label!)*, button)` |
| `molecule-legend-block-column-value` | 3 | `c(r(tag!*), caption)` |

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-legend-block__label` | 94% | middle left | 80% | 75% |
| `m-legend-block__dot` | 81% | middle left | 77% | 6% |
| `m-legend-block__caption` | 38% | middle centre | 33% |  |
| `m-legend-block__value` | 25% | middle centre | 50% | 6% |
| `m-legend-block__icon` | 12% | middle left | 50% |  |

**Choices**

- Direction: in a line 62%, in a column 38%.
- Value: none 56%, with its value 44%.

Rules: COMP-8, DATA-4, COLOR-7, DIAG-4, GEST-2, COMP-2, COMP-1.

## Tree

`organism-tree` · class `o-tree`. Things inside things, with levels that open. Read 0 times on 15 pictures; 0 design systems publish it.


**Layouts: the whole block on a screen**

- `organism-tree-outline` Tree. Names moved in by level; a small arrow opens a branch. Good for: folders, menus, parts. Plan: `r(panel5(tree*14):28, pad(c(head:11, text)):72)`.

Rules: COMP-6, NAV-1, DENS-1, COMP-2, COMP-1.

