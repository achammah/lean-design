# The arrangement

How the blocks of one page share the area, whatever the page is about.

How to read a plan line: `README.md` beside this file.

### One column (Stack)

`template-arrangement-single-column`

Every block takes the full width and stands under the one before.

- Good for: phones, and any page read from top to bottom.
- Seen: 328 screens, 14 publishers.
- Plan, phone: `pad5(c(title:8, pic:26, text*4:14, block, block))`
- Plan, desktop: `pad10(c(title:10, plain:26, plain, plain))`

### Narrow centred column (Containers)

`template-arrangement-centered-column`

The content keeps the width of a good line of text; both sides stay empty.

- Good for: reading, writing, one question, one form.
- Seen: 79 screens, 9 publishers.
- Plan, desktop: `r(gap:28, pad(c(title:12, text*14)):44, gap:28)`

### Split screen (Split-screen)

`template-arrangement-split-screen`

Two halves of equal weight stand side by side, each with its own subject.

- Good for: a message beside a form, two choices, a before and an after.
- Seen: 51 screens, 11 publishers.
- Plan, desktop: `r(pad10(c(gap, lbig*2:24, text*3:18, lbtn:12, gap)):50, pic:50)`
- Plan, phone: `c(pic:45, pad5(c(lbig*2:22, text*3:16, btn:14, gap)))`

### Main part and side column (Supporting pane)

`template-arrangement-main-and-aside`

About two thirds for the main part, one third for what supports it.

- Good for: a record, an article or a form with facts that help.
- Seen: 109 screens, 17 publishers.
- Plan, desktop: `pad(c(head:11, r(card(c(pic:40, text)):66, card(c(title:12, setrows*4)):34)))`
- Plan, phone: `pad5(c(title:8, pic:26, text*5:20, block))`

### List and detail (Split view)

`template-arrangement-list-detail`

A list takes about a third; the chosen line fills the rest.

- Good for: going through many items and dealing with each.
- Seen: 34 screens, 15 publishers.
- Plan, desktop: `r(side:15, pad4(list*8):29, split:1, pad6(c(title:10, text*4, pic:30, text)):55)`
- Plan, tablet: `r(pad4(list*8):38, split:1, pad5(c(title:10, pic:34, text)):61)`
- Plan, phone: `c(back:9, pad5(c(title:8, list*9)))`

### List over detail (Horizontal split)

`template-arrangement-list-over-detail`

The list keeps the upper part; the chosen line opens in the lower part.

- Good for: wide lines with many columns, such as logs or mail rules.
- Seen: 15 screens, 1 publisher.
- Plan, desktop: `r(side:15, c(pad4(rows5*6):56, split:1, pad6(c(title:16, r(text, text, text)))):85)`

### Three panes (Three vertical panes)

`template-arrangement-three-panes`

Places, then the list of the chosen place, then the chosen item.

- Good for: mail, notes, files: daily work with many items.
- Seen: 28 screens, 6 publishers.
- Plan, desktop: `r(side:16, pad4(list*8):28, split:1, pad6(c(title:10, text)):55)`

### Columns of levels (Column views)

`template-arrangement-column-browser`

Each choice opens a new column at the right with what it contains.

- Good for: deep sets where the path must stay in view.
- Seen: 1 screen, 4 publishers.
- Plan, desktop: `pad4(r(tree*9, split:1, tree*9, split:1, tree*9, split:1, c(pic:40, text)))`

### Fold-out panels (Foldout layout)

`template-arrangement-fold-out-panels`

A fixed summary stays at the left; wide panels open beside it one after the other.

- Good for: one object with 3 to 6 subjects that are read in order.
- Seen: 1 publisher.
- Plan, desktop: `r(panel5(c(title:12, text*4, gap)):24, card4(c(title:12, chart)):48, panel2(text*2):9, panel2(text*2):9, panel2(text*2):9)`

### Grid of equals (Grid)

`template-arrangement-equal-grid`

Cards of one size fill rows and columns; none is louder than the next.

- Good for: many items of the same kind and weight.
- Seen: 63 screens, 11 publishers.
- Plan, desktop: `pad(c(head:11, g4(block*8)))`
- Plan, phone: `pad5(c(title:8, g2(block*8)))`

### Columns of equal width (3 equal-width columns)

`template-arrangement-equal-columns`

Three or more columns stand side by side over the full height, each with its own list.

- Good for: states, people, days or feeds that are read side by side.
- Seen: 17 screens, 5 publishers.
- Plan, desktop: `pad(c(head:11, r(panel3(c(label:8, card2(gap):24, card2(gap):24, gap)), panel3(c(label:8, card2(gap):24, gap)), panel3(c(label:8, card2(gap):24, card2(gap):24, gap)), panel3(c(label:8, card2(gap):24, gap)))))`

### Bento grid (Bento)

`template-arrangement-bento`

Tiles of unequal size lock into one tight rectangle; each tells one small story.

- Good for: a set of facts or features with one lead.
- Seen: 21 screens, 8 publishers.
- Plan, desktop: `pad(r(c(card(chart):60, r(card(figure), card(ring)):40):50, c(card(pic):42, card(list*3):58):28, c(card(figure):30, card(bars):70):22))`
- Plan, phone: `pad5(c(card(chart):30, r(card(figure), card(ring)):22, card(list*3)))`

### Masonry (Masonry layout)

`template-arrangement-masonry`

Columns of one width, items of any height, packed without gaps.

- Good for: pictures of mixed shape, with no fixed order.
- Seen: 7 screens, 5 publishers.
- Plan, desktop: `pad(mix5*15)`
- Plan, phone: `pad5(mix2*6)`

### Bands from summary to detail (Stratified layouts)

`template-arrangement-summary-to-detail`

Figures on top, pictures of the data under them, the full list at the foot.

- Good for: a page that answers first and proves after.
- Seen: 112 screens, 2 publishers.
- Plan, desktop: `r(side:15, pad(c(head:10, kpi*4:17, card(chart):34, rows*4)):85)`
- Plan, phone: `c(back:9, pad5(c(kpi*2:16, card(chart):30, list*4)), tabbar:11)`

### Rows and columns with a meaning (Table Layouts)

`template-arrangement-matrix`

Blocks stand in a matrix: each row is one thing, each column one view of it.

- Good for: the same 3 or 4 facts for every region, team or product.
- Seen: 4 screens, 2 publishers.
- Plan, desktop: `pad(c(r(label, label, label, label):7, r(label, figure, chart, bars), r(label, figure, chart, bars), r(label, figure, chart, bars)))`

### Boxed groups (Panel)

`template-arrangement-grouped-panels`

Blocks of one subject share a pale ground and a title; air parts the groups.

- Good for: a page with 2 to 4 subjects of several blocks.
- Seen: 32 screens, 13 publishers.
- Plan, desktop: `pad(r(panel(c(label:9, kpi*2:28, card(chart))), panel(c(label:9, card(list*4), card(bars):34))))`

### Free mix of blocks (Open layouts)

`template-arrangement-free-blocks`

Blocks of several sizes fill a loose grid; place carries no meaning.

- Good for: a board a person builds for themself.
- Seen: 15 screens, 11 publishers.
- Plan, desktop: `pad(c(r(card(chart):46, card(ring):22, card(figure):32):46, r(card(figure):26, card(bars):40, card(list*3):34)))`

### Placed on a real shape (Schematic layouts)

`template-arrangement-schematic`

The blocks stand where the thing is: on a map, a floor plan, a body, a machine.

- Good for: the place of a fact is part of the fact.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `z(map, at[10 14 22 20](card(figure)), at[58 30 22 20](card(figure)), at[34 66 22 20](card(figure)))`

### Four quarters (Four quadrant)

`template-arrangement-quadrants`

Two lines cut the area in four; each quarter has one subject.

- Good for: 4 equal subjects, or a choice on two scales.
- Seen: 1 screen.
- Plan, desktop: `pad(c(r(card(chart), card(list*4)), r(card(bars), card(ring))))`

### One block in the middle (Bullseye)

`template-arrangement-single-centered-block`

One small block stands in the exact centre; nothing else is on the page.

- Good for: a sign-in, a message, an empty place.
- Seen: 32 screens, 7 publishers.
- Plan, desktop: `z(tint, at[33 20 34 60](card8(c(title:16, form*2, btn:20))))`
- Plan, phone: `pad8(c(gap, face:16, cbig*1:8, ctext*2:10, gap, btn:10))`

### Centre stage (Center stage)

`template-arrangement-center-stage`

The main thing takes the most area; small parts stand round it.

- Good for: one object rules: a film, a plan, a model.
- Seen: 50 screens, 4 publishers.
- Plan, desktop: `pad(r(tree*8:16, pic:62, c(card(figure):30, card(list*3)):22))`

### Picture from edge to edge (Immersive)

`template-arrangement-full-bleed-image`

One picture or film fills the screen; the words lie on a calm part of it.

- Good for: a place, a film, a product that sells by its look.
- Seen: 28 screens, 3 publishers.
- Plan, desktop: `z(pic, at[6 56 46 34](c(lbig*2, text*2:24, lbtn:24)))`
- Plan, phone: `z(pic, at[8 62 84 32](c(lbig*2, text*2:20, btn:26)))`

### Panels over a canvas (Floating panels)

`template-arrangement-panels-over-canvas`

The map or drawing fills the window; cards float on top at the edges.

- Good for: the place or the drawing must stay whole.
- Seen: 34 screens, 1 publisher.
- Plan, desktop: `z(map, at[2 4 26 92](card5(c(find:12, list*6))), at[74 4 24 30](card4(c(label:20, chart))))`

### Picture over a sheet (Backdrop)

`template-arrangement-image-and-sheet`

The upper part stays live: a map, a photo. A sheet with round corners carries the words.

- Good for: a phone screen with one live picture and facts about it.
- Seen: 42 screens, 2 publishers.
- Plan, phone: `z(map, at[0 52 100 48](sheet(c(grip:5, title:12, list*3, btn:20))))`
- Plan, tablet: `z(map, at[0 56 100 44](sheet(c(grip:6, title:14, list*2))))`

### Tabs (Module Tabs)

`template-arrangement-tabs`

A line of words switches one area between views of the same rank.

- Good for: 2 to 6 views of one thing, read one at a time.
- Seen: 56 screens, 29 publishers.
- Plan, desktop: `r(side:15, pad(c(head:11, tabs*5:9, plain)):85)`
- Plan, phone: `c(back:9, pad5(c(tabs*3:8, list*8)))`

### Folding parts (Accordion)

`template-arrangement-accordion`

Titles stand one under another; one or more of them open in place.

- Good for: long content of which a person needs one or two parts.
- Seen: 6 screens, 11 publishers.
- Plan, desktop: `r(gap:18, pad(c(title:11, panel2(title):11, card4(c(title:24, text*4)):38, panel2(title):11, panel2(title):11, gap)):64, gap:18)`
- Plan, phone: `pad5(c(title:8, panel2(title):9, card3(c(title:20, text*5)):34, panel2(title):9, panel2(title):9, gap))`

### Screens side by side (Pager indicator)

`template-arrangement-swipe-pages`

Whole screens of the same kind stand in a row; a swipe shows the next.

- Good for: a short set: days, cities, photos, first steps.
- Seen: 4 screens, 9 publishers.
- Plan, phone: `c(back:9, pad5(c(cfigure:26, pic, ctext*2:10)), dots*4:7)`

### Long page with an index (Table of contents)

`template-arrangement-long-page-with-index`

An index of the parts stays at the side while the page scrolls.

- Good for: one long page with 5 or more named parts.
- Seen: 2 screens, 4 publishers.
- Plan, desktop: `r(pad6(c(label:8, tree*7, gap)):22, pad(c(title:10, text*5, title:10, text*5)):78)`
- Plan, phone: `c(back:9, pad5(c(chips*4:8, title:8, text*6, title:8, text)))`

### Head that shrinks (Dynamic page layout)

`template-arrangement-collapsing-header`

A tall head names the thing; it shrinks to one line when the page scrolls.

- Good for: an object with a picture or figures worth a tall head.
- Seen: 4 screens, 4 publishers.
- Plan, phone: `c(pic:30, pad5(c(title:10, r(ghost, btn):12, list*5)))`
- Plan, desktop: `c(panel8(c(head:30, kpi*4)):34, pad(c(tabs*4:12, rows*5)))`

### Shelves (Carousels stacked)

`template-arrangement-shelves`

Rows with a title stand one under another; each row moves sideways.

- Good for: many groups, each with more items than fit.
- Seen: 29 screens.
- Plan, phone: `pad5(c(title:7, peek*2:26, title:7, peek*2:26, title:7, peek*2))`
- Plan, desktop: `pad(c(title:8, peek*5:38, title:8, peek*5))`

### Rows that swap sides (Alternating layout)

`template-arrangement-zigzag`

Picture and words change sides from one row to the next.

- Good for: 3 to 5 points, each with a picture of its own.
- Seen: 2 publishers.
- Plan, desktop: `pad10(c(r(pic, c(gap, lbig*1:22, text*3, gap)), r(c(gap, lbig*1:22, text*3, gap), pic)))`
- Plan, phone: `pad5(c(pic:22, title:8, text*3:12, pic:22, title:8, text*3))`

### One heavy side (Asymmetrical layout)

`template-arrangement-asymmetric`

A large part at one side is held in balance by air and small parts at the other.

- Good for: a page that should feel drawn, with one lead.
- Seen: 43 screens, 4 publishers.
- Plan, desktop: `pad10(r(c(lbig*3:54, gap, lbtn:12):62, c(gap:50, text*4, gap:10):28))`

### Parts that overlap (Broken grid)

`template-arrangement-overlap`

Pictures and words cross the edges of their columns and lie over each other.

- Good for: editorial and brand pages with strong pictures.
- Seen: 15 screens, 4 publishers.
- Plan, desktop: `z(at[8 10 46 62](pic), at[44 34 46 54](pic), at[14 60 40 26](lbig*2))`

### Lead story and columns (Magazine Layout)

`template-arrangement-magazine`

One large story, then smaller ones in columns of different width.

- Good for: news and journals, with a clear order of weight.
- Seen: 1 screen, 8 publishers.
- Plan, desktop: `pad(r(c(pic:56, lbig*2:18, text*3):54, c(pic:28, title:10, text*3, title:10, text*3):26, c(title:10, text*3, title:10, text*3, title:10, text*2):20))`
- Plan, phone: `pad5(c(pic:28, lbig*2:12, text*3:12, list*4))`

### Columns of text (Columns)

`template-arrangement-text-columns`

The text runs through 2 to 4 narrow columns, as in print.

- Good for: print, or a short wide screen.
- Seen: 1 screen, 7 publishers.
- Plan, paper: `pad(c(lbig*2:14, r(text, text, text)))`
- Plan, desktop: `pad8(c(lbig*1:14, r(text, text, text, text)))`

### One block of text (Manuscript grid)

`template-arrangement-manuscript`

One text block with margins all round; notes may stand in the margin.

- Good for: books, letters, contracts.
- Seen: 3 screens, 3 publishers.
- Plan, paper: `pad14(c(title:8, text*22))`

### Grid of modules (Grid Layout)

`template-arrangement-modular-grid`

Rows and columns cut the page in equal fields; a block takes one or more of them.

- Good for: pages with many small parts of mixed kind.
- Seen: 5 screens, 15 publishers.
- Plan, desktop: `pad(g4(plain*12))`
- Plan, paper: `pad(g3(plain*12))`

### Side by side (Comparison)

`template-arrangement-side-by-side`

Two or more things stand in parallel columns with the same parts at the same height.

- Good for: a choice, a check of two versions.
- Seen: 3 screens, 8 publishers.
- Plan, desktop: `pad(c(head:11, r(card(c(pic:36, setrows*4)), card(c(pic:36, setrows*4)), card(c(pic:36, setrows*4)))))`
- Plan, phone: `pad5(c(title:8, r(block, block):34, setrows*6))`

### Linked pictures of one data set (Data brushing)

`template-arrangement-linked-views`

Several charts show the same data; a choice in one lights up the others.

- Good for: a search for causes in one data set.
- Seen: 3 screens, 3 publishers.
- Plan, desktop: `pad(c(chips*5:9, r(card(bars):50, card(map):50):50, card(rows*4)))`

### Controls beside the result (Parameterized)

`template-arrangement-controls-and-result`

Choices stand in one column; the result beside them changes at once.

- Good for: a price, a chart, a product the person sets up.
- Seen: 15 screens, 5 publishers.
- Plan, desktop: `r(panel6(c(title:9, form*3, slider:10, slider:10)):28, pad(c(cfigure:22, chart)):72)`
- Plan, phone: `pad5(c(card(chart):40, slider:9, slider:9, form*2, btn:10))`

### Talk beside the work (Canvas)

`template-arrangement-chat-and-canvas`

The conversation stands in one column; what it makes stands in the other and changes live.

- Good for: an assistant that writes, codes or designs with the person.
- Seen: 8 screens, 3 publishers.
- Plan, desktop: `r(pad6(c(chat*5, composer:15)):38, panel6(card6(c(title:10, text*5, pic))):62)`
- Plan, phone: `c(back:9, seg*2:9, pad5(c(pic:30, text)), pad4(composer):12)`

### Panels a person docks (Dockable)

`template-arrangement-dockable-panels`

Panels have a grip; the person moves, widens, hides or stacks them.

- Good for: experts who work for hours in one tool.
- Seen: 5 screens, 5 publishers.
- Plan, desktop: `c(bar:7, r(panel3(tree*7):20, c(plain:66, panel3(code*4):34):56, c(panel3(form*2):50, panel3(list*3):50):24))`

### Line that opens in place (List inlay)

`template-arrangement-inline-expansion`

A press on a line shows its details under it; the list moves down.

- Good for: short details, and several open at once.
- Seen: 2 screens, 4 publishers.
- Plan, desktop: `r(side:15, pad(c(head:11, list*2:22, panel4(c(title:20, r(text, text))):34, list*3)):85)`
- Plan, phone: `c(back:9, pad5(c(title:8, list*2:22, panel3(text*5):24, list*4)))`

### One screen per point (Scroll snap)

`template-arrangement-scroll-snap`

Each band fills the window; a scroll snaps to the next.

- Good for: a short story with strong pictures.
- Seen: 1 screen, 1 publisher.
- Plan, desktop: `z(r(pad10(c(gap, lbig*2:30, text*2:16, gap)):50, pic:50), at[93 34 5 32](vsteps*4))`

### Round a centre (Radial)

`template-arrangement-radial`

The parts stand in a circle round the one thing that links them.

- Good for: one person or idea with 4 to 8 links.
- Seen: 1 publisher.
- Plan, desktop: `pad(net)`

### Two ends of one line (Flex)

`template-arrangement-space-between`

A title at the left end, acts at the right end, air between.

- Good for: every head of a page, card or line.
- Seen: 11 screens, 11 publishers.
- Plan, one band of a page: `pad10(c(r(title:40, gap, btn:14):30, r(list*2):50))`

### Mirror round the middle (Bilateral)

`template-arrangement-symmetric`

Both sides have the same weight round one middle line.

- Good for: a calm, formal page with one message.
- Seen: 4 screens, 2 publishers.
- Plan, desktop: `pad10(c(cbig*2:30, ctext*2:12, cbtn:13, cols*3))`

### On the lines of thirds (Rule of Thirds)

`template-arrangement-rule-of-thirds`

Two lines each way cut the area in nine; the main thing stands where they cross.

- Good for: a picture page with one subject off the middle.
- Seen: 3 screens, 3 publishers.
- Plan, desktop: `z(pic, at[33.3 0 .4 100](split), at[66.6 0 .4 100](split), at[4 58 28 34](c(lbig*2, lbtn)), at[58 26 14 22](accent))`

### Bands over the full width (Horizontal strips layout)

`template-arrangement-horizontal-bands`

Each band has one subject and its own ground; the bands follow from top to foot.

- Good for: a page that tells a story in steps.
- Seen: 15 screens, 6 publishers.
- Plan, whole page: `c(bar:6, pad8(c(cbig*2:50, cbtn)):24, panel6(cols*3):20, pad6(r(pic, text)):22, panel6(quote):16, foot:12)`

### Page that runs sideways (Horizontal scroll)

`template-arrangement-horizontal-scroll`

The whole page moves from left to right, not down.

- Good for: a story, a collection, a line of time.
- Seen: 1 screen, 4 publishers.
- Plan, desktop: `r(pad6(c(lbig*2:30, text)):34, pic:30, pad6(c(title:12, text)):24, pic:12)`

### Order along a Z (Z-pattern)

`template-arrangement-z-pattern`

Name and act at the top, then down across the middle, then the last act at the lower right.

- Good for: pages with few words and one act.
- Seen: 2 screens, 5 publishers.
- Plan, desktop: `pad8(c(r(title:40, gap, btn:16):12, r(gap:26, pic:48, gap:26), r(text*2:44, gap, btn:18):14))`

### Order along an F (F-Pattern)

`template-arrangement-f-pattern`

The first lines and the left edge carry the key words; the right side holds extras.

- Good for: pages full of text and results.
- Seen: 1 screen, 5 publishers.
- Plan, desktop: `pad8(r(c(lbig*1:12, text*2:14, title:10, text*3:18, title:10, text*3):66, panel(list*4):28))`

### Headings that tell the story (Layer-cake pattern)

`template-arrangement-layer-cake`

The headings alone, read from top to foot, give the whole message.

- Good for: long pages that people skim.
- Seen: 1 publisher.
- Plan, desktop: `pad10(c(lbig*1:12, text*2:14, lbig*1:12, text*2:14, lbig*1:12, text*2:14))`

### Filters on one line (Query/lightfilter)

`template-arrangement-filters-on-top`

The choices stand in one line over the set; each opens its own short list.

- Good for: 2 to 6 choices that change often.
- Seen: 34 screens, 8 publishers.
- Plan, desktop: `r(side:15, pad(c(head:11, r(find:30, chips*5):9, cards4*8)):85)`
- Plan, phone: `c(back:9, pad5(c(find:8, chips*4:7, list*8)))`

### Assistant beside the work (Docked)

`template-arrangement-assistant-docked`

The work keeps its page; the assistant has a narrow column at the right that can close.

- Good for: help with what is on the page.
- Seen: 7 screens, 1 publisher.
- Plan, desktop: `r(side:14, pad(c(head:11, rows4*9)):60, split:1, pad5(c(title:9, chat*3, gap, composer:15)):25)`
- Plan, phone: `z(pad5(c(title:8, list*8)), at[0 40 100 60](sheet(c(grip:4, chat*3, composer:18))))`

### Column with parts that break out (Bleed)

`template-arrangement-breakout`

Text keeps its narrow column; pictures and tables go wider, some to the edges.

- Good for: long articles with strong pictures.
- Seen: 2 screens, 4 publishers.
- Plan, desktop: `c(gap:3, r(gap:30, text*3, gap:30):18, r(gap:14, pic, gap:14):42, r(gap:30, text*5, gap:30))`

### Picture stays, words pass (Scroll to pan)

`template-arrangement-sticky-media`

The picture keeps its place and changes; short texts pass beside or over it.

- Good for: explaining a map or a process step by step.
- Seen: 3 publishers.
- Plan, desktop: `r(map:62, pad8(c(card4(text*3), gap:12, card4(text*3), gap:12, card4(text*3))):38)`
- Plan, phone: `z(map, at[8 58 84 24](card4(text*4)))`

### Large area with a small overview (Overview map)

`template-arrangement-overview-map`

The work area shows a part; a small picture in a corner shows the whole and the part in view.

- Good for: drawings, graphs and maps larger than the window.
- Seen: 1 screen, 1 publisher.
- Plan, desktop: `z(z(plain, pad(graph)), at[76 68 22 28](card2(z(graph, at[10 20 44 46](tint)))))`

### Look above, press below (Viewing area)

`template-arrangement-thumb-reach`

The upper third holds a large title and air; everything that is pressed starts under it.

- Good for: large phones held in one hand.
- Seen: 1 publisher.
- Plan, phone: `c(pad5(c(gap, lbig*1:26, text*1:14)):31, panel5(c(card3(setrows*3), card3(setrows*3))))`
