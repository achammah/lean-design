# Change with the width

What a layout becomes when the window gets narrower.

How to read a plan line: `README.md` beside this file.

### Fluid, then one column (Responsive)

`template-width-fluid-to-single-column`

Columns shrink with the window; only at the narrowest they stack.

- Good for: pages with two or three columns of equal rank.
- Seen: 10 publishers.
- Plan, desktop: `pad(c(pic:36, r(block, block, block)))`
- Plan, phone: `pad5(c(pic:20, block, block, block))`

### Columns that drop (Reflow)

`template-width-column-drop`

Each column keeps its width; the last one goes under the others first.

- Good for: a main part with one or two side columns.
- Seen: 6 publishers.
- Plan, desktop: `pad(r(plain:20, card(text*9):56, plain:24))`
- Plan, tablet: `pad5(c(r(plain:28, card(text*6)):66, plain))`
- Plan, phone: `pad5(c(card(text*8):50, plain, plain))`

### Another layout for each width (Layout Shifter)

`template-width-layout-shift`

Parts change places, not only size.

- Good for: a product used in full on every kind of screen.
- Seen: 6 publishers.
- Plan, desktop: `r(side:17, pad4(list*7):30, pad6(text*12):53)`
- Plan, phone: `c(back:9, pad5(list*8), tabbar:11)`

### Small changes only (Tiny Tweaks)

`template-width-tiny-tweaks`

One column everywhere; only the size of text and air changes.

- Good for: articles, forms, single pages.
- Seen: 4 publishers.
- Plan, desktop: `r(gap:26, pad(c(lbig*1:14, text*14)):48, gap:26)`
- Plan, phone: `pad5(c(lbig*1:9, text*16))`

### Parts that wait outside (Top)

`template-width-off-canvas`

The menu or the side column leaves the screen; a button brings it in.

- Good for: menus and filters on a phone.
- Seen: 5 publishers.
- Plan, desktop: `r(side:20, pad(text*12):80)`
- Plan, phone: `z(c(bar:9, pad5(text*14)), dim, at[0 0 70 100](side*8))`

### Menu to bar at the foot (Navigation suite)

`template-width-sidebar-to-bottom-tabs`

The side menu of words becomes a rail, then a bar of 3 to 5 places.

- Good for: an app with a phone version.
- Seen: 3 publishers.
- Plan, desktop: `r(side:17, pad(plain):83)`
- Plan, tablet: `r(rail:9, pad(plain):91)`
- Plan, phone: `c(pad5(plain), tabbar:11)`

### Menu that folds to icons (Sidebar that collapses to icons)

`template-width-sidebar-to-rail`

The same menu shrinks to a rail by a button or by itself.

- Good for: a desktop window that gets tight.
- Seen: 4 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, plain)):83)`
- Plan, tablet: `r(rail:8, pad(c(head:11, plain)):92)`

### Rest behind more (Priority+)

`template-width-priority-plus`

The first links stay; those that do not fit go into one button.

- Good for: a bar whose links differ in weight.
- Seen: 1 publisher.
- Plan, desktop: `c(bar*6:10, pad(plain))`
- Plan, phone: `z(c(bar:9, pad5(plain)), at[48 9 48 32](sheet4(c(label, label, label, label))))`

### Two panes to two screens (Split into different pages)

`template-width-panes-to-pages`

List and detail stand together on a wide screen; on a phone one leads to the other.

- Good for: every list with details.
- Seen: 1 publisher.
- Plan, desktop: `r(pad4(list*7):36, split:1, pad6(c(title:12, text*8)):63)`
- Plan, phone: `c(back:9, pad5(c(title:9, text*14)))`

### Side column to sheet (Side sheet to bottom sheet)

`template-width-aside-to-sheet`

The column at the right becomes a sheet that rises from the foot.

- Good for: facts and tools beside a main part.
- Seen: 3 publishers.
- Plan, desktop: `r(pad(pic):66, panel6(c(title:12, setrows*5)):34)`
- Plan, phone: `z(pad5(c(pic:50, text)), at[0 52 100 48](sheet(c(grip:5, title:14, setrows*4))))`

### Table to lines (Data-table to list)

`template-width-table-to-list`

Each line of the table becomes a small block: name on top, two facts under it.

- Good for: a table that people read on a phone.
- Seen: 5 publishers.
- Plan, desktop: `pad(rows5*10)`
- Plan, phone: `pad5(c(title:8, card3(text*2), card3(text*2), card3(text*2), card3(text*2), card3(text*2)))`

### Table with fewer columns (Priority columns)

`template-width-priority-columns`

The least needed columns go first; a button brings them back.

- Good for: a table where two columns decide.
- Seen: 2 publishers.
- Plan, desktop: `pad(rows6*10)`
- Plan, phone: `pad5(c(title:8, rows2*12))`

### Tabs to folding parts (Accordion to Tab)

`template-width-tabs-to-accordion`

Tabs side by side become titles one under another.

- Good for: 3 to 5 parts of one thing.
- Seen: 1 publisher.
- Plan, desktop: `pad(c(title:12, tabs*5:10, plain))`
- Plan, phone: `pad5(c(title:8, panel2(title):9, card3(text*5):30, panel2(title):9, panel2(title):9, gap))`

### Dialog to whole screen (Dialog to fullscreen)

`template-width-dialog-to-full-screen`

The box in the middle takes the whole phone, with its act at the top.

- Good for: forms in a box.
- Seen: 1 publisher.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[30 20 40 60](sheet7(c(title:14, form*3, btn:16))))`
- Plan, phone: `c(gap:2, r(gap:6, label:20, gap, btn:22, gap:6):7, pad5(c(title:8, form*4)))`

### More columns, same cards (Row columns)

`template-width-more-columns`

Cards keep their width; the number in a row changes.

- Good for: grids of pictures and cards.
- Seen: 4 publishers.
- Plan, desktop: `pad(cards5*10)`
- Plan, tablet: `pad5(cards3*9)`
- Plan, phone: `pad5(cards2*6)`

### Chart to its main facts (Responsive chart)

`template-width-simplified-chart`

The large chart becomes a figure with a small line; the rest waits behind a press.

- Good for: dashboards on a phone.
- Seen: 1 publisher.
- Plan, desktop: `pad(c(head:12, card(chart)))`
- Plan, phone: `pad5(c(card(c(label:16, figure:40, chart)):24, card(c(label:16, figure:40, chart)):24, card(c(label:16, figure:40, chart)):24, gap))`

### Half folded, on a table (Tabletop)

`template-width-tabletop-posture`

The hinge lies across: the picture stands above it, the controls lie under it.

- Good for: films, calls and the camera on a folding phone.
- Seen: 2 publishers.
- Plan, phone: `c(film:49, gap:2, pad5(c(title:14, slider:12, ctrls*3:30, gap)))`

### Half folded, like a book (Book posture)

`template-width-book-posture`

The hinge runs down the middle: one subject on each side of it.

- Good for: reading, list and detail on a folding phone.
- Seen: 2 publishers.
- Plan, tablet: `r(pad6(text*14):48, gap:4, pad6(c(pic:40, text*7)):48)`
