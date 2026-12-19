# Screens of an app, by job

What the person comes to the screen to do.

How to read a plan line: `README.md` beside this file.

## See how things stand

### Overview (Dashboard)

`template-screen-dashboard`

Figures on top, one or two pictures of the data, then the lists that need a look.

- Good for: the start of the day for someone who runs something.
- Seen: 85 screens, 31 publishers.
- Usual on a phone (8 screens): frame two bars at the top 3; arrangement one column 4 or bands from summary to detail 2; view lines that start with an object 5, row of figures 4, one large chart 2.
- Usual on a desktop (75 screens): frame side menu 29 or side menu with groups that fold 23; arrangement bands from summary to detail 60 or main part and side column 25; view row of figures 66, one large chart 61, table 29.
- Plan, desktop: `r(side:17, pad(c(head:11, kpi*4:18, r(card(chart):62, card(list*4):38))):83)`
- Plan, phone: `c(back:9, pad5(c(figure:12, card(chart):30, list*4)), tabbar*5:11)`

### Board of blocks a person arranges (Customizable dashboard)

`template-screen-custom-dashboard`

Blocks can be added, moved and widened; the board is saved.

- Good for: people with the same data and different questions.
- Seen: 3 screens, 6 publishers.
- Usual on a desktop (3 screens): frame top bar 2; arrangement mixed; view cards 3.
- Plan, desktop: `r(side:17, pad(c(head:11, r(card(chart):40, card(ring):26, card(figure):34):46, r(card(figure):26, card(list*3):38, z(panel(gap), at[42 38 16 24](fab)):36))):83)`

### Wall of live panels (Command center design)

`template-screen-command-center`

Dense panels fill the whole screen; nothing scrolls; a fault takes a strong colour.

- Good for: a room that watches something live.
- Seen: 4 publishers.
- Plan, desktop: `dark4(g4(card3(chart), card3(figure), card3(bars), card3(chart), card3(map), card3(list*2), accent, card3(figure), card3(bars), card3(chart), card3(ring), card3(list*2)))`

### Analysis of one question (Analytics)

`template-screen-analytics`

Filters on top, one large picture, then the table behind it.

- Good for: someone asks why.
- Seen: 25 screens, 6 publishers.
- Usual on a phone (3 screens): frame no menu at all 2; arrangement one column 2; view one large chart 3.
- Usual on a desktop (20 screens): frame side menu with groups that fold 7 or side menu 7; arrangement bands from summary to detail 17 or main part and side column 6; view one large chart 17, row of figures 15, bars against a limit 9.
- Plan, desktop: `r(side:17, pad(c(head:11, chips*5:9, card(chart):46, rows5*5)):83)`
- Plan, phone: `c(back:9, pad5(c(seg*4:8, figure:12, card(chart):36, hbars*5)))`

### List with charts as filters (Analytical list page)

`template-screen-charts-as-filters`

Small charts above the table; a press on a bar filters the table.

- Good for: finding the lines behind a figure.
- Seen: 1 screen, 1 publisher.
- Plan, desktop: `r(side:17, pad(c(head:11, r(card(bars), card(ring), card(bars)):30, rows5*7)):83)`

### Trading screen (Trading terminal)

`template-screen-trading`

A list of markets at one side, one live price chart in the middle, the open offers and a short order form at the other side.

- Good for: someone who buys and sells at a moving price.
- Seen: 1 screen.
- Plan, desktop: `c(bar:7, r(card(list*9):18, c(card(chart):66, card(rows5*3):34):56, c(card(hbars*8):56, card(form*3):44):26):93)`
- Plan, phone: `c(back:9, pad5(c(figure:12, card(chart):40, r(list*4, list*4):36)))`

### Report in words and pictures (Magazine dashboards)

`template-screen-data-story`

One long page: a claim, the picture that proves it, then the next claim.

- Good for: results for people who were not there.
- Seen: 2 publishers.
- Plan, desktop: `r(gap:18, pad(c(lbig*1:11, text*2:10, card(chart):34, lbig*1:11, text*2:10, card(bars))):64, gap:18)`
- Plan, phone: `pad5(c(lbig*2:13, text*2:9, chart:26, title:8, text*3:13, bars))`

### Start page of a person (Homepage)

`template-screen-home`

A greeting, what waits for them, and shortcuts to what they opened last.

- Good for: people with several kinds of work.
- Seen: 28 screens, 12 publishers.
- Usual on a phone (12 screens): frame top bar 3 or no menu at all 3; arrangement one column 10; view lines that start with an object 5, lines under sticky heads 5, cards 3.
- Usual on a tablet (3 screens): frame mixed; arrangement mixed; view cards 3.
- Usual on a desktop (13 screens): frame side menu 7 or top bar 4; arrangement bands from summary to detail 4 or one column 4; view lines that start with an object 6, row of figures 5, cards 4.
- Plan, desktop: `r(side:17, pad(c(head:11, r(cards3*3:64, card(list*4):36):42, r(card(list*4):64, card(month):36))):83)`
- Plan, phone: `c(back:9, pad5(c(g2(block*4):34, label:5, list*5)), tabbar*5:11)`

### State of services (Status page)

`template-screen-status`

One line per service with its state; the past days as small marks; faults below.

- Good for: is it me or is it them.
- Seen: 2 screens, 3 publishers.
- Plan, desktop: `r(gap:16, pad(c(panel(title):13, r(text*4:30, heat30*4):34, title:10, line*3)):68, gap:16)`
- Plan, phone: `c(back:9, pad5(c(panel(title):10, list*3, title:7, line*3)))`

### Plan and use (Billing)

`template-screen-billing`

The plan, what is used of it, the price, the invoices.

- Good for: the person who pays.
- Seen: 4 screens, 4 publishers.
- Usual on a desktop (4 screens): frame side menu with groups that fold 3; arrangement bands from summary to detail 3 or boxed groups 2; view bars against a limit 4, one large chart 3, table 2.
- Plan, desktop: `r(side:17, pad(c(head:11, r(card(c(title:26, figure, btn:26)), card(c(label:16, meter, label:16, meter, label:16, meter))):42, rows4*5)):83)`
- Plan, phone: `c(back:9, pad5(c(card(c(title, figure, btn)):26, label:5, c(label, meter):10, c(label, meter):10, label:5, setrows*4)))`

### Parts and values of a design (Foundations page)

`template-screen-foundations`

Colours, type, spaces and corners as samples in rows, each with its name and value.

- Good for: people who build with one set of parts.
- Seen: 1 publisher.
- Plan, desktop: `r(side:17, pad(c(head:11, tiles*8:24, gap:3, r(c(lbig*1, text*2), c(title, text*3)):26, gap:3, hbars*4:20, r(card(gap), card(gap), card(gap), card(gap)):18)):83)`

### One goal and its progress (Progress)

`template-screen-goal-progress`

A ring or bar tells how far; the days or steps stand under it.

- Good for: saving, training, learning.
- Seen: 1 screen, 2 publishers.
- Plan, phone: `c(back:9, pad5(c(ring:40, r(face, face, face, face, face, face, face):9, list*4)), tabbar*5:11)`

### Balance with its movements (Account overview)

`template-screen-account-balance`

One sum large, the few acts with it, then the latest movements as lines.

- Good for: a bank account, a card, a wallet, a savings pot.
- Seen: 13 screens, 1 publisher.
- Usual on a phone (6 screens): frame no menu at all 2 or top bar 2; arrangement one column 6; view lines that start with an object 4, cards 2, row of figures 2.
- Usual on a tablet (4 screens): frame icon rail 2; arrangement one column 3; view lines that start with an object 4, row of figures 3, cards 2.
- Usual on a desktop (3 screens): frame side menu 2; arrangement main part and side column 2 or bands from summary to detail 2; view row of figures 3, cards 3.
- Plan, phone: `c(back:9, pad5(c(label:5, figure:12, r(face, face, face, face):12, label:5, list*6)), tabbar*5:11)`
- Plan, desktop: `r(side:17, pad(c(head:11, r(card(c(label:16, figure:34, r(btn, ghost, ghost):22, gap)):44, card(chart):56):46, list*5)):83)`

### Points and what they buy (Loyalty)

`template-screen-loyalty`

The points large, how far to the next step, then the gifts with their price in points.

- Good for: shops, fares and games that want people back.
- Seen: 2 screens.
- Plan, phone: `c(back:9, pad5(c(z(blue, pad5(c(label:24, figure, meter:16))):26, label:5, peek*2:30, list*3)), tabbar*5:11)`

### Plan of the day (Today)

`template-screen-today`

The meetings and the tasks of one day in one column, with what is left to do.

- Good for: one person's day.
- Seen: 14 screens.
- Usual on a phone (12 screens): frame back arrow only 5 or foot bar with a raised act 3; arrangement one column 12; view lines to tick 12, lines under sticky heads 4, lines that start with an object 3.
- Plan, phone: `c(back:9, pad5(c(title:8, panel3(c(label, label, label)):17, ticks*8)), tabbar*5:11)`
- Plan, desktop: `r(side:17, pad(c(head:11, r(ticks*9:52, card(day):48))):83)`

## Work through many things

### Work list of records (Index)

`template-screen-record-list`

Search and filters, one large table, acts on the chosen lines.

- Good for: office work on orders, clients, cases.
- Seen: 37 screens, 14 publishers.
- Usual on a phone (5 screens): frame bar of places at the foot 2 or top bar 2; arrangement one column 4; view lines that start with an object 3, lines under sticky heads 2, cards 2.
- Usual on a tablet (3 screens): frame mixed; arrangement list and detail 2; view lines that start with an object 2.
- Usual on a desktop (29 screens): frame side menu with groups that fold 8; arrangement one column 17 or bands from summary to detail 8; view table 19, lines that start with an object 8.
- Plan, desktop: `r(side:17, pad(c(head:11, r(find:34, chips*4):9, rows6*9)):83)`
- Plan, phone: `c(back:9, pad5(c(find:8, chips*4:7, list*8)))`

### Pile to finish (Worklist)

`template-screen-worklist`

A list that gets shorter: the first line is next, and it says what to do.

- Good for: approvals, checks, calls to make.
- Seen: 14 screens, 4 publishers.
- Usual on a phone (10 screens): frame back arrow only 5 or no menu at all 4; arrangement one column 8; view lines to tick 5, lines that start with an object 4.
- Plan, desktop: `r(side:17, pad(c(head:11, seg*3:9, card(r(c(title:24, text*2, r(btn, ghost):30):70, pic)):30, list*5)):83)`
- Plan, phone: `c(back:9, pad5(c(seg*2:8, card3(c(title:20, text*2, r(btn, ghost):28)):26, list*6)))`

### Inbox (Messages)

`template-screen-inbox`

Folders, the lines of messages, and the open message.

- Good for: mail, support, requests.
- Seen: 17 screens, 8 publishers.
- Usual on a phone (9 screens): frame bar of places at the foot 3; arrangement one column 9 or tabs 4; view lines that start with an object 9, lines under sticky heads 3.
- Usual on a tablet (3 screens): frame mixed; arrangement mixed; view lines that start with an object 3.
- Usual on a desktop (5 screens): frame mixed; arrangement three panes 2; view lines that start with an object 4, lines under sticky heads 2, bubbles 2.
- Plan, desktop: `r(side:15, pad4(c(find:9, list*8)):30, split:1, pad6(c(title:10, text*8, gap, composer:15)):54)`
- Plan, phone: `c(back:9, pad5(c(find:8, list*9)), tabbar*5:11)`

### Notes (Notes app)

`template-screen-notes`

Folders or tags, the list of notes, and the open note that can be typed in.

- Good for: things a person writes for themself.
- Seen: 13 screens.
- Usual on a tablet (3 screens): frame no menu at all 2; arrangement list and detail 2; view lines that start with an object 2, lines to tick 2.
- Usual on a desktop (8 screens): frame side menu 3 or tabs of open items 2; arrangement three panes 5 or list and detail 3; view lines that start with an object 5, lines to tick 4, lines under sticky heads 4.
- Plan, desktop: `r(side:14, panel4(list*8):27, split:1, pad7(c(lbig*1:12, text*9)):58)`
- Plan, phone: `c(back:9, pad5(c(title:8, find:8, list*8)), logos*4:6)`

### One letter (Message detail)

`template-screen-message-detail`

Who and when on top, the text in one column, the ways to answer at the foot.

- Good for: a mail, a long message.
- Seen: 6 screens.
- Usual on a phone (5 screens): frame back arrow only 5; arrangement one column 5; view mixed.
- Plan, phone: `c(back:9, pad5(c(lbig*1:9, r(face:14, text*2):9, text*11)), panel3(r(ghost, ghost, ghost)):10)`
- Plan, desktop: `r(side:16, pad8(c(lbig*1:11, r(face:7, text*2):10, text*9, gap, r(ghost:16, ghost:16, gap):10)):84)`

### Board of work (Project board)

`template-screen-project-board`

Columns of states over the full width, filters on one line.

- Good for: a team that plans together.
- Seen: 17 screens, 1 publisher.
- Usual on a tablet (3 screens): frame no menu at all 2; arrangement columns of equal width 3; view board of columns 3.
- Usual on a desktop (12 screens): frame top bar 4 or no menu at all 3; arrangement columns of equal width 12; view board of columns 12, cards 6.
- Plan, desktop: `r(rail:6, pad(c(head:10, chips*4:8, board*5)):94)`
- Plan, phone: `c(back:9, pad5(c(tabs*3:8, card3(text*2), card3(text*2), card3(text*2), card3(text*2))))`

### Calendar (Calendar (page))

`template-screen-calendar`

The grid of the week or month, a small month and the calendars at the side.

- Good for: appointments of one person or a few.
- Seen: 21 screens, 3 publishers.
- Usual on a phone (10 screens): frame bar of places at the foot 3 or back arrow only 3; arrangement one column 9; view list by day 5, day by hours 3.
- Usual on a tablet (3 screens): frame mixed; arrangement one column 2; view list by day 2.
- Usual on a desktop (8 screens): frame side menu 3 or top bar 2; arrangement main part and side column 4 or one column 3; view week by hours 4, lines to tick 4, month 4.
- Plan, desktop: `r(panel5(c(month:34, list*5)):20, pad(c(head:10, week5)):80)`
- Plan, phone: `c(back:9, pad5(c(month:42, list*4)), tabbar*5:11)`

### Staff schedule (Staff schedule (page))

`template-screen-staff-schedule`

People down, days or hours across, shifts in the cells, gaps in a strong colour.

- Good for: planning who works when.
- Seen: 6 screens.
- Usual on a desktop (4 screens): frame mixed; arrangement rows and columns with a meaning 2 or list over detail 2; view people by time 4.
- Plan, desktop: `r(side:17, pad(c(head:11, chips*4:8, sched*9)):83)`
- Plan, phone: `c(back:9, pad5(c(chips*5:8, r(face:14, block):15, r(face:14, block):15, r(face:14, block):15, r(face:14, block):15)), tabbar*5:11)`

### Project plan (Project timeline (page))

`template-screen-project-timeline`

Tasks at the left, bars over the weeks, today as a line.

- Good for: a project with steps that wait on each other.
- Seen: 1 publisher.
- Plan, desktop: `c(bar:8, r(pad4(rows3*9):30, split:1, pad4(gantt*9):69))`

### Map of things (Map)

`template-screen-map`

The map fills the window, a search and a list float on it.

- Good for: fleets, shops, sites, events nearby.
- Seen: 9 screens, 5 publishers.
- Usual on a phone (3 screens): frame mixed; arrangement picture over a sheet 2; view map with pins 2.
- Usual on a desktop (3 screens): frame mixed; arrangement panels over a canvas 3; view map with pins 3.
- Plan, desktop: `z(map*4, at[2 4 28 92](card5(c(find:11, chips*3:8, list*5))), at[92 6 6 22](card2(c(face, face))))`
- Plan, phone: `z(map*4, at[5 4 90 9](find), at[0 62 100 38](sheet(c(grip:6, list*3))))`

### Library (Gallery (page))

`template-screen-library`

Covers or tiles of what is saved, with filters and the last opened on top.

- Good for: photos, books, songs, designs.
- Seen: 34 screens, 9 publishers.
- Usual on a phone (16 screens): frame bar of places at the foot 6 or top bar 4; arrangement one column 11; view cards 7, lines that start with an object 6, lines under sticky heads 4.
- Usual on a tablet (5 screens): frame bar of places at the foot 2; arrangement three panes 2 or grid of equals 2; view wall of pictures 3, lines that start with an object 3, carousel 2.
- Usual on a desktop (13 screens): frame top bar over a side menu 5; arrangement grid of equals 4; view cards 9.
- Plan, desktop: `r(side:15, pad(c(head:10, label:5, peek*5:26, label:5, tiles6*12)):85)`
- Plan, phone: `c(back:9, pad5(c(seg*3:8, label:5, peek*2:22, tiles3*9)), tabbar*5:11)`

### Library of starting points (Templates library)

`template-screen-template-gallery`

Kinds at the left, pictures of ready starts, one empty start first.

- Good for: nobody should start from nothing.
- Seen: 3 screens, 3 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, r(tree*8:20, cards4*8:80))):83)`
- Plan, phone: `c(back:9, pad5(c(find:8, chips*4:7, cards2*6)))`

### Files (File browser (page))

`template-screen-file-browser`

The tree of folders, the files of one folder, the facts of the chosen file.

- Good for: shared documents.
- Seen: 7 screens.
- Usual on a desktop (7 screens): frame tree as the menu 2 or top bar 2; arrangement main part and side column 2 or list and detail 2; view folders and files 5, names and values 2, table 2.
- Plan, desktop: `r(panel4(tree*12):18, pad(c(r(title, gap, find:30):10, rows4*9)):62, panel5(c(pic:36, setrows*4)):20)`
- Plan, phone: `c(back:9, pad5(c(find:8, g2(block*4):24, list*5)), tabbar*5:11)`

### People (Directory)

`template-screen-directory`

Faces with name, role and how to reach them; a search and groups.

- Good for: who does what here.
- Seen: 3 screens, 4 publishers.
- Usual on a phone (3 screens): frame top bar 2; arrangement one column 3; view lines that start with an object 3, lines under sticky heads 2.
- Plan, desktop: `r(side:17, pad(c(head:11, r(find:36, chips*3):9, g4(card3(c(face:46, ctext*2))*8))):83)`
- Plan, phone: `c(back:9, r(pad5(c(find:8, list*9)):93, letters:7))`

### Connected services (Integrations Page)

`template-screen-integrations`

Tiles of services with a switch or a button; what is connected comes first.

- Good for: linking a product to others.
- Seen: 4 screens, 6 publishers.
- Usual on a desktop (4 screens): frame icon rail 2 or two bars at the top 2; arrangement grid of equals 2 or filters on one line 2; view cards 2.
- Plan, desktop: `r(side:17, pad(c(head:11, r(find:36, chips*4):9, g3(card3(c(r(face:16, title):40, text*2))*9))):83)`
- Plan, phone: `c(back:9, pad5(c(find:8, setrows*8)))`

### Past orders (Order History)

`template-screen-order-history`

One card per order with its date, its state and its sum.

- Good for: buying again, sending back, proving.
- Seen: 1 screen, 5 publishers.
- Plan, phone: `c(back:9, pad5(c(tabs*3:7, card3(c(r(label, figure), logos*3)):17, card3(c(r(label, figure), logos*3)):17, card3(c(r(label, figure), logos*3)):17, card3(c(r(label, figure), logos*3)):17)))`
- Plan, desktop: `pad(c(head:10, card3(r(pic:12, text*3, figure:18, ghost:14)), card3(r(pic:12, text*3, figure:18, ghost:14)), card3(r(pic:12, text*3, figure:18, ghost:14))))`

### Notices (Notification)

`template-screen-notifications`

What happened since the last visit, by day, with the act on the line.

- Good for: coming back after some hours.
- Seen: 12 screens, 4 publishers.
- Usual on a phone (6 screens): frame no menu at all 2; arrangement one column 6 or tabs 2; view who did what 5, faces in a row 2, lines under sticky heads 2.
- Usual on a desktop (4 screens): frame no menu at all 2 or side menu 2; arrangement narrow centred column 2; view who did what 4, lines under sticky heads 2.
- Plan, phone: `c(back:9, pad5(c(tabs*3:7, panel2(label):6, list*4, panel2(label):6, list*4)), tabbar*5:11)`
- Plan, desktop: `r(gap:22, pad(c(head:10, tabs*3:8, list*8)):56, gap:22)`

### Log (Logs (page))

`template-screen-logs`

A time line of amounts on top, dense lines under it, the facts of one line at the side.

- Good for: finding one event among thousands.
- Seen: 3 screens.
- Plan, desktop: `r(side:14, pad(c(find:9, bars*28:16, panel3(code*11))):62, panel5(c(title:10, setrows*5)):24)`

### Page of raw data (Data management)

`template-screen-data-management`

The sheet takes the whole window; tools stand in one line on top.

- Good for: fixing many values at once.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `c(bar*3:8, r(label:12, chips*4):8, rows7*14)`

## Deal with one thing

### Record with a side column (Details)

`template-screen-record-detail`

The thing and its story in the wide part; facts and acts in the narrow part.

- Good for: a client, an order, a case.
- Seen: 32 screens, 16 publishers.
- Usual on a phone (18 screens): frame back arrow only 12; arrangement one column 15; view lines that start with an object 7.
- Usual on a desktop (12 screens): frame side menu 6 or trail of parents 5; arrangement main part and side column 9 or split screen 3; view names and values 5, one large chart 3, lines that start with an object 3.
- Plan, desktop: `r(side:17, pad(c(head:11, r(c(card(c(title:26, text*3)):40, card(line*3)):66, card(c(face:22, setrows*5)):34))):83)`
- Plan, phone: `c(back:9, pad5(c(r(face:22, text*2):14, r(btn, ghost):9, setrows*5, label:5, line*3)))`

### Record with tabs (Details page with tabs)

`template-screen-record-detail-tabs`

A head with the name, the state and the act; the parts of the record behind tabs.

- Good for: a record with 4 to 7 subjects.
- Seen: 12 screens, 4 publishers.
- Usual on a phone (5 screens): frame back arrow only 5; arrangement tabs 5 or one column 4; view mixed.
- Usual on a tablet (3 screens): frame mixed; arrangement tabs 3; view mixed.
- Usual on a desktop (4 screens): frame mixed; arrangement tabs 4 or main part and side column 2; view names and values 3, parts of one total 2.
- Plan, desktop: `r(side:17, pad(c(head:11, r(face:8, text*2:40, gap, btn:14):15, tabs*5:9, r(card(setrows*5):50, card(list*5):50))):83)`
- Plan, phone: `c(back:9, pad5(c(r(face:22, text*2):14, tabs*4:8, setrows*7)))`

### Record as one long page (Waterfall detail page template)

`template-screen-record-detail-long`

All parts stand one under another; an index at the side jumps to them.

- Good for: a file that is read and printed as a whole.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `r(side:14, pad(c(title:9, card(setrows*3):30, card(rows4*3):30, card(line*3))):68, pad5(tree*6):18)`

### Document with lines (Details transaction)

`template-screen-transaction-detail`

A head with who and when, then the lines of goods or hours, the sums at the foot.

- Good for: an order, an invoice, a claim.
- Seen: 3 screens, 3 publishers.
- Usual on a phone (3 screens): frame back arrow only 3 or fixed act at the foot 2; arrangement one column 3; view table 3.
- Plan, desktop: `r(side:17, pad(c(head:11, card(r(setrows*2, setrows*2, setrows*2)):26, rows6*7, r(gap:66, setrows*3):22)):83)`
- Plan, phone: `c(back:9, pad5(c(title:7, pairs*3:16, r(pic:18, text*2):12, r(pic:18, text*2):12, r(pic:18, text*2):12, gap, setrows*3:18, btn:9)))`

### Recipe or guide to follow (Recipe page)

`template-screen-recipe`

What is needed at one side, numbered steps at the other, large enough to read from afar.

- Good for: cooking, repair, a lab.
- Seen: 2 publishers.
- Plan, desktop: `pad(r(c(pic:40, ticks*6):36, c(lbig*1:12, vsteps*5):64))`
- Plan, phone: `c(pic:30, pad5(c(title:8, seg*2:8, ticks*5:26, vsteps*4)))`

### Product a person sets up (Product configurator)

`template-screen-product-configurator`

The product large and live; the choices in steps beside it; the price stays in view.

- Good for: a car, a kitchen, a shoe.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `r(z(plain, at[12 18 76 60](pic)):64, c(pad6(c(title:9, chips*3:9, label:5, chips*3:9, label:5, faces*5:10, gap)), panel5(r(figure:50, btn:50)):15):36)`
- Plan, phone: `c(back:8, pic:36, pad5(c(label:5, faces*5:10, label:5, chips*3:8, label:5, chips*3:8)), panel4(r(figure:40, btn:60)):13)`

### Profile (User Profile)

`template-screen-user-profile`

A picture, a name, a few counts, then what the person made or did.

- Good for: people, teams, sellers, shops.
- Seen: 3 screens, 9 publishers.
- Usual on a desktop (3 screens): frame top bar 2; arrangement narrow centred column 2; view names and values 2.
- Plan, phone: `c(back:9, pad5(c(pic:18, r(face:26, text*2, ghost:24):12, kpi*3:10, tabs*3:7, tiles3*9)), tabbar*5:11)`
- Plan, desktop: `r(gap:14, pad(c(pic:26, r(face:14, text*2:50, gap, btn:14):16, r(c(setrows*4):32, cards3*3:68))):72, gap:14)`

### Product (Product Detail)

`template-screen-product-detail`

Large pictures at one side; name, price, choices and the buy act at the other.

- Good for: deciding on one item.
- Seen: 6 screens, 17 publishers.
- Usual on a desktop (5 screens): frame top bar 3 or trail of parents 3; arrangement split screen 5 or one heavy side 3; view cards to choose from 3, names and values 3, wall of pictures 2.
- Plan, desktop: `pad(r(c(pic, tiles5*5:18):56, c(title:9, figure:12, text*2:10, chips*4:9, chips*3:9, btn:11, setrows*3):40))`
- Plan, phone: `c(pic:46, pad5(c(title:14, figure:16, chips*4:14, text*3)), panel4(r(figure:40, btn:60)):13)`

### Place (Listing detail)

`template-screen-listing-detail`

Photos on top, name and score, then map, hours and the act to book.

- Good for: a home, a restaurant, a hotel.
- Seen: 10 screens, 1 publisher.
- Usual on a phone (6 screens): frame back arrow only 2 or no menu at all 2; arrangement one column 6 or picture over a sheet 2; view names and values 3.
- Plan, desktop: `pad(c(title:8, r(pic:50, tiles2*4:50):44, r(c(text*3, setrows*3):62, card(c(figure:24, form*2, btn:20)):38)))`
- Plan, phone: `c(pic:36, pad5(c(title:12, r(label, label):7, text*3:16, map:34)), panel4(r(figure:44, btn:56)):13)`

### What others say (Reviews page)

`template-screen-reviews`

The score large with its bars, the subjects people name, then the reviews one by one.

- Good for: a last doubt before a booking or a purchase.
- Seen: 1 screen, 1 publisher.
- Plan, phone: `c(back:9, pad5(c(r(figure:34, hbars*5):20, chips*4:7, r(face:14, text*4):20, r(face:14, text*4):20, r(face:14, text*3))))`
- Plan, desktop: `pad(c(head:10, r(c(figure:22, hbars*5:40, btn:13, gap):30, c(chips*5:9, r(face:7, text*3), r(face:7, text*3), r(face:7, text*3)):70)))`

### Menu to order from (Restaurant menu)

`template-screen-restaurant-menu`

Kinds on a line that stays, dishes as lines with a small photo, the basket at the foot.

- Good for: food, drinks, services with a price.
- Seen: 1 screen, 3 publishers.
- Plan, phone: `c(pic:16, pad5(c(title:8, chips*4:8, r(text*3, pic:26):15, r(text*3, pic:26):15, r(text*3, pic:26):15, r(text*3, pic:26))), accent:8)`

### Ticket or pass (Boarding pass)

`template-screen-boarding-pass`

One card with the code large in the middle and the facts needed at the door.

- Good for: showing it to a person or a reader.
- Seen: 1 publisher.
- Plan, phone: `pad6(c(gap:6, card6(c(title:10, r(text*2, text*2):12, heat11*11:44, ctext*1:8, setrows*2)), gap:6))`

### Receipt (Receipt details)

`template-screen-receipt`

What was bought, the sums, how it was paid, and a way to share it.

- Good for: after paying, for the accounts.
- Seen: 3 publishers.
- Plan, phone: `pad6(c(face:12, cfigure:12, ctext*1:6, card5(c(setrows*5, figure:16)), ghost:9))`
- Plan, paper: `pad(c(r(title, text*3:40):14, gap:4, rows4*7:44, r(gap:56, setrows*3):22, text*2))`

### Follow something on its way (Order tracking)

`template-screen-order-tracking`

A map or a line of steps, the time of arrival large, who brings it.

- Good for: a parcel, a meal, a ride.
- Seen: 11 screens, 4 publishers.
- Usual on a phone (10 screens): frame no menu at all 6 or back arrow only 3; arrangement picture over a sheet 7 or one column 3; view route 5.
- Plan, phone: `z(route, at[0 48 100 52](sheet(c(grip:5, cfigure:18, steps*4:12, r(face:18, text*2, btn:22):20, list*2))))`
- Plan, desktop: `r(pad8(c(title:10, figure:14, vsteps*4, r(face:14, text*2):16)):40, route:60)`

### Trip by day (Itinerary design)

`template-screen-itinerary`

Days as heads, stops on a line under them, each with its time.

- Good for: a journey with several legs.
- Seen: 6 screens, 2 publishers.
- Usual on a phone (6 screens): frame bar of places at the foot 3; arrangement picture over a sheet 4 or one column 4; view cards as wide rows 4, list by day 3, map with pins 3.
- Plan, phone: `c(back:9, pad5(c(title:8, chips*4:7, line*4:30, pic:16, line*4)))`
- Plan, desktop: `r(pad(c(title:10, chips*5:8, line*6)):52, route:48)`

### Route to plan (Route planning)

`template-screen-route-planning`

Start, end and stops at one side, the line on the map, its minutes and distance, one act to go.

- Good for: before a drive, a walk, a ride, a race.
- Seen: 7 screens.
- Usual on a phone (4 screens): frame back arrow only 3; arrangement picture over a sheet 4; view route 4.
- Usual on a desktop (3 screens): frame mixed; arrangement controls beside the result 2 or panels over a canvas 2; view route 3.
- Plan, phone: `z(route, at[4 3 92 15](card4(c(field, field))), at[0 68 100 32](sheet(c(grip:6, r(figure, figure), btn:34))))`
- Plan, desktop: `r(pad5(c(title:8, form*2:24, line*4, r(figure, figure):12, btn:10)):32, route:68)`

### Settings (Settings Page)

`template-screen-settings`

Groups at the left, the choices of the open group at the right.

- Good for: changing how the product behaves.
- Seen: 10 screens, 26 publishers.
- Usual on a phone (5 screens): frame bar of places at the foot 3 or back arrow only 3; arrangement one column 3 or boxed groups 2; view lines that start with an object 5.
- Usual on a desktop (5 screens): frame no menu at all 2 or side menu with groups that fold 2; arrangement boxed groups 3 or narrow centred column 2; view names and values 2, plain lines 2.
- Plan, desktop: `r(side:16, pad4(tree*8):20, pad8(c(title:10, setrows*7)):64)`
- Plan, phone: `c(back:9, pad5(c(list*4, gap:3, list*4)))`

### Way out of a plan (Cancellation flow)

`template-screen-cancellation`

The reason, then one fitting offer, then what is lost and until when, then the end with a way back.

- Good for: leaving without a trap.
- Seen: 1 publisher.
- Plan, desktop: `pad10(c(steps*4:12, title:12, card(list*4):50, r(ghost:22, gap, btn:22):10, gap))`
- Plan, phone: `c(back:9, pad5(c(steps*4:8, title:9, list*4, btn:9, ghost:8)))`

### Article (Blog Post)

`template-screen-article`

A narrow column of text with a head, pictures and a progress mark.

- Good for: reading from start to end.
- Seen: 19 screens, 8 publishers.
- Usual on a phone (14 screens): frame back arrow only 7 or bar of places at the foot 4; arrangement one column 7 or narrow centred column 6; view mixed.
- Usual on a desktop (3 screens): frame no menu at all 2; arrangement main part and side column 2 or narrow centred column 2; view mixed.
- Plan, desktop: `r(gap:26, pad(c(lbig*2:16, label:5, pic:32, text*10)):48, gap:26)`
- Plan, phone: `c(back:9, pad5(c(lbig*2:12, label:5, pic:24, text*10)))`

### Notes of a meeting (Meeting notes)

`template-screen-meeting-notes`

Summary, decisions and to-dos as short parts, each line with the minute it was said; the film or sound on top.

- Good for: a talk that was recorded.
- Seen: 2 screens.
- Plan, desktop: `pad(r(c(film:34, title:9, text*3:16, ticks*4):62, panel5(c(tabs*2:9, text*14)):38))`
- Plan, phone: `c(back:9, pad5(c(film:20, tabs*3:7, title:7, text*3:13, label:5, ticks*5)))`

### Times of a stop (Timetable)

`template-screen-timetable`

The next departures large with the minutes left, then the full day.

- Good for: a stop, a ferry, a class, a doctor's hours.
- Seen: 3 screens.
- Usual on a phone (3 screens): frame no menu at all 2; arrangement picture over a sheet 3; view lines that start with an object 3.
- Plan, phone: `c(back:9, map:18, pad5(c(title:8, r(blue:22, label, figure:26):9, r(blue:22, label, figure:26):9, r(blue:22, label, figure:26):9, label:5, rows4*6)))`

### Documentation (Tutorial)

`template-screen-documentation`

All articles at the left, the text in the middle, the parts of the page at the right.

- Good for: looking up how something works.
- Seen: 2 screens, 12 publishers.
- Plan, desktop: `c(bar:8, r(pad5(tree*11):19, split:1, pad8(c(title:10, text*4, panel4(code*4):26, text*3)):60, split:1, pad5(tree*5):19))`
- Plan, phone: `c(bar:9, pad5(c(label:5, title:8, text*6, panel3(code*4):18, text*3)))`

### Help inside the app (Help screen)

`template-screen-help`

A search, the parts of help as groups of lines, and a way to reach a person.

- Good for: a person who is stuck in the middle of something.
- Seen: 2 screens, 1 publisher.
- Plan, phone: `c(back:9, pad5(c(title:8, find:9, card(c(title, text*2)):16, label:5, setrows*3:22, label:5, setrows*3)))`

### Player for sound (Music Player)

`template-screen-music-player`

The cover large, the name, the line of time, the round controls.

- Good for: listening, with the screen in the hand.
- Seen: 6 screens, 7 publishers.
- Usual on a phone (3 screens): frame back arrow only 3; arrangement mixed; view mixed.
- Plan, phone: `pad8(c(back:8, pic:48, title:8, label:5, slider:7, ctrls*3:14))`
- Plan, desktop: `r(side:16, pad(c(r(pic:30, c(gap, lbig*1, text*1, gap)):40, list*6)):84)`

### Film with its list (Video player)

`template-screen-video-player`

The film at the top or left, its words under it, what comes next at the side.

- Good for: watching and choosing the next one.
- Seen: 5 screens, 5 publishers.
- Plan, desktop: `pad(r(c(film:62, title:10, text*3):70, list*7:30))`
- Plan, phone: `c(film:32, pad5(c(title:8, r(face:14, label, ghost:22):9, list*5)))`

### One picture large (Photo viewer)

`template-screen-photo-viewer`

The picture on a dark ground, with its neighbours as a strip at the foot.

- Good for: looking at photos one by one.
- Seen: 2 screens.
- Plan, phone: `dark0(c(gap:10, pic, gap:12, tiles9*9:7, logos*4:9))`
- Plan, desktop: `dark4(c(gap:6, r(gap:10, pic, gap:10), tiles12*12:10))`

## Make and change

### Text editor (Editor)

`template-screen-text-editor`

The page in the middle, one line of tools, comments or an outline at the side.

- Good for: writing with others.
- Seen: 17 screens, 9 publishers.
- Usual on a phone (9 screens): frame back arrow only 8 or bar of acts at the foot 4; arrangement one column 4; view lines to tick 3.
- Usual on a tablet (5 screens): frame top bar 2; arrangement narrow centred column 2; view table 2.
- Usual on a desktop (3 screens): frame rail beside a menu 2; arrangement narrow centred column 2; view lines to tick 2, tree 2.
- Plan, desktop: `c(bar:8, logos*9:7, panel4(r(tree*6:16, card8(c(title:10, text*12)):62, c(gap:14, card3(text*2):18, card3(text*2):18, gap):20)))`
- Plan, phone: `c(back:9, pad5(c(title:8, text*10)), logos*5:6, keys:30)`

### New post or message (Create post)

`template-screen-create-post`

The field takes the screen; the keys under it; pictures to add in one line; send at the top.

- Good for: writing something short for others.
- Seen: 4 screens, 2 publishers.
- Usual on a phone (4 screens): frame back arrow only 2; arrangement one column 4; view mixed.
- Plan, phone: `c(gap:2, r(gap:6, label:20, gap, btn:24, gap:6):7, pad5(c(r(face:14, label):9, text*4)), logos*5:6, keys:31)`
- Plan, desktop: `z(r(side:17, pad(c(head:12, rows*9)):83), dim, at[26 12 48 70](sheet7(c(title:10, field:12, field:12, text*5, r(logos*4, btn:22):12))))`

### Free board (Whiteboard)

`template-screen-whiteboard`

An endless ground with notes, boxes and arrows, and the faces of who is here.

- Good for: thinking together.
- Seen: 2 screens, 4 publishers.
- Plan, desktop: `z(plain, at[12 18 16 22](tint), at[32 12 16 22](tint), at[34 46 16 22](blue), at[62 26 24 34](card(text*4)), at[34 88 32 9](card2(logos*6)), at[82 4 16 8](faces*3))`

### Design tool (Builder / editor)

`template-screen-design-tool`

Layers at the left, the canvas in the middle, the values of the chosen part at the right.

- Good for: drawing screens, pages, plans.
- Seen: 8 screens, 3 publishers.
- Usual on a desktop (8 screens): frame tools round a canvas 7 or bar of word menus 2; arrangement panels a person docks 5 or three panes 5; view tree 3, names and values 3, tables joined by their keys 2.
- Plan, desktop: `c(bar:7, r(panel4(tree*12):17, z(plain, at[16 14 40 70](card(c(pic:40, text))), at[62 20 24 50](card(list*3))):64, panel4(form*5):19))`

### Photo editor (Image editor)

`template-screen-image-editor`

The picture keeps most of the area; tools in one strip, the value on one slider.

- Good for: one change at a time, seen at once.
- Seen: 7 screens.
- Usual on a tablet (3 screens): frame tools round a canvas 2; arrangement centre stage 2; view mixed.
- Plan, phone: `c(back:8, pic:56, pad5(c(slider:22, tiles5*5, tabs*4:18)), gap:1)`
- Plan, desktop: `r(tiles1*6:9, dark8(pic):70, panel6(c(label:6, slider, slider, slider, slider, slider)):21)`

### Drawing (Drawing app)

`template-screen-drawing`

The sheet fills the screen; brushes and colours stand at the edges and go away while one draws.

- Good for: sketches, paintings, notes by hand.
- Seen: 4 screens.
- Usual on a phone (3 screens): frame tools round a canvas 3; arrangement picture over a sheet 2; view mixed.
- Plan, tablet: `z(plain, at[24 16 50 60](pic), at[2 14 8 70](card1(slider)), at[2 2 96 8](logos*8), at[78 14 20 56](card3(heat4*5)))`
- Plan, phone: `z(plain, at[10 18 80 54](pic), at[0 2 100 7](logos*5), at[14 88 72 8](card2(faces*6)))`

### Film editor (Video editor)

`template-screen-video-editor`

The preview on top, the tracks with their bars at the foot, the clips at the side.

- Good for: cutting and ordering in time.
- Seen: 2 screens, 1 publisher.
- Plan, desktop: `c(bar:7, r(panel4(tiles3*9):24, dark6(film):54, panel4(form*4):22):52, panel3(gantt*5))`
- Plan, phone: `c(back:8, film:44, pad4(c(ctrls*3:18, gantt*4)), logos*5:8)`

### Code editor (Ide)

`template-screen-code-editor`

Files at the left, the open file, and what the machine says at the foot.

- Good for: writing and running code.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `dark0(r(rail:5, panel4(tree*13):18, c(panel2(chips*3):8, card5(code*11), panel4(code*4):26):77))`

### Editor of linked steps (Workflow builder)

`template-screen-workflow-builder`

Boxes joined by lines on a canvas, the kinds of box at one side, the open box at the other.

- Good for: automations, data paths, talks.
- Seen: 9 screens, 3 publishers.
- Usual on a desktop (8 screens): frame icon rail 3 or rail beside a menu 2; arrangement panels over a canvas 5 or assistant beside the work 2; view flow of steps 7, plain lines 4.
- Plan, desktop: `c(bar:8, r(panel4(list*6):17, z(plain, graph):59, panel5(c(title:10, form*4)):24))`

### Form builder (Survey builder)

`template-screen-form-builder`

Kinds of field at one side, the form as people will see it, the rules of one field.

- Good for: making a form without code.
- Seen: 2 publishers.
- Plan, desktop: `c(bar:8, r(panel4(list*7):19, pad8(card8(form*4)):58, panel5(setrows*5):23))`

### Slides (Presentation editor)

`template-screen-presentation-editor`

Small slides in a strip, the open slide large, notes under it.

- Good for: a talk.
- Seen: 1 publisher.
- Plan, desktop: `c(bar:8, r(panel4(c(pic, pic, pic, pic, pic)):15, c(pad8(card8(c(lbig*2:40, text*3))):78, panel5(text*2)):85))`

### Place to try (Playground)

`template-screen-playground`

Inputs at one side, the live result at the other, a run act between them.

- Good for: a model, a call, a price.
- Seen: 6 screens, 1 publisher.
- Usual on a desktop (6 screens): frame top bar 2; arrangement controls beside the result 3 or panels over a canvas 2; view mixed.
- Plan, desktop: `c(bar:8, r(pad8(c(form*2:40, panel4(code*5), btn:12)):46, split:1, panel8(c(label:8, text*6)):53))`
- Plan, phone: `c(back:9, pad5(c(form*3:40, btn:9, panel4(text*5))))`

### Check of changes (Diff view)

`template-screen-diff-review`

Old at the left, new at the right, remarks on the line they are about.

- Good for: saying yes or no to a change.
- Seen: 1 publisher.
- Plan, desktop: `c(bar:8, r(panel4(tree*9):17, pad4(r(code*14, split:1, z(code*14, at[10 44 84 26](card3(text*2))))):83))`

### Marks on a document (Annotation)

`template-screen-annotation`

The page in the middle, marks on it, the list of marks at the side.

- Good for: checking plans, contracts, proofs.
- Seen: 2 screens.
- Plan, desktop: `r(panel4(c(pic, pic, pic, pic)):13, panel8(z(card8(text*14), at[20 40 46 8](tint), at[20 68 30 8](tint))):62, pad5(c(card3(text*2):20, card3(text*2):20, gap, btn:12)):25)`
- Plan, phone: `c(back:9, panel5(z(card6(text*14), at[14 66 50 10](tint))), panel4(btn):12)`

## Talk

### Talk with one or a few (Chat)

`template-screen-chat`

Bubbles in one column, the field to type at the foot.

- Good for: messages between people.
- Seen: 16 screens, 9 publishers.
- Usual on a phone (11 screens): frame back arrow only 11; arrangement one column 11; view bubbles 10.
- Usual on a tablet (3 screens): frame bar of places at the foot 2; arrangement list and detail 3; view lines that start with an object 3, bubbles 3.
- Plan, phone: `c(back:9, pad5(chat*6), pad4(composer):11)`
- Plan, desktop: `r(pad4(c(find:9, list*8)):28, split:1, pad8(c(title:9, chat*5, composer:14)):71)`

### Channels of a team (Team chat)

`template-screen-team-chat`

Channels and people at the left, the stream in the middle, one thread at the right.

- Good for: a team that talks all day.
- Seen: 3 screens.
- Plan, desktop: `r(rail:5, side:17, pad6(c(title:9, r(face:7, text*2):13, r(face:7, text*3):17, r(face:7, text*2):13, gap, composer:14)):52, panel5(c(title:9, text*4, gap, composer:14)):26)`

### Talk with an assistant (Ai chat layouts)

`template-screen-ai-chat`

Past talks at the left, one narrow column of question and answer, the field at the foot.

- Good for: asking, then asking further.
- Seen: 21 screens, 5 publishers.
- Usual on a phone (7 screens): frame back arrow only 5; arrangement one column 6; view bubbles 4.
- Usual on a desktop (13 screens): frame side menu 5; arrangement talk beside the work 7; view bubbles 9, lines that start with an object 5.
- Plan, desktop: `r(side:17, r(gap:16, pad(c(chat*2:30, text*6, gap, composer:15)):68, gap:16):83)`
- Plan, phone: `c(bar:9, pad5(c(chat*1:14, text*9)), pad4(composer):12)`

### First page of an assistant (Ask oracle search page template)

`template-screen-ai-chat-start`

One large field in the middle, a few ready questions under it.

- Good for: nobody knows yet what to ask.
- Seen: 5 screens, 2 publishers.
- Usual on a desktop (4 screens): frame no menu at all 2; arrangement one block in the middle 2; view mixed.
- Plan, desktop: `r(side:17, pad(c(gap:20, cbig*1:14, r(gap:14, card(c(text*1, composer)):72, gap:14):28, r(gap:22, chips*4, gap:10):10, gap)):83)`
- Plan, phone: `c(bar:9, pad5(c(gap:22, cbig*2:14, gap:6, list*3:24, gap)), pad4(composer):12)`

### Helpers at work (Agent board)

`template-screen-agent-board`

One line or card per running helper: what it does, how far, where it needs the person.

- Good for: several assistants that work alone.
- Seen: 2 screens, 1 publisher.
- Plan, desktop: `r(side:17, pad(c(head:11, seg*3:9, r(c(card3(c(title:26, meter, text*1)), card3(c(title:26, meter, text*1)), card3(c(title:26, meter, text*1))):40, card5(c(title:12, line*4, r(btn, ghost):14)):60))):83)`
- Plan, phone: `c(back:9, pad5(c(seg*2:8, card3(c(title:26, meter, text*1)):18, card3(c(title:26, meter, text*1)):18, card3(c(title:26, meter, text*1)):18, gap)))`

### Run of a helper (Run trace)

`template-screen-agent-run`

One line for each step with its sign, its count and its time; what waits for a yes stands apart as a card.

- Good for: checking how an answer was made.
- Seen: 1 screen, 1 publisher.
- Plan, desktop: `r(side:17, pad(c(head:11, r(c(list*7, card(r(text*2, cbtn:24)):22):62, card(pairs*5):38))):83)`
- Plan, phone: `c(back:9, pad5(c(list*6, card(c(text*2, btn:40)):26)))`

### Fields beside their source (Source map)

`template-screen-fields-and-source`

The document at one side with the used words marked; the fields taken from it at the other, each tied to its words.

- Good for: checking what a machine read.
- Seen: 1 publisher.
- Plan, desktop: `r(side:17, pad(c(head:11, r(card(text*9):50, card(fields*6):50))):83)`
- Plan, phone: `c(back:9, pad5(c(card(text*5):40, fields*4)))`

### Call (Voice call)

`template-screen-voice-call`

One face or name in the middle, round controls at the foot, red ends it.

- Good for: speaking with one person.
- Seen: 1 publisher.
- Plan, phone: `z(film, at[60 6 34 24](pic), at[12 84 76 12](ctrls*4))`

### Meeting (Video call layouts)

`template-screen-video-call`

Faces in a grid of equal tiles, one bar of controls, the talk at the side.

- Good for: three people or more.
- Seen: 2 screens.
- Plan, desktop: `dark4(c(r(tiles3*9:76, card4(c(title:9, chat*4, composer:15)):24), r(gap:34, ctrls*5, gap:34):14))`
- Plan, phone: `dark4(c(tiles2*6, ctrls*4:12))`

### Questions and answers (Forum)

`template-screen-forum`

Subjects as lines with counts; one subject opens as a post with its answers.

- Good for: public help, a community.
- Seen: 6 screens, 2 publishers.
- Usual on a desktop (4 screens): frame top bar over a side menu 2; arrangement one column 2; view lines that start with an object 2, lines under sticky heads 2.
- Plan, desktop: `r(gap:8, pad(c(head:10, tabs*4:8, r(figure:10, text*2):15, r(figure:10, text*2):15, r(figure:10, text*2):15, r(figure:10, text*2):15)):62, pad5(c(card(list*4):50, card(text*4))):24, gap:6)`

### Page of posts (Social feed)

`template-screen-social-feed`

A field to write on top, then posts of others in one column, the newest first, with faces of who has news.

- Good for: an app people open to see what is new.
- Seen: 4 screens.
- Usual on a tablet (3 screens): frame icon rail 3; arrangement narrow centred column 3; view stream of posts 3, faces in a row 2.
- Plan, phone: `c(back:9, pad5(c(faces*4:10, r(face:16, text*1):6, pic:30, r(face:16, text*1):6, pic)), tabbar*5:11)`
- Plan, desktop: `r(side:18, pad(c(composer:14, tabs*3:8, card(c(r(face:8, text*2):22, pic)), card(text*4):22)):50, panel5(c(label:7, list*6)):32)`

### Film by film (Short videos)

`template-screen-short-videos`

One film fills the screen, its few acts stand at the right edge; a swipe brings the next.

- Good for: short films, one after another.
- Seen: 4 screens.
- Usual on a phone (3 screens): frame mixed; arrangement picture from edge to edge 2; view one post per screen 2.
- Plan, phone: `z(film, at[82 40 14 42](c(face, face, face, face)), at[6 80 66 10](text*2), at[0 92 100 8](tabbar*5))`

### Headlines (News reader)

`template-screen-news`

Articles as lines or cards with source, title and a small picture, under heads by day or subject.

- Good for: reading from many sources.
- Seen: 10 screens.
- Usual on a phone (5 screens): frame back arrow only 2 or bar of places at the foot 2; arrangement one column 5; view lines that start with an object 3, stream of posts 2, lines under sticky heads 2.
- Usual on a tablet (3 screens): frame mixed; arrangement mixed; view lines that start with an object 2.
- Plan, phone: `c(back:9, pad5(c(title:8, tabs*3:7, r(text*3, pic:26):15, r(text*3, pic:26):15, r(text*3, pic:26):15, r(text*3, pic:26))), tabbar*5:11)`
- Plan, desktop: `r(side:16, pad4(list*8):30, split:1, pad8(c(lbig*2:16, pic:30, text)):53)`

## Give information

### Short form (Form)

`template-screen-form`

One column of 3 to 7 fields, the act under the last one.

- Good for: adding or changing one thing.
- Seen: 13 screens, 26 publishers.
- Usual on a phone (8 screens): frame back arrow only 4 or no menu at all 2; arrangement one column 6 or tabs 2; view lines to tick 2, lines that start with an object 2.
- Usual on a tablet (3 screens): frame back arrow only 2; arrangement mixed; view names and values 2.
- Plan, desktop: `r(side:17, r(gap:18, pad(c(title:10, form*4, r(gap, ghost:24, btn:24):12)):64, gap:18):83)`
- Plan, phone: `c(back:9, pad5(c(title:8, form*5, btn:10)))`

### Long form in parts (Advanced form)

`template-screen-long-form`

Each part has its title and reason at the left, its fields at the right; a save bar stays.

- Good for: 10 fields and more, filled in one go.
- Seen: 4 screens, 3 publishers.
- Usual on a desktop (3 screens): frame top bar 2; arrangement boxed groups 2; view mixed.
- Plan, desktop: `c(bar:8, pad(c(r(text*2:30, card(form*2)), r(text*2:30, card(form*2)))), panel4(r(label, gap, ghost:14, btn:14)):12)`
- Plan, phone: `c(back:9, pad5(c(label:5, form*3:32, label:5, form*3)), panel4(btn):12)`

### Parts to fill in any order (Complete multiple tasks)

`template-screen-task-hub`

A list of parts, each with its state; a part opens its own form; the last one sends all.

- Good for: an application of many pages, done over days.
- Seen: 5 publishers.
- Plan, desktop: `r(gap:18, pad(c(lbig*1:11, meter:6, label:5, setrows*3:30, label:5, setrows*3:30, gap, lbtn:10)):64, gap:18)`
- Plan, phone: `c(back:9, pad5(c(title:8, meter:5, label:5, setrows*3, label:5, setrows*3, btn:10)))`

### Form with its result beside it (Form with preview)

`template-screen-form-with-preview`

Fields at the left, the thing they make at the right, live.

- Good for: an invoice, a card, a page.
- Seen: 8 screens, 1 publisher.
- Usual on a desktop (7 screens): frame no menu at all 2 or side menu 2; arrangement controls beside the result 6 or main part and side column 3; view names and values 2, plain lines 2.
- Plan, desktop: `c(bar:8, r(pad(c(title:9, form*4, btn:11)):48, panel(card8(c(title:10, rows3*4:40, gap, figure:12))):52))`

### Steps with a list at the side (Wizard)

`template-screen-wizard-side`

All steps stand at the left; the open step fills the rest; back and next at the foot.

- Good for: 4 steps or more, done over some time.
- Seen: 1 screen, 12 publishers.
- Plan, desktop: `r(panel8(vsteps*5):26, pad10(c(title:10, text*1:6, form*3, r(ghost:20, gap, btn:20):12)):74)`
- Plan, phone: `c(back:9, pad5(c(meter:5, title:8, text*1:5, form*4, r(ghost:34, btn):10)))`

### Steps with a line on top (Stepper page)

`template-screen-wizard-top`

The steps as a line on top, one step under it.

- Good for: 3 or 4 short steps in one go.
- Seen: 1 screen, 9 publishers.
- Plan, desktop: `r(gap:14, pad(c(steps*4:13, title:10, form*3, r(ghost:20, gap, btn:20):12)):72, gap:14)`
- Plan, phone: `c(back:9, pad5(c(steps*4:8, title:8, form*4, btn:10)))`

### One question per screen (Question pages)

`template-screen-one-question`

One question, large; the answers as full-width boxes; a thin line of progress.

- Good for: people who give up on long forms.
- Seen: 6 screens, 6 publishers.
- Usual on a desktop (4 screens): frame no menu at all 3; arrangement main part and side column 2 or split screen 2; view names and values 2.
- Plan, phone: `pad6(c(meter:4, gap:4, lbig*2:16, card(label):10, card(label):10, card(label):10, card(label):10, gap, btn:10))`
- Plan, desktop: `r(gap:24, pad(c(meter:5, gap:6, cbig*2:24, card(label), card(label), card(label), btn:13)):52, gap:24)`

### Number on keys (Dialer)

`template-screen-amount-keypad`

The number is the screen; large keys under it; one act.

- Good for: sending a sum, calling, opening a lock.
- Seen: 8 screens, 1 publisher.
- Usual on a phone (7 screens): frame no menu at all 5 or back arrow only 2; arrangement one column 7; view names and values 2.
- Plan, phone: `pad6(c(back:8, r(face:20, label):9, cfigure:24, ctext*1:6, keypad:38, btn:10))`

### Day, then hour (Calendar booking)

`template-screen-booking`

Days in a grid or a strip, free hours as buttons, the act with the choice in words.

- Good for: booking a visit, a table, a room.
- Seen: 8 screens, 3 publishers.
- Usual on a phone (6 screens): frame back arrow only 3 or no menu at all 3; arrangement one column 5; view month 3.
- Plan, desktop: `r(gap:8, card8(r(c(face:18, title:10, text*3):26, split:1, c(title:9, month):44, split:1, c(label:8, ghost, ghost, btn, ghost, ghost):22)):84, gap:8)`
- Plan, phone: `c(back:9, pad5(c(title:8, month:40, chips*4:8, chips*4:8, gap, btn:10)))`

### Choice among priced options (Ride options)

`template-screen-priced-options`

Options of one kind as lines, the best one marked, the price at the right.

- Good for: a ride, a fare, a delivery.
- Seen: 12 screens.
- Usual on a phone (9 screens): frame no menu at all 4 or back arrow only 3; arrangement one column 6 or picture over a sheet 3; view lines that start with an object 8, cards to choose from 3.
- Plan, phone: `z(route, at[0 34 100 66](sheet(c(grip:4, title:9, card3(r(pic:24, text*2, figure:22)):22, r(pic:24, text*2, figure:22):18, r(pic:24, text*2, figure:22):18, gap, btn:13))))`

### Basket (Cart)

`template-screen-cart`

What was chosen with its number, the sum, and the act to pay.

- Good for: a last look before paying.
- Seen: 2 screens, 11 publishers.
- Plan, desktop: `pad(c(head:10, r(c(r(pic:14, text*2, figure:14), r(pic:14, text*2, figure:14), r(pic:14, text*2, figure:14)):64, card(c(title:14, setrows*3, btn:20)):36)))`
- Plan, phone: `c(back:9, pad5(c(r(pic:26, text*2):16, r(pic:26, text*2):16, r(pic:26, text*2):16, gap, setrows*3:22)), panel4(btn):12)`

### Lot with live bids (Auction platform page)

`template-screen-auction`

The thing at one side; the price of now, the time left, the own limit and the bids at the other.

- Good for: buying against others.
- Seen: 1 publisher.
- Plan, desktop: `r(side:17, pad(r(pic:56, c(title:10, cfigure:18, r(btn, gap:60):12, list*5):44)):83)`
- Plan, phone: `c(back:9, pad5(c(pic:34, figure:12, btn:9, list*4)))`

### Payment (Checkout)

`template-screen-checkout`

Who, where and how to pay at the left; what is bought and the sum at the right.

- Good for: giving money without doubt.
- Seen: 16 screens, 12 publishers.
- Usual on a desktop (16 screens): frame top bar 10 or no menu at all 5; arrangement main part and side column 15; view names and values 14, cards to choose from 6.
- Plan, desktop: `c(r(gap:4, label:16, gap):9, r(pad10(c(title:9, form*4, btn:12)):56, panel10(c(r(pic:18, text*2):20, r(pic:18, text*2):20, setrows*3, figure:14)):44))`
- Plan, phone: `c(back:9, pad5(c(panel3(r(label, figure)):10, form*5)), panel4(btn):12)`

### Last look before the act (Check answers)

`template-screen-check-answers`

The facts in a few lines, each with a way to change it; one act.

- Good for: before sending or paying.
- Seen: 11 screens, 4 publishers.
- Usual on a phone (8 screens): frame no menu at all 5 or back arrow only 3; arrangement one column 6; view names and values 6.
- Usual on a desktop (3 screens): frame top bar 2; arrangement narrow centred column 2; view names and values 3.
- Plan, phone: `c(back:9, pad5(c(title:8, cfigure:14, card(setrows*5), gap:6, btn:11)))`

### Upload (File upload forms)

`template-screen-upload`

A large field to drop files on, and the files under it with their progress.

- Good for: documents, pictures, data.
- Seen: 1 publisher.
- Plan, desktop: `r(side:17, pad(c(head:11, z(panel(gap), at[0 8 100 84](cloud)):46, list*3)):83)`
- Plan, phone: `c(back:9, pad5(c(title:8, panel(cloud):34, list*4, btn:10)))`

### Choice of many (Topic picker)

`template-screen-topic-picker`

Subjects as chips or tiles to press; the act says how many are still needed.

- Good for: a first run, a filter, interests.
- Seen: 3 screens, 1 publisher.
- Plan, phone: `pad6(c(meter:4, lbig*2:14, text*1:5, chips*3:8, chips*3:8, chips*3:8, chips*3:8, chips*3:8, gap, btn:10))`

### Filters on a screen of their own (Filter)

`template-screen-filters`

Groups of choices, and an act that says how many results remain.

- Good for: search on a phone.
- Seen: 1 screen, 2 publishers.
- Plan, phone: `c(back:9, pad5(c(label:5, chips*3:8, label:5, slider:8, label:5, setrows*4, label:5, chips*3:8)), panel4(r(ghost:34, btn)):12)`

## Come in, wait, fail, finish

### First picture (Splash screen)

`template-screen-splash`

The sign of the product on a plain ground, for a moment.

- Good for: while the app starts.
- Seen: 6 publishers.
- Plan, phone: `z(blue, at[36 42 28 14](card2(gap)))`

### Welcome (Welcome screen)

`template-screen-welcome`

One picture or film, one promise, one act to start and one to sign in.

- Good for: the first seconds with a product.
- Seen: 1 screen, 9 publishers.
- Plan, phone: `c(pic:54, pad6(c(cbig*2:30, ctext*2:18, btn:24, ghost:20)))`

### First pages to swipe (Walkthroughs)

`template-screen-walkthrough`

Three or four pages, each with a picture and one sentence; dots tell the place.

- Good for: showing what the product is for.
- Seen: 2 screens, 5 publishers.
- Plan, phone: `c(gap:6, pic:44, pad6(c(cbig*2:24, ctext*2:18, gap, dots*4:8, btn:20)))`

### Sign in, card in the middle (Login)

`template-screen-login`

One small card with one or two fields and the other ways in.

- Good for: people who come back.
- Seen: 5 screens, 25 publishers.
- Usual on a desktop (3 screens): frame no menu at all 3; arrangement one block in the middle 3; view mixed.
- Plan, desktop: `z(plain, at[34 14 32 72](card8(c(title:14, form*2, btn:16, ghost:16))))`
- Plan, phone: `pad6(c(gap:14, face:12, title:8, form*2:26, btn:10, ghost:10, gap))`

### Sign in beside a picture (Split-screen layout (login))

`template-screen-login-split`

The form at one side, a picture or a proof at the other.

- Good for: a product that also has to convince.
- Seen: 6 screens, 4 publishers.
- Usual on a desktop (6 screens): frame no menu at all 6; arrangement split screen 5 or one heavy side 2; view mixed.
- Plan, desktop: `r(pad10(c(gap, title:12, form*2:36, btn:13, gap)):46, pic:54)`

### New account (Sign Up)

`template-screen-signup`

As few fields as possible, other accounts as a short way, the rules in small words.

- Good for: a first visit that went well.
- Seen: 1 screen, 16 publishers.
- Plan, phone: `pad6(c(back:8, lbig*1:10, form*3:36, btn:10, ctext*1:5, ghost:10, ghost:10, gap))`
- Plan, desktop: `z(plain, at[32 8 36 84](card8(c(title:11, form*3, btn:13, r(ghost, ghost):13))))`

### Short code (Verification code)

`template-screen-verification-code`

Four to six boxes, and how to get a new code.

- Good for: proving a phone or an address.
- Seen: 2 publishers.
- Plan, phone: `pad6(c(back:8, lbig*1:10, text*2:9, r(card(gap), card(gap), card(gap), card(gap), card(gap)):11, ctext*1:6, gap, keypad:34))`

### Way back in (Forgot password)

`template-screen-forgot-password`

One field for the address, then a page that says what was sent.

- Good for: a lost password.
- Seen: 3 publishers.
- Plan, phone: `pad6(c(back:8, face:14, lbig*1:10, text*2:9, form*1:14, btn:10, gap))`

### Question for a right (Ask Permission)

`template-screen-permission`

Why the app needs it, before the phone asks.

- Good for: camera, place, notices.
- Seen: 1 screen, 3 publishers.
- Plan, phone: `pad6(c(gap:10, pic:34, cbig*2:14, ctext*2:9, gap, btn:10, ghost:9))`

### Plans inside the app (Paywall)

`template-screen-paywall`

What a plan gives as short lines, two or three plans, one act.

- Good for: when a person meets the limit.
- Seen: 5 publishers.
- Plan, phone: `c(pic:22, pad6(c(cbig*1:9, r(face:8, text*1):6, r(face:8, text*1):6, r(face:8, text*1):6, card(r(label, figure)):14, card(r(label, figure)):14, gap, btn:13)))`

### First steps to do (Onboarding)

`template-screen-onboarding`

A short list to tick with a line of progress, on the first page.

- Good for: the first days with a product.
- Seen: 3 screens, 14 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, card6(c(title:14, meter:8, setrows*4)):64, r(card(text*3), card(text*3), card(text*3)))):83)`
- Plan, phone: `c(back:9, pad5(c(title:8, meter:5, card(c(title:22, text*2, btn:26)):26, list*5)), tabbar*5:11)`

### Nothing yet (Empty state)

`template-screen-empty`

A small picture, one sentence, the one act that fills the page.

- Good for: the first visit to a list.
- Seen: 3 screens, 22 publishers.
- Usual on a desktop (3 screens): frame mixed; arrangement one block in the middle 3; view mixed.
- Plan, desktop: `r(side:17, pad(c(head:11, gap:14, cloud:30, ctext*2:12, cbtn:11, gap)):83)`
- Plan, phone: `c(back:9, pad5(c(gap:20, cloud:22, cbig*1:7, ctext*2:8, cbtn:9, gap)), tabbar*5:11)`

### Waiting (Loading)

`template-screen-loading`

Pale shapes of the coming page, or one sentence on what is happening.

- Good for: more than a second, less than a minute.
- Seen: 2 screens, 7 publishers.
- Plan, phone: `c(back:9, pad5(c(plain:8, plain:26, plain:6, plain:6, plain:12, plain:12, plain:12, gap)))`
- Plan, desktop: `r(side:17, pad(c(plain:9, r(plain, plain, plain, plain):18, r(plain:62, plain:38))):83)`

### Page that failed (404 page)

`template-screen-error`

What went wrong in plain words, and one way on.

- Good for: a wrong address, a broken service, no line.
- Seen: 1 screen, 16 publishers.
- Plan, desktop: `pad(c(gap:16, cbig*1:26, ctext*2:12, cbtn:12, gap))`
- Plan, phone: `pad6(c(gap:24, face:14, cbig*1:8, ctext*2:8, gap, btn:10))`

### Page that stops the person (Interruption pages)

`template-screen-interruption`

One fact that must be read before going on, and the two ways from there.

- Good for: a risk, a limit, a rule that applies now.
- Seen: 2 publishers.
- Plan, desktop: `z(blue, at[26 22 48 56](pad4(c(cbig*2:40, ctext*2:24, gap, cbtn:20))))`
- Plan, phone: `z(blue, pad6(c(gap:20, cbig*2:16, ctext*3:14, gap, btn:10, ghost:9)))`

### Done (Thank You Page)

`template-screen-success`

A sign that it worked, the facts in short, what comes next.

- Good for: after paying, sending, signing up.
- Seen: 4 screens, 10 publishers.
- Usual on a desktop (4 screens): frame top bar 2; arrangement mixed; view mixed.
- Plan, phone: `pad6(c(gap:14, face:18, cbig*1:9, ctext*2:8, card(setrows*3):24, gap, btn:10, ghost:9))`
- Plan, desktop: `r(gap:30, pad(c(gap:10, face:20, cbig*1:12, ctext*2:10, card(setrows*3):32, cbtn:12)):40, gap:30)`

### Invite others (Invite friends)

`template-screen-invite`

What both sides gain, the own link or code large, ways to send it, who has come already.

- Good for: growth through people who are content.
- Seen: 1 screen, 1 publisher.
- Plan, phone: `c(back:9, pic:26, pad5(c(cbig*1:9, ctext*2:8, r(field:68, ghost):10, r(face, face, face, face):12, label:5, list*3)))`

## Do it now

### One thing that runs (Timer)

`template-screen-timer`

The time or count fills the screen; start, stop and end are the only acts.

- Good for: focus, training, cooking, rest.
- Seen: 3 screens, 1 publisher.
- Plan, phone: `pad6(c(gap:12, ring:46, ctext*1:6, gap, ctrls*3:14, gap:6))`

### Guidance (Turn-by-turn)

`template-screen-turn-by-turn`

The next turn on top, the road in the middle, time of arrival at the foot.

- Good for: eyes on the road.
- Seen: 10 screens.
- Usual on a phone (7 screens): frame no menu at all 7; arrangement panels over a canvas 6; view route 3.
- Plan, phone: `z(route, at[4 4 92 16](dark5(r(face:18, text*2))), at[0 88 100 12](panel4(r(figure, gap, accent:20))))`

### Panel of controls (Control panel)

`template-screen-control-panel`

Each thing of a place or machine as a block with its state and its switch or slider.

- Good for: a home, a studio, a machine.
- Seen: 2 screens, 1 publisher.
- Plan, phone: `c(back:9, pad5(c(title:8, chips*3:7, g2(card3(c(face:30, label, meter))*6))), tabbar*5:11)`
- Plan, desktop: `r(side:17, pad(c(head:11, g4(card4(c(face:26, label, slider))*8))):83)`

### Thing to turn (3d viewer)

`template-screen-3d-viewer`

One solid thing or scene on a calm stage, with a few controls at the edge.

- Good for: a product, a model, a place that people turn and look at.
- Seen: 3 screens, 1 publisher.
- Usual on a desktop (3 screens): frame no menu at all 3; arrangement centre stage 2 or one heavy side 2; view mixed.
- Plan, desktop: `z(tint, at[30 14 40 66](ring), at[34 86 32 9](card2(logos*4)), at[4 8 24 20](lbig*2))`
- Plan, phone: `z(tint, at[10 22 80 44](ring), at[8 6 84 10](lbig*1), at[14 86 72 8](card2(logos*4)))`

### Camera (Camera ui)

`template-screen-camera`

The live picture, the kinds of shot, one large round button.

- Good for: taking a picture or a film.
- Seen: 1 screen, 4 publishers.
- Plan, phone: `z(film, at[0 78 100 22](dark4(c(ctext*1:20, ctrls*3))))`

### Scanner (Camera scanner)

`template-screen-scanner`

The live picture with a frame on it and one sentence.

- Good for: a code, a card, a paper.
- Seen: 1 screen, 2 publishers.
- Plan, phone: `z(film, at[18 30 64 32](card2(gap)), at[14 68 72 8](ctext*1), at[40 86 20 9](ctrls*1))`

### Things placed in the room (Augmented reality)

`template-screen-augmented-reality`

The live picture with a drawn thing on the floor, and its few controls.

- Good for: does it fit, how do I get there.
- Seen: 1 publisher.
- Plan, phone: `z(film, at[30 48 40 26](card2(gap)), at[8 86 84 10](card2(tiles5*5)))`

### Game (Gameplay)

`template-screen-gameplay`

The world fills the screen; values at the corners, controls under the thumbs.

- Good for: play.
- Seen: 2 publishers.
- Plan, game: `z(pic, at[3 5 24 8](meter), at[76 5 21 10](figure), at[4 62 16 30](dial), at[80 66 16 26](ctrls*2))`

### Start of a game (Game start screen)

`template-screen-game-start`

The world behind, the name, a short list of ways to play.

- Good for: before and between games.
- Seen: 2 publishers.
- Plan, game: `z(pic, at[7 14 46 18](big), at[7 44 28 46](c(accent, card2(label), card2(label), card2(label))))`

### Room before a game (Lobby)

`template-screen-game-lobby`

The players as a row of figures or names, what is chosen, and a ready act.

- Good for: games with others.
- Seen: 1 publisher.
- Plan, game: `z(pic, at[6 14 88 46](r(card2(face), card2(face), card2(face), card2(face))), at[6 70 40 20](card3(setrows*1)), at[66 74 28 15](btn))`

### Things and figure (Inventory)

`template-screen-game-inventory`

The figure in the middle, its slots beside it, the bag as a grid.

- Good for: choosing what to wear and carry.
- Seen: 1 publisher.
- Plan, game: `z(pic, at[4 10 44 80](card3(heat8*6)), at[52 10 22 80](face), at[78 10 18 80](card3(c(title:16, meter, meter, meter, text*2))))`

### Tree of abilities (Skill tree)

`template-screen-game-skill-tree`

Signs joined by lines; the open ones are light, the next ones wait.

- Good for: growing a figure or learning a subject.
- Seen: 1 publisher.
- Plan, game: `dark4(pad4(r(graph:72, card3(c(title:18, text*3, btn:20)):28)))`

### Talk in a game (Dialogue)

`template-screen-game-dialogue`

Who speaks at one side, the words in a box at the foot, the answers as lines.

- Good for: telling a story.
- Seen: 1 publisher.
- Plan, game: `z(pic, at[6 14 26 60](face), at[4 66 92 30](card4(r(text*3:60, c(label, label, label):40))))`

### One exercise (Lesson)

`template-screen-lesson`

A question on top, the parts to choose or move, the check act at the foot.

- Good for: learning in small steps.
- Seen: 1 publisher.
- Plan, phone: `pad6(c(meter:4, lbig*1:10, r(pic:34, text*2):20, g2(card(label)*4):34, gap, btn:11))`

### Story (Stories)

`template-screen-story`

One picture or film over the screen, thin lines of time on top.

- Good for: news of people and brands, gone after a day.
- Seen: 1 screen, 3 publishers.
- Plan, phone: `z(film, at[4 3 92 2](r(dark0(gap), plain, plain, plain)), at[5 7 60 7](r(face:20, label)), at[5 89 76 8](field))`

## Find

### Search with results (Search)

`template-screen-search-results`

The field stays on top; results as lines with the found words; filters at the side.

- Good for: looking for one thing by name.
- Seen: 14 screens, 17 publishers.
- Usual on a phone (6 screens): frame back arrow only 5; arrangement one column 5 or filters on one line 2; view lines that start with an object 6.
- Usual on a desktop (7 screens): frame everything by typing 4 or top bar 3; arrangement one column 3 or narrow centred column 2; view lines that start with an object 4, lines under sticky heads 3, cards 2.
- Plan, desktop: `pad(c(find:10, tabs*4:8, r(setrows*5:22, list*7:78)))`
- Plan, phone: `c(back:9, pad5(c(find:8, chips*4:7, list*8)))`

### Search as the whole start (Hero search page template)

`template-screen-search-home`

One large field, then what was looked for before.

- Good for: a set so large that nobody browses it.
- Seen: 6 screens, 2 publishers.
- Usual on a desktop (3 screens): frame top bar 3; arrangement bands over the full width 2; view cards 2.
- Plan, desktop: `pad(c(gap:22, cbig*1:13, r(gap:18, find:64, gap:18):15, r(gap:18, list*3:64, gap:18):34, gap))`
- Plan, phone: `c(back:9, pad5(c(title:8, find:9, label:5, list*6)), tabbar*5:11)`

### Page to look around (Browse)

`template-screen-browse`

Fields to begin with, then shelves and tiles by subject.

- Good for: no clear aim yet.
- Seen: 32 screens, 3 publishers.
- Usual on a phone (18 screens): frame bar of places at the foot 9; arrangement shelves 12 or filters on one line 6; view cards 13, carousel 12.
- Usual on a tablet (10 screens): frame top bar 6 or bar of places at the foot 4; arrangement shelves 8 or filters on one line 3; view cards 9, carousel 7.
- Usual on a desktop (4 screens): frame top bar 3; arrangement mixed; view cards 4.
- Plan, phone: `c(back:9, pad5(c(find:8, chips*4:7, pic:20, label:5, peek*2:22, label:5, peek*2)), tabbar*5:11)`
- Plan, desktop: `r(side:15, pad(c(find:9, r(pic:60, pic:40):34, label:5, peek*5)):85)`

### Results as cards (Product List)

`template-screen-results-grid`

Items as cards in columns; the filters stand at the left or on one line on top, with the count.

- Good for: a shop, homes, jobs.
- Seen: 10 screens, 8 publishers.
- Usual on a phone (3 screens): frame back arrow only 2; arrangement filters on one line 2 or one column 2; view mixed.
- Usual on a desktop (7 screens): frame top bar 4 or two bars at the top 2; arrangement grid of equals 7 or filters on one line 4; view cards 7.
- Plan, desktop: `c(bar*4:8, pad(r(setrows*8:20, c(r(label, gap, chips*1:14):8, cards4*8):80)))`
- Plan, phone: `c(bar:8, pad5(c(title:7, chips*4:7, cards2*6)))`

### Results beside their map (Map search results)

`template-screen-results-map`

Cards at one side, the map with a mark and price for each at the other; moving the map changes the cards.

- Good for: homes, hotels, restaurants: where matters as much as what.
- Seen: 3 screens.
- Plan, desktop: `c(bar:8, r(pad5(c(chips*5:8, cards2*6)):50, map*4:50))`
- Plan, phone: `z(map*4, at[5 4 90 8](find), at[0 46 100 54](sheet(c(grip:4, r(pic:36, text*3), r(pic:36, text*3), r(pic:36, text*3)))))`
