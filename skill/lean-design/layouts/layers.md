# Layers

What opens on top of the page, and where it sits.

How to read a plan line: `README.md` beside this file.

### Dialog in the middle (Modals)

`organism-dialog-centered`

A box over a dimmed page with a title, a few lines and one or two acts.

- Good for: one question that cannot wait.
- Seen: 6 screens, 34 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[30 28 40 44](sheet7(c(title:16, text*3, r(gap, ghost:28, btn:28):22))))`
- Plan, phone: `z(pad5(c(title:8, list*8)), dim, at[10 34 80 32](sheet6(c(title:16, text*3, r(ghost, btn):26))))`

### Dialog that asks twice (Alert)

`organism-dialog-confirm`

The box names what will be lost; the risky act has its own word and colour.

- Good for: deleting, sending to many, paying.
- Seen: 8 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[32 30 36 38](sheet7(c(title:18, text*2, field:24, r(gap, ghost:28, btn:30):26))))`

### Dialog with a form (Modal/drawer form)

`organism-dialog-form`

Three to five fields in a box, the page stays behind.

- Good for: adding one thing from a list.
- Seen: 7 screens, 9 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[28 12 44 76](sheet7(c(title:11, form*4, r(gap, ghost:24, btn:24):13))))`

### Dialog in two halves (Large dialog)

`organism-dialog-split`

A wide box: words and act at the left, a picture or a live view at the right.

- Good for: a welcome, a new ability, a look at one item.
- Seen: 7 screens, 4 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[16 14 68 72](sheet0(r(pad8(c(gap:8, lbig*2:26, text*3, lbtn:16)):48, pic:52))))`

### Layer over the whole screen (Full-screen modal)

`organism-dialog-full-screen`

It covers everything and has its own head with a way out.

- Good for: a longer task on a phone, a photo.
- Seen: 3 screens, 5 publishers.
- Plan, phone: `c(gap:2, r(gap:6, label:20, gap, btn:22, gap:6):7, pad5(c(title:8, form*5)))`

### Sheet from the foot (Bottom sheet)

`organism-dialog-bottom-sheet`

A box that rises from the lower edge, with a grip; the page stays in view.

- Good for: choices and short tasks on a phone.
- Seen: 27 screens, 11 publishers.
- Plan, phone: `z(pad5(c(title:8, list*8)), dim, at[0 46 100 54](sheet(c(grip:5, title:13, setrows*4, btn:17))))`
- Plan, tablet: `z(pad5(c(title:8, list*8)), dim, at[18 40 64 60](sheet(c(grip:5, title:13, setrows*3, btn:17))))`

### List of acts from the foot (Share)

`organism-dialog-action-sheet`

A few acts as lines, the risky one in its colour, the way out apart.

- Good for: what can be done with this item.
- Seen: 5 publishers.
- Plan, phone: `z(pad5(c(title:8, list*8)), dim, at[4 54 92 32](sheet4(c(ctext*1, ctext*1, ctext*1, ctext*1))), at[4 88 92 9](sheet3(ctext*1)))`

### Panel from the side (Drawer)

`organism-panel-drawer`

A panel comes from the right edge over the page and holds one thing.

- Good for: details or a form without leaving the list.
- Seen: 4 screens, 20 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[62 0 38 100](sheet7(c(title:9, setrows*5, r(ghost, btn):12))))`

### Panel that stays beside (Inline drawer)

`organism-panel-docked`

The panel takes its own room; the page gets narrower and stays usable.

- Good for: going through many lines with their details open.
- Seen: 2 screens, 7 publishers.
- Plan, desktop: `r(side:15, pad(c(head:11, rows4*9)):56, panel6(c(title:9, pic:26, setrows*4)):29)`

### Tall sheet over the page (Tearsheet)

`organism-dialog-tall-sheet`

A large sheet rises and leaves a strip of the page on top; it has steps inside.

- Good for: a task of some minutes that starts from a list.
- Seen: 5 screens, 4 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[8 8 84 92](sheet0(r(panel6(vsteps*4):24, pad8(c(title:10, form*3, r(gap, ghost:16, btn:16):12)):76))))`

### Small card at a control (Popover)

`organism-popover-card`

A card with a point towards the control that opened it.

- Good for: one short choice or explanation.
- Seen: 22 screens, 14 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), at[60 18 30 44](sheet5(c(label:14, setrows*3, btn:18))))`

### Word at the pointer (Tooltip)

`molecule-tooltip-text`

One line that names or explains the thing under the pointer.

- Good for: a sign without a word, an exact value in a chart.
- Seen: 11 screens, 4 publishers.
- Plan, desktop: `z(pad(c(head:12, card(chart))), at[46 34 22 14](dark3(plain)))`

### Small tools at the selection (Command bar flyout)

`organism-popover-selection-tools`

A short bar of acts floats right over the chosen words or thing.

- Good for: text, drawings, tables: acts close to the hand.
- Seen: 2 screens, 3 publishers.
- Plan, desktop: `z(r(gap:22, pad(c(title:12, text*14)):56, gap:22), at[34 40 30 7](tint), at[36 26 34 11](dark2(logos*5)))`
- Plan, phone: `z(c(back:9, pad5(text*18)), at[20 46 50 5](tint), at[12 36 70 7](dark2(logos*4)))`

### Table that drops from a field (Lookup basic)

`organism-popover-autocomplete`

A press on a field opens a small table with a search to take the value from.

- Good for: choosing a client, an article, an account out of thousands.
- Seen: 4 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, form*5)):83), at[21 42 52 50](sheet4(c(find:18, rows4*5))))`
- Plan, phone: `z(c(back:9, pad5(form*6)), at[6 32 88 48](sheet4(c(find:14, list*5))))`

### Menu that drops (Menus)

`organism-menu-dropdown`

A short list of acts or choices under the control.

- Good for: 3 to 10 acts of one kind.
- Seen: 9 screens, 10 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), at[68 20 24 48](sheet4(c(label, label, label, label, label))))`

### Wide menu (Mega menu)

`organism-menu-mega`

A panel as wide as the page, with groups of links and one picture.

- Good for: a site or shop with many parts.
- Seen: 4 publishers.
- Plan, desktop: `c(bar*5:9, card8(r(text*5, text*5, text*5, pic:26)):46, gap)`

### Menu at the pointer (Context menu)

`organism-menu-context`

The acts for the thing under the pointer, at its place.

- Good for: fast work with a mouse, a long press on a phone.
- Seen: 3 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, cards4*8)):83), at[50 44 22 42](sheet4(c(label, label, label, label))))`

### Field over the page (Command menu)

`organism-dialog-command-menu`

A field in the upper middle; places and acts under it while one types.

- Good for: people who work with the keyboard.
- Seen: 3 screens, 7 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[24 14 52 62](sheet4(c(find:16, label:8, list*4))))`

### Short message at an edge (Toast)

`molecule-alert-toast`

One line that comes and goes, with an undo.

- Good for: a thing that went well and needs no answer.
- Seen: 7 screens, 10 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), at[62 82 34 12](dark3(r(label, gap, label))))`
- Plan, phone: `z(c(back:9, pad5(c(title:8, list*9))), at[5 88 90 8](dark3(label)))`

### Panel of notices (Notification panel)

`organism-panel-notifications`

The last notices by day, opened from the bell, with read and unread.

- Good for: a look without leaving the work.
- Seen: 2 screens, 5 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), at[60 10 38 84](sheet5(c(r(title, ghost:26):11, tabs*3:9, list*6))))`

### Panel of filters (Filter)

`organism-panel-filters`

Groups of choices at the side or over the list, with the number of results.

- Good for: sets with 4 filters or more.
- Seen: 10 publishers.
- Plan, desktop: `r(side:15, panel5(c(title:8, setrows*7, btn:10)):25, pad(c(head:11, cards3*6)):60)`
- Plan, phone: `z(pad5(c(title:8, list*8)), dim, at[0 20 100 80](sheet(c(grip:4, title:9, chips*3:8, slider:8, setrows*4, btn:11))))`

### Basket from the side (Cart drawer)

`organism-panel-cart`

The goods, the sum and the way to pay, over the shop.

- Good for: adding and going on.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[64 0 36 100](sheet6(c(title:8, r(pic:30, text*2):18, r(pic:30, text*2):18, gap, setrows*2:16, btn:11))))`

### Picture over a dark page (Image Preview)

`organism-dialog-lightbox`

The picture large, with arrows and a way out.

- Good for: photos inside a page.
- Seen: 4 publishers.
- Plan, desktop: `z(pad(tiles5*15), dim, at[14 10 72 80](pic))`

### Marks on the real screen (Coach marks)

`organism-popover-coach-marks`

One part stays light, the rest goes dark; a small card explains it.

- Good for: showing a new ability in its place.
- Seen: 9 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[70 6 20 10](btn), at[54 20 34 26](sheet5(c(title:24, text*2, r(gap, btn:30):28))))`

### Bar for what is chosen (Bulk actions)

`organism-toolbar-selection-bar`

When lines are ticked, a bar with the count and the acts floats at the foot.

- Good for: one act on many lines.
- Seen: 1 screen, 6 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows5*9)):83), at[34 84 46 12](dark3(r(label, gap, label, label, label))))`

### Small window in the corner (Chat widget)

`organism-dialog-corner-window`

A round button opens a small talk window that stays while the page moves.

- Good for: help on a site, an assistant in a product.
- Seen: 3 screens, 5 publishers.
- Plan, desktop: `z(c(bar:8, pad(c(lbig*2:26, text*3:18, cards3*3))), at[68 30 28 58](sheet4(c(title:12, chat*3, composer:20))), at[90 90 8 9](fab))`

### Question about cookies (Cookie Banner)

`molecule-alert-cookie-consent`

A bar or card at the lower edge with two equal answers.

- Good for: the first visit to a site.
- Seen: 1 screen, 6 publishers.
- Plan, desktop: `z(c(bar:8, pad(c(lbig*2:26, text*3:18, cards3*3))), at[4 78 92 18](sheet5(r(text*2, ghost:16, btn:16))))`

### Offer over the page (Pop up window design)

`organism-dialog-offer`

A box with a gain and a field, after some time or at the way out.

- Good for: a shop or a journal that wants a mail.
- Seen: 2 publishers.
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[26 18 48 64](sheet0(r(pic:44, pad6(c(gap:6, lbig*2:28, text*2, field:16, btn:16))))))`

### Small film that stays (Picture-in-picture)

`molecule-player-picture-in-picture`

A small picture of the film or call moves along in a corner.

- Good for: watching or talking while doing something else.
- Seen: 1 publisher.
- Plan, phone: `z(c(back:9, pad5(c(title:8, list*9))), at[46 66 48 20](film))`

### Panel at the foot (Webterminal)

`organism-panel-bottom-panel`

A panel comes up from the lower edge and can be made taller.

- Good for: code, faults, the parts of a chosen line.
- Seen: 1 publisher.
- Plan, desktop: `c(r(side:17, pad(c(head:16, rows5*6)):83):64, panel5(c(tabs*3:20, code*6)))`
