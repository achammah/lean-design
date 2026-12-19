# The frame

What stays on the screen while the content changes.

How to read a plan line: `README.md` beside this file.

### Side menu (Sidebar)

`template-frame-sidebar`

A menu of words stands at the left for the full height; the content fills the rest.

- Good for: more than 5 places, used all day on a wide screen.
- Seen: 96 screens, 31 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, plain)):83)`
- Plan, tablet: `r(side:24, pad(c(head:11, plain)):76)`

### Icon rail (Navigation rail)

`template-frame-icon-rail`

A thin strip of icons stands at the left; the content takes almost the whole width.

- Good for: few places, known by heart, and content that needs the width.
- Seen: 39 screens, 2 publishers.
- Plan, desktop: `r(rail:6, pad(c(head:11, plain)):94)`
- Plan, tablet: `r(rail:9, pad(c(head:11, plain)):91)`

### Rail beside a menu (Multiple sidebar body)

`template-frame-rail-and-sidebar`

A rail changes the area; a second column lists the places inside that area.

- Good for: two levels of places, such as several products or workspaces.
- Seen: 22 screens, 3 publishers.
- Plan, desktop: `r(rail:6, side:16, pad(c(head:11, plain)):78)`

### Floating menu panel (Inset sidebar)

`template-frame-floating-sidebar`

The menu is a card with air round it; the content stands on the same ground beside it.

- Good for: a calm product with one window and few lines of menu.
- Seen: 8 screens, 2 publishers.
- Plan, desktop: `z(plain, at[2 3 17 94](card(side)), at[21 3 77 94](card6(c(head:11, plain))))`

### Top bar (Header)

`template-frame-top-bar`

One bar holds the name, the places and the account; the content starts under it.

- Good for: 3 to 6 places and content that wants the full width.
- Seen: 182 screens, 40 publishers.
- Plan, desktop: `c(bar*4:9, pad(c(head:12, plain)))`
- Plan, phone: `c(bar:9, pad5(c(title:8, plain)))`

### Two bars at the top (Tab bar)

`template-frame-top-bar-and-tabs`

The first bar holds the product, the second the sections of the place that is open.

- Good for: sections that belong to one project or one shop.
- Seen: 21 screens, 15 publishers.
- Plan, desktop: `c(bar*3:9, pad6(tabs*6):11, pad(plain))`

### Top bar over a side menu (Page)

`template-frame-top-bar-and-sidebar`

The bar carries search and account over the full width; the menu starts under it.

- Good for: large products with a search that serves every place.
- Seen: 49 screens, 22 publishers.
- Plan, desktop: `c(bar*2:9, r(side:17, pad(plain):83))`

### Menu, content and aid (Ui shell right panel)

`template-frame-three-regions`

A menu at the left, the work in the middle, a panel of help or activity at the right.

- Good for: work that needs context in view the whole day.
- Seen: 7 screens, 8 publishers.
- Plan, desktop: `r(side:16, pad(c(head:11, plain)):60, panel6(c(title:10, list*5)):24)`

### Bar of places at the foot (Bottom Navigation)

`template-frame-bottom-tabs`

Three to five icons with words stand at the foot, under the thumb.

- Good for: a phone app with 3 to 5 equal places.
- Seen: 78 screens, 4 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, plain)), tabbar*5:11)`

### Foot bar with a raised act (Raised tab bar)

`template-frame-bottom-tabs-raised-action`

The middle of the bar is a larger round button that starts the main act.

- Good for: one act matters more than every place: scan, post, pay.
- Seen: 10 screens, 1 publisher.
- Plan, phone: `z(c(back:9, pad5(c(title:8, plain)), tabbar*5:11), at[40 83 20 11](fab))`

### Floating capsule bar (Floating tab bar)

`template-frame-bottom-tabs-floating`

The bar is a pill with air round it; a separate round button stands beside it.

- Good for: content that should run to the edge of the glass.
- Seen: 13 screens, 3 publishers.
- Plan, phone: `z(pad5(c(title:8, list*9)), at[6 88 66 8](card0(tabbar*4)), at[76 88 18 8](fab))`

### Foot bar with a running strip (Attached accessory)

`template-frame-bottom-tabs-with-strip`

A thin strip for what runs now sits on top of the bar: a song, a call, a trip.

- Good for: something goes on while the person looks elsewhere.
- Seen: 2 screens, 2 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, plain)), panel2(r(face:14, label, ctrls*1:20)):9, tabbar*5:11)`

### Back arrow only (One-window drilldown)

`template-frame-back-only`

A thin bar with a back arrow and a title; the rest is the content.

- Good for: a screen one or two steps deep on a phone.
- Seen: 163 screens, 2 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, plain)))`

### Hub of places (Clear Entry Points)

`template-frame-hub`

The first screen lists the places as tiles or lines; each place is a screen with a way back.

- Good for: many separate tools that a person uses one at a time.
- Seen: 1 screen, 7 publishers.
- Plan, phone: `pad5(c(title:9, g2(block*8)))`
- Plan, desktop: `c(bar:9, pad(c(title:10, g4(block*8))))`

### Menu behind a button (Hamburger menu)

`template-frame-hidden-drawer`

Nothing of the menu shows; a button opens it over the content.

- Good for: rare changes of place, or a tight width.
- Seen: 6 screens, 5 publishers.
- Plan, phone: `z(c(bar:9, pad5(c(title:8, list*8))), dim, at[0 0 72 100](side*8))`

### Bar of acts at the foot (Toolbar)

`template-frame-bottom-toolbar`

The bar holds what the person can do with this item, never where to go.

- Good for: reading, viewing or editing one thing on a phone.
- Seen: 18 screens, 7 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, text*18)), tabbar*4:9)`

### Tools round a canvas (Flat Navigation)

`template-frame-tools-around-canvas`

Thin tool strips stand at the edges; the work area takes the middle.

- Good for: making or changing one thing: a drawing, a plan, a film.
- Seen: 22 screens, 6 publishers.
- Plan, desktop: `c(bar:8, r(rail:6, plain:74, panel4(form*5):20))`

### Tabs of open items (Tab view)

`template-frame-document-tabs`

Each open item is a tab at the top, as in a browser; the person moves between them.

- Good for: several items stay open and are compared or copied between.
- Seen: 9 screens, 5 publishers.
- Plan, desktop: `c(panel2(chips*5):9, bar:7, pad(c(head:11, plain)))`

### Free windows (Primary window)

`template-frame-free-windows`

Windows of any size lie over each other on a desk; the front one is in use.

- Good for: tools for experts who place their own windows.
- Seen: 3 screens, 5 publishers.
- Plan, desktop: `z(tint, at[6 8 52 60](card0(c(bar:14, pad(text*6)))), at[34 28 56 60](card0(c(bar:14, pad(list*4)))), at[20 92 60 7](card0(logos*6)))`

### Trail of parents (Breadcrumbs)

`template-frame-breadcrumbs`

A line at the top names the parents of the page; each name leads back up.

- Good for: a deep tree of places, such as files or records in records.
- Seen: 25 screens, 7 publishers.
- Plan, desktop: `r(side:17, pad(c(r(label:12, label:12, label:12, gap):7, head:11, plain)):83)`

### No menu at all (Interstitial pages)

`template-frame-no-navigation`

The page holds one task; only a logo and a way out stand at the top.

- Good for: paying, signing, a first set-up, a test.
- Seen: 199 screens, 6 publishers.
- Plan, desktop: `c(r(gap:4, label:16, gap, label:8, gap:4):9, r(gap:30, c(title:10, form*3, btn:12, gap:12):40, gap:30))`
- Plan, phone: `pad5(c(back:9, title:9, form*4, gap, btn:10))`

### Fixed act at the foot (Sticky footer)

`template-frame-sticky-action-bar`

The content scrolls; a bar with the sum and the one act stays in view.

- Good for: buying, booking, saving a long form.
- Seen: 16 screens, 6 publishers.
- Plan, phone: `c(back:9, pad5(c(pic:36, title:8, text)), panel4(r(figure:40, btn:60)):13)`
- Plan, desktop: `c(bar:9, pad(c(title:10, form*4)), panel4(r(label, gap, ghost:14, btn:14)):12)`

### Everything by typing (Command bar)

`template-frame-command-first`

One field is the whole frame; results and acts appear under it while the person types.

- Good for: a fast tool for people who know what they want.
- Seen: 4 screens, 1 publisher.
- Plan, desktop: `z(tint, at[20 18 60 64](card4(c(find:18, list*5, r(label, gap):9))))`

### Panel inside another product (Browser extension)

`template-frame-embedded-panel`

The tool lives in a narrow column of a host page or program.

- Good for: an add-on that helps with what is already on the screen.
- Seen: 1 publisher.
- Plan, desktop: `r(c(bar:9, pad(text*9)):70, split:1, panel5(c(title:9, list*3, text*3, composer:16)):29)`

### Tools that float in front (Ornament)

`template-frame-floating-ornament`

A strip of controls floats over the edge of the window and moves with it.

- Good for: a canvas, a film or a map that must stay whole.
- Seen: 1 screen, 1 publisher.
- Plan, desktop: `z(pic, at[28 84 44 11](card2(logos*6)))`

### Site frame (Footer)

`template-frame-header-and-footer`

Bar on top, content in bands, and a foot with columns of links.

- Good for: a public site read by first-time visitors.
- Seen: 53 screens, 5 publishers.
- Plan, desktop: `c(bar*4:9, pad(plain), foot:22)`
- Plan, phone: `c(bar:8, pad5(plain), foot:20)`

### Side menu with groups that fold (Sidebar with collapsible sections)

`template-frame-sidebar-collapsible-groups`

The lines of the menu stand under group names; a group opens to show its lines.

- Good for: 10 to 40 places that fall into groups.
- Seen: 75 screens, 2 publishers.
- Plan, desktop: `r(panel5(tree*13):19, pad(c(head:11, plain)):81)`

### Tree as the menu (Side position tree navigation)

`template-frame-tree-sidebar`

Folders and pages stand as a tree of any depth; the open page is marked in it.

- Good for: files, documents, pages that people nest themselves.
- Seen: 4 screens, 2 publishers.
- Plan, desktop: `r(panel5(c(find:9, tree*13)):22, pad(c(title:11, text*10)):78)`

### Menu at the right (Sidebar on the right)

`template-frame-right-sidebar`

The menu or the tools stand at the right edge; the content starts at the left.

- Good for: tools that act on what stands left of them, and languages read from the right.
- Seen: 6 screens, 3 publishers.
- Plan, desktop: `r(pad(c(head:11, plain)):83, side:17)`

### Floating top bar (Floating headers)

`template-frame-floating-top-bar`

The bar is a pill with air round it; the page runs under it.

- Good for: sites with one strong first picture.
- Seen: 19 screens.
- Plan, desktop: `z(c(pic:46, pad(plain)), at[14 4 72 11](card0(bar*4)))`
- Plan, phone: `z(c(pic:40, pad5(plain)), at[5 3 90 8](card0(bar)))`

### Bar of word menus (Menu bar silhouette)

`template-frame-menu-bar`

One line of words, File, Edit, View, each opens a long menu; a line of signs under it.

- Good for: programs with a hundred commands.
- Seen: 4 screens, 3 publishers.
- Plan, desktop: `c(panel2(tabs*8):8, panel2(logos*12):8, r(plain:78, panel4(form*4):22))`

### Title band over the content (Title bar)

`template-frame-title-band`

Name of the place, its trail and its acts in one band that keeps its place on every page.

- Good for: a product where every page must tell where one is.
- Seen: 6 screens, 5 publishers.
- Plan, desktop: `r(side:17, c(panel8(c(label:30, head:70)):20, pad(plain)):83)`

### Strip that opens panels (Contextual side bar)

`template-frame-panel-strip`

A thin strip of signs at the right edge; each opens its own panel beside the work.

- Good for: several aids for one record: notes, contacts, help, history.
- Seen: 1 publisher.
- Plan, desktop: `r(side:15, pad(c(head:11, plain)):58, panel5(c(title:9, list*5)):22, rail:5)`
