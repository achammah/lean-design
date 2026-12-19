# The view of a set

How many things of one kind are drawn together.

How to read a plan line: `README.md` beside this file.

## Lines

### Plain lines (List)

`organism-list-plain`

One line of words for each item, nothing else.

- Good for: short names that a person knows.
- Seen: 42 screens, 19 publishers.
- Plan, phone: `pad5(c(title:8, r(gap:2, text*16)))`
- Plan, desktop: `pad(c(title:10, r(text*14:50, gap)))`

### Lines that start with an object (Lists)

`organism-list-leading-visual`

A picture or sign, a name with a second line, and one value at the right end.

- Good for: most lists on a phone and most side lists.
- Seen: 209 screens, 19 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, list*9)))`
- Plan, desktop: `r(side:17, pad(c(head:11, list*8)):83)`

### Lines under sticky heads (Grouped list)

`organism-list-sticky-sections`

Lines stand in groups; the head of the group stays at the top while its lines pass.

- Good for: a set that splits by day, letter, state or owner.
- Seen: 71 screens, 3 publishers.
- Plan, phone: `c(back:9, pad5(c(panel2(label):7, list*3, panel2(label):7, list*4)))`

### Lines with a letter index (Alphabetical index)

`organism-list-letter-index`

The alphabet stands at the edge; a touch jumps to the letter.

- Good for: people, cities, artists: long sets known by name.
- Seen: 3 screens, 3 publishers.
- Plan, phone: `c(back:9, r(pad5(c(panel2(label):7, list*4, panel2(label):7, list*4)):92, letters*16:8))`

### Lines to tick (Checklist)

`organism-list-checklist`

An empty box or circle starts each line; a done line goes pale or away.

- Good for: tasks, shopping, steps before a launch.
- Seen: 63 screens, 8 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, ticks*9)))`

### Lines with acts behind (Swipe actions)

`organism-list-swipe-actions`

A swipe on a line shows its acts as a block at the edge.

- Good for: the same 1 or 2 acts on many lines of a phone.
- Seen: 3 screens, 3 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, list*3, r(list*1:72, accent:28):10, list*4)))`

### Log lines (Log)

`organism-list-log`

Dense lines of one height: time, source, text; the newest comes in at one end.

- Good for: machines, audits, support cases.
- Seen: 4 screens, 2 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, r(find:50, chips*3):9, panel3(code*14))):83)`

### Numbered lines of code (Code block)

`molecule-code-block-numbered-lines`

Lines with their numbers; added and removed ones carry a ground; a title and a copy act on top.

- Good for: a change to read, a piece to copy.
- Seen: 3 screens, 1 publisher.
- Plan, desktop: `pad10(card(c(r(label:30, gap, btn:10):10, code)))`

## Tables

### Table (Table view)

`organism-table-plain`

Names at the left, one column for each fact, heads on top.

- Good for: comparing many records on the same facts.
- Seen: 94 screens, 38 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, chips*4:9, rows5*9)):83)`
- Plan, phone: `c(back:9, pad5(c(title:8, rows2*10)))`

### Table with fixed columns (Fixed columns)

`organism-table-fixed-columns`

The name column and the head stay; the other columns move sideways under them.

- Good for: more facts than the width can hold.
- Seen: 3 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, r(panel2(list*8):28, rows5*9))):83)`
- Plan, phone: `c(back:9, r(pad4(list*9):46, split:1, rows3*10:53))`

### Table with groups and sums (Grouped table)

`organism-table-grouped-sums`

Lines are gathered under group lines that carry the count and the sum.

- Good for: money, hours or stock by team, month or state.
- Seen: 6 screens.
- Plan, desktop: `r(side:17, pad(c(head:11, panel2(r(label, gap, figure:14)):10, rows4*3, panel2(r(label, gap, figure:14)):10, rows4*4)):83)`

### Table with nested lines (Outline views)

`organism-table-nested-rows`

A line opens to show the lines it contains, moved in by one step.

- Good for: parts of parts: accounts, tasks, parts lists.
- Seen: 5 screens, 4 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, r(tree*12:34, rows3*11))):83)`

### Table whose line opens (Expandable row)

`organism-table-expandable-rows`

A press opens a band of details under the line, with its own acts.

- Good for: a quick look without leaving the table.
- Seen: 2 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, rows5*3:34, panel4(r(chart:40, text, text)):30, rows5*3)):83)`

### Sheet of cells (Grid)

`organism-table-spreadsheet`

Every cell can be typed in; columns have letters or names, rows have numbers.

- Good for: people who type or paste many values.
- Seen: 2 screens, 21 publishers.
- Plan, desktop: `c(bar:8, r(gap:1, label:20, gap):7, rows6*14)`

### Cross table (Pivot)

`organism-table-pivot`

One fact gives the rows, another the columns; each cell holds the sum of both.

- Good for: a total by two facts, such as region and month.
- Seen: 2 publishers.
- Plan, desktop: `r(side:15, pad(c(head:11, r(panel2(text*8):22, rows6*8))):66, panel4(form*4):19)`

### Matrix of ticks (Comparison Table)

`organism-table-matrix`

Things down, features across, a mark where they meet.

- Good for: plans, rights and roles, skills.
- Seen: 7 publishers.
- Plan, desktop: `pad(c(head:11, marks4*9))`

### Names and values (Description list)

`molecule-description-list-name-value`

Two columns: the name of the fact in grey, its value in ink.

- Good for: the facts of one thing.
- Seen: 85 screens, 9 publishers.
- Plan, desktop: `pad(c(head:11, pairs*8))`
- Plan, phone: `c(back:9, pad5(c(title:8, pairs*10)))`

## Cards and pictures

### Cards (Gallery)

`organism-card-grid-plain`

Each item is a box with a picture or sign, a name and one or two facts.

- Good for: items a person picks by look and one fact.
- Seen: 134 screens, 44 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, cards4*8)):83)`
- Plan, phone: `c(back:9, pad5(c(title:8, cards2*6)))`

### Cards as wide rows (Media Objects)

`organism-card-grid-wide-rows`

Picture at the left, words in the middle, price or act at the right.

- Good for: homes, trips, jobs: each item has 4 to 6 facts.
- Seen: 23 screens, 6 publishers.
- Plan, desktop: `pad(c(head:11, card3(r(pic:24, text*4, c(figure, btn):16)), card3(r(pic:24, text*4, c(figure, btn):16)), card3(r(pic:24, text*4, c(figure, btn):16))))`
- Plan, phone: `pad5(c(title:8, r(pic:34, text*3), r(pic:34, text*3), r(pic:34, text*3), r(pic:34, text*3)))`

### Wall of pictures (Tile)

`organism-gallery-thumbnails`

Pictures of one size, edge to edge or with a thin gap, no words.

- Good for: photos, posters, covers, designs.
- Seen: 24 screens, 6 publishers.
- Plan, phone: `c(back:9, tiles3*18)`
- Plan, desktop: `pad4(tiles6*24)`

### Pictures in a pattern (Quilted image list)

`organism-gallery-mosaic`

Large and small pictures lock together in a pattern that repeats.

- Good for: a set where some pictures deserve more room.
- Seen: 9 screens, 1 publisher.
- Plan, desktop: `pad4(r(pic:50, c(pic, pic):25, c(pic, pic):25))`
- Plan, phone: `c(back:9, pad4(c(r(pic:66, c(pic, pic):34):34, tiles3*3:17, r(c(pic, pic):34, pic:66):34)))`

### Versions side by side (Variations)

`organism-card-grid-versions`

Two or four versions of one result in a small grid, each with its own acts.

- Good for: choosing among drafts, pictures, titles.
- Seen: 1 screen, 1 publisher.
- Plan, desktop: `r(side:17, pad(c(gap:4, g2(card3(c(pic, label:12))*4), composer:15)):83)`
- Plan, phone: `c(back:9, pad5(c(text*2:10, g2(pic*4):44, r(ghost, ghost, ghost):9, gap)), pad4(composer):12)`

### Two states under one divider (Before and after)

`molecule-media-before-after`

Two pictures lie on each other; the hand moves the line between them.

- Good for: before and after, old and new.
- Seen: 2 screens, 2 publishers.
- Plan, desktop: `pad(z(pic, at[50 0 50 100](panel(gap)), at[49.4 0 1.2 100](accent), at[46 42 8 16](fab)))`
- Plan, phone: `c(back:9, pad5(c(title:9, z(pic, at[50 0 50 100](panel(gap)), at[49 0 2 100](accent), at[42 44 16 12](fab)):60, text*2)))`

### One thing moved through time (Timeline scrubber)

`molecule-media-scrub`

The thing stands large; a ruler under it has one mark for each date; the hand draws it along.

- Good for: growth, versions, years of work.
- Seen: 1 publisher.
- Plan, desktop: `pad10(c(pic:74, gap:7, ruler:7, gap:5, r(gap:34, btn:18, gap):9))`
- Plan, phone: `c(back:9, pad5(c(gap:4, pic:62, gap:5, ruler*16:6, gap:4, r(gap:20, btn:44, gap):9, gap)))`

### Shelf of spines (Bookshelf)

`organism-gallery-shelf`

Thin upright backs stand side by side; one comes out, turns and opens.

- Good for: books, records, magazines.
- Seen: 1 publisher.
- Plan, desktop: `pad(c(gap:12, r(backs*9:44, gap:2, pic:22, gap:2, backs*6:30):70, gap))`

### Panels that widen (Expanding cards)

`organism-gallery-expanding-panels`

Tall panels side by side; the one under the hand takes the room and shows its picture.

- Good for: four to six places, services, people.
- Seen: 1 publisher.
- Plan, desktop: `pad(r(panel(gap):12, gap:1, pic:58, gap:1, panel(gap):12, gap:1, panel(gap):12))`
- Plan, phone: `c(back:9, pad5(c(panel(gap):12, pic:46, panel(gap):12, panel(gap):12)))`

### Picture with points (Products bundle hotspot)

`molecule-media-hotspots`

Points on a picture; a press on one shows what the thing is.

- Good for: a room to buy, a machine to explain.
- Seen: 2 screens, 2 publishers.
- Plan, desktop: `z(pic, at[24 40 4 6](accent), at[52 62 4 6](accent), at[68 30 4 6](accent), at[56 34 26 30](card3(c(title:24, text*2, btn:28))))`
- Plan, phone: `z(pic, at[30 36 8 4](accent), at[62 54 8 4](accent), at[8 70 84 22](card4(r(pic:30, text*3))))`

### Things strewn on open ground (Scattered)

`organism-gallery-scattered`

Cut-out things lie at free places and sizes on one ground that the hand can move.

- Good for: a small set that should be discovered, a brand with a playful tone.
- Seen: 3 screens, 1 publisher.
- Plan, desktop: `z(plain, at[6 10 16 30](pic), at[30 22 12 22](pic), at[48 6 20 34](pic), at[76 18 14 26](pic), at[14 54 18 32](pic), at[40 52 14 28](pic), at[62 56 22 34](pic))`
- Plan, phone: `z(plain, at[6 8 40 18](pic), at[54 16 36 14](pic), at[18 34 50 20](pic), at[60 50 34 16](pic), at[8 60 38 18](pic), at[50 74 42 18](pic))`

### Words by weight (Tag cloud)

`organism-chart-word-cloud`

Words in one area, larger for more.

- Good for: a first look at what people talk about.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `pad10(c(r(gap:14, big:30, label:12, big:20, gap:8), r(label:14, big:40, big:24, label:10), r(gap:10, big:22, label:14, big:34, gap:6)))`

### Carousel (Card carousel)

`organism-carousel-plain`

One row moves sideways; the cut item at the edge shows that there is more.

- Good for: a short set beside other blocks.
- Seen: 40 screens, 15 publishers.
- Plan, phone: `pad5(c(title:8, peek*1:50, dots*4:5, text*4))`
- Plan, one band of a page: `pad8(c(title:18, peek*4))`

### Pile of cards (Card stack)

`organism-carousel-stack`

One card lies on top; a move to the left or right decides and shows the next.

- Good for: quick yes or no on many items.
- Seen: 1 publisher.
- Plan, phone: `z(at[14 14 72 58](card(gap)), at[10 17 80 58](card(gap)), at[6 20 88 58](card3(c(pic:74, text*2))), at[20 83 60 12](ctrls*3))`

### One large cover (Coverflow)

`molecule-media-cover`

One item in front, its neighbours cut at the sides.

- Good for: a chosen few: films, cards, wallets.
- Seen: 7 screens, 1 publisher.
- Plan, phone: `c(back:9, pad4(c(r(pic:8, pic, pic:8):56, cbig*1:8, ctext*2:10, gap, btn:11)))`

### Folders and files (File browser)

`organism-list-files`

Folders and files as tiles or lines, with a tree of folders at the side.

- Good for: documents that live in folders.
- Seen: 7 screens, 2 publishers.
- Plan, desktop: `r(panel4(tree*12):22, pad(c(r(label, gap, find:30):9, cards5*10)):78)`
- Plan, phone: `c(back:9, pad5(c(find:8, cards2*6)))`

### Faces in a row (Avatar group)

`molecule-user-avatar-group`

Round pictures in one line; a ring or dot shows who is new or here.

- Good for: stories, team members, who is online.
- Seen: 17 screens.
- Plan, one band of a page: `pad10(faces*9)`
- Plan, phone: `pad5(c(faces*4:12, title:8, list*7))`

## Lanes and stages

### Board of columns (Kanban)

`organism-kanban-columns`

One column per state; a card moves from column to column.

- Good for: work that passes through 3 to 6 states.
- Seen: 20 screens, 17 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, board*5)):83)`
- Plan, phone: `c(back:9, pad5(c(tabs*3:8, card3(text*2), card3(text*2), card3(text*2), card3(text*2))))`

### Board with rows (Swimlanes)

`organism-kanban-swimlanes`

Columns are states, rows are owners or projects.

- Good for: a board that several teams share.
- Seen: 2 publishers.
- Plan, desktop: `pad(c(head:10, label:5, board*4:42, label:5, board*4))`

### One box per owner (Box)

`organism-kanban-owner-boxes`

Each person has a box with their items; an item is dragged to another box.

- Good for: sharing work between people.
- Seen: 1 publisher.
- Plan, desktop: `pad(g3(card4(c(r(face:14, label):22, list*2))*6))`

### Funnel (Funnel chart)

`organism-chart-funnel`

Stages of falling width, with the share that goes on.

- Good for: sales, sign-ups, hiring: where people are lost.
- Seen: 4 screens, 1 publisher.
- Plan, desktop: `pad(c(head:12, hbars*5))`

### Flow of steps (Process flow)

`organism-diagram-flow`

Boxes in order joined by lines; the state of each box is marked.

- Good for: a document or order that passes many hands.
- Seen: 16 screens, 6 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, graph)):83)`

### Process in lanes (Swimlane)

`organism-diagram-swimlanes`

One lane across for each owner, the steps run from left to right, a step moves down when the owner changes.

- Good for: work that goes from hand to hand.
- Seen: 1 publisher.
- Plan, desktop: `pad(c(r(gap:14, label:20, gap:7, label:20, gap:7, label:20, gap):8, r(label:12, card(gap):20, arrow:7, card(gap):20, gap):25, gap:4, r(label:12, gap:27, card(gap):20, arrow:7, card(gap):20, gap):25, gap:4, r(label:12, gap:54, card(gap):20, gap):25, gap))`

### States with their ways (State diagram)

`organism-diagram-state-machine`

The usual states on one line; the ways back and the stops as curves and boxes beside it.

- Good for: an order, a ticket, a machine.
- Seen: 1 publisher.
- Plan, desktop: `pad(c(gap:26, r(card(gap):18, arrow:9, card(gap):18, arrow:9, accent:18, arrow:9, card(gap):18):18, gap:14, r(gap:27, card(gap):18, arrowl:9, gap:0.1, card(gap):18, gap):18, gap))`

### Messages between parties (Sequence diagram)

`organism-diagram-sequence`

The parties stand on top; time runs down; each arrow goes from one to another.

- Good for: what is sent, in which order.
- Seen: 1 publisher.
- Plan, desktop: `pad(z(c(gap:15, life*4), c(r(gap:3.5, card(gap):18, gap:7, card(gap):18, gap:7, card(gap):18, gap:7, card(gap):18, gap:3.5):15, gap:9, r(gap:13, arrow:24, gap):5, gap:8, r(gap:38, arrow:24, gap):5, gap:8, r(gap:63, arrow:24, gap):5, gap:8, r(gap:38, arrowl:24, gap):5, gap:8, r(gap:13, arrowl:24, gap):5, gap)))`

### Streams (Sankey)

`organism-chart-sankey`

Bands run from sources at the left to targets at the right; width is the amount.

- Good for: where money, energy or people go.
- Seen: 1 screen, 3 publishers.
- Plan, desktop: `pad(c(head:12, sankey))`

## Time

### Month (Calendar)

`organism-calendar-month`

Seven columns of days; events are short bars on their days.

- Good for: a view of a month of few events.
- Seen: 17 screens, 24 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, month)):83)`
- Plan, phone: `c(back:9, pad5(c(month:46, list*4)))`

### Week by hours (Week)

`organism-calendar-week`

Days across, hours down; an event is as tall as it is long.

- Good for: meetings and visits with a start and an end.
- Seen: 6 screens, 4 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, week5)):83)`
- Plan, phone: `c(back:9, pad4(week3))`

### Day by hours (Day)

`organism-calendar-day`

One column of hours, with a line for now.

- Good for: one person's day.
- Seen: 4 screens, 2 publishers.
- Plan, phone: `c(back:9, pad5(c(chips*4:8, day)))`
- Plan, desktop: `r(side:17, pad(day3):60, panel5(c(title:10, list*5)):23)`

### List by day (Agenda)

`organism-calendar-agenda`

The date starts a group; its events follow as lines.

- Good for: the next few days on a phone.
- Seen: 21 screens, 2 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, r(c(figure:8, gap):20, list*3):32, r(c(figure:8, gap):20, list*2):24, r(c(figure:8, gap):20, list*3))))`

### Year of days (Year)

`organism-calendar-year`

One small square per day, darker for more.

- Good for: habits, work or calm over a year.
- Seen: 1 screen, 7 publishers.
- Plan, desktop: `pad(c(head:14, heat26*7:50, kpi*4))`
- Plan, phone: `c(back:9, pad5(c(title:8, heat12*9:40, kpi*2:16, list*3)))`

### People by time (Timeline)

`organism-calendar-people-by-time`

One row per person or room, time across; a bar is a shift, a visit, a stay.

- Good for: who works when, which room is free.
- Seen: 5 screens, 19 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, sched*8)):83)`
- Plan, phone: `c(back:9, pad5(c(chips*4:8, list*7)))`

### Day with one column per person (Units view)

`organism-calendar-day-by-person`

Hours down, one column for each person or room.

- Good for: a salon, a practice, courts to book.
- Seen: 1 publisher.
- Plan, desktop: `r(side:15, pad(c(head:10, faces*5:10, week5)):85)`
- Plan, phone: `c(back:9, pad4(c(faces*3:10, week3)))`

### Load against room (Workload)

`organism-calendar-capacity`

One row per person, one cell per week; the colour tells too much or too little.

- Good for: planning without overload.
- Seen: 1 publisher.
- Plan, desktop: `r(side:17, pad(c(head:11, r(list*8:24, heat10*8))):83)`

### Bars on a time line (Timeline)

`organism-timeline-bars`

Each item is a bar from its start to its end.

- Good for: plans and releases over weeks or months.
- Seen: 6 screens, 1 publisher.
- Plan, desktop: `r(side:17, pad(c(head:11, gantt*8)):83)`

### Bars with a table and links (Gantt)

`organism-timeline-gantt`

A table of tasks at the left; bars and arrows of dependence at the right.

- Good for: projects where one task waits on another.
- Seen: 11 publishers.
- Plan, desktop: `c(bar:8, r(pad4(rows3*9):34, split:1, pad4(gantt*9):65))`

### Vertical line of events (Timeline)

`organism-timeline-vertical`

Dots on one line, the newest on top; each dot has a date and a sentence.

- Good for: what happened to one thing.
- Seen: 11 screens, 4 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, line*7)))`
- Plan, desktop: `pad(c(head:11, line*6))`

### Events on both sides of a line (Alternating timeline)

`organism-timeline-two-sided`

The line stands in the middle; events lie left and right in turn.

- Good for: a story told on a wide page.
- Seen: 1 publisher.
- Plan, desktop: `pad(spine*4)`

## Streams and talk

### Stream of posts (Feed)

`organism-feed-stream`

One column of cards, the newest first, without an end.

- Good for: new things from many sources.
- Seen: 15 screens, 8 publishers.
- Plan, phone: `c(back:9, pad5(c(r(face:16, text*2):10, pic:32, r(face:16, text*2):10, pic:32)), tabbar:11)`
- Plan, desktop: `r(side:20, pad(c(composer:14, card(c(r(face:8, text*2):24, pic)), card(text*4):24)):50, panel5(c(title:8, list*5)):30)`

### One post per screen (Vertical video feed)

`organism-feed-full-screen`

One film or picture fills the screen; a swipe up brings the next.

- Good for: short films.
- Seen: 3 screens.
- Plan, phone: `z(film, at[84 42 12 40](c(face, face, face, face)), at[6 82 70 12](text*2), at[0 92 100 8](tabbar))`

### Who did what (Activity Feed)

`organism-feed-activity`

Short lines: a face, a sentence, how long ago.

- Good for: following a team or a record.
- Seen: 29 screens, 9 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, list*9)))`
- Plan, desktop: `r(side:17, pad(c(head:11, r(c(panel2(label):7, list*4, panel2(label):7, list*3):64, card(c(title:10, bars)):36))):83)`

### Bubbles (Chat feed)

`organism-conversation-bubbles`

My words stand at the right, theirs at the left, in the order of time.

- Good for: people who talk in turns.
- Seen: 38 screens, 4 publishers.
- Plan, phone: `c(back:9, pad5(c(chat*6, composer:12)))`

### Answers under answers (Nested comments)

`organism-conversation-threaded`

An answer is moved in under what it answers; a line joins them.

- Good for: public talk with side topics.
- Seen: 6 screens.
- Plan, phone: `c(back:9, pad5(c(r(face:12, text*3):18, r(gap:10, face:12, text*3):18, r(gap:20, face:12, text*2):14, r(face:12, text*3):18, r(gap:10, face:12, text*2))))`

### Ranking (Leaderboard)

`organism-list-ranking`

A number, a face, a name and the score on each line; the first three stand out.

- Good for: games, sales, stores.
- Seen: 2 screens, 7 publishers.
- Plan, phone: `c(back:9, pad5(c(r(c(gap:30, face), face, c(gap:30, face)):22, list*6)))`

## Levels and links

### Tree (Tree View)

`organism-tree-outline`

Names moved in by level; a small arrow opens a branch.

- Good for: folders, menus, parts.
- Seen: 15 screens, 13 publishers.
- Plan, desktop: `r(panel5(tree*14):28, pad(c(head:11, text)):72)`
- Plan, phone: `c(back:9, pad5(tree*15))`

### Tables joined by their keys (Entity relationship diagram)

`organism-diagram-data-model`

Each kind of thing is a box with its fields; a line joins the field that both hold.

- Good for: how the data of a product hangs together.
- Seen: 2 screens, 1 publisher.
- Plan, desktop: `pad(r(c(card(list*4):44, gap:8, card(list*3)):27, arrow:9, c(gap:16, card(list*5):60, gap):27, arrow:9, c(card(list*3):36, gap:10, card(list*4)):28))`

### Steps inside steps over time (Trace waterfall)

`organism-timeline-trace`

A tree of steps at the left; at the right one bar for each, on one time axis.

- Good for: finding the slow step of a run.
- Seen: 1 screen, 1 publisher.
- Plan, desktop: `pad(r(tree:30, c(label:8, gap:3, r(accent:96, gap):7, gap:5, r(gap:4, tint:30, gap):7, gap:5, r(gap:34, tint:46, gap):7, gap:5, r(gap:40, tint:18, gap):7, gap:5, r(gap:80, tint:16, gap):7, gap)))`

### Organisation chart (Org chart)

`organism-diagram-org-chart`

Boxes of people under their head, joined by lines.

- Good for: who reports to whom.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, org)):83)`

### Mind map (Mindmap)

`organism-diagram-mind-map`

Ideas branch out from the middle.

- Good for: thinking out loud, a plan of a text.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `z(plain, pad(mind))`

### Network (Graph canvas)

`organism-diagram-network`

Dots and lines without a fixed order; close dots belong together.

- Good for: finding groups and key links.
- Seen: 2 screens, 6 publishers.
- Plan, desktop: `r(side:15, pad(net):62, panel5(c(title:10, setrows*4)):23)`

### Boxes in boxes (Treemap)

`organism-chart-treemap`

Areas fill the whole; the size of a box is its amount.

- Good for: parts of a whole with many parts.
- Seen: 4 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, chips*3:9, treemap)):83)`

## Places

### Map with pins (Map)

`organism-map-pins`

Each item is a pin; a press shows its card.

- Good for: things with an address.
- Seen: 20 screens, 17 publishers.
- Plan, desktop: `z(map, at[2 4 30 12](card2(find)), at[34 56 26 30](card3(c(pic:56, text*2))))`
- Plan, phone: `z(map, at[5 5 90 9](find), at[5 72 90 22](card3(r(pic:34, text*3))))`

### Map and list together (List and map)

`organism-map-with-list`

The list and the map show the same items; a press on one marks the other.

- Good for: choosing a place by where it is and by its facts.
- Seen: 9 screens, 2 publishers.
- Plan, desktop: `r(pad4(c(find:10, chips*4:8, list*6)):38, map*4:62)`
- Plan, phone: `z(map*4, at[0 50 100 50](sheet(c(grip:5, list*4))))`

### Route (Directions)

`organism-map-route`

One line through its stops on the map, the stops as a list beside it.

- Good for: a trip, a delivery round.
- Seen: 18 screens, 1 publisher.
- Plan, desktop: `r(pad4(c(form*2:34, line*4)):32, route:68)`
- Plan, phone: `c(route:52, pad5(c(title:14, line*3, btn:18)))`

### Coloured areas (Choropleth)

`organism-map-areas`

Regions take a colour by value.

- Good for: a rate by country, region or district.
- Seen: 1 screen, 4 publishers.
- Plan, desktop: `r(side:15, z(pad(areas), at[4 82 26 13](card2(slider))):85)`

### Places in a room (Seat map)

`organism-map-floor-plan`

The real plan of the room; free places can be pressed.

- Good for: cinema, train, tables, desks.
- Seen: 1 screen, 3 publishers.
- Plan, phone: `c(back:9, pad5(c(panel2(label):7, heat9*9:48, chips*3:8, list*2, btn:11)))`
- Plan, desktop: `r(pad8(c(panel2(label):9, heat16*8)):68, panel6(c(title:10, list*3, btn:14)):32)`

## Pictures of numbers

### Row of figures (Metrics)

`organism-stat-row-even`

Three to six figures with their names, on one line.

- Good for: the answer before the detail.
- Seen: 137 screens, 7 publishers.
- Plan, desktop: `pad(c(gap, kpi*4:34, gap))`
- Plan, phone: `pad5(c(title:8, kpi*2:18, kpi*2:18, gap))`

### One large chart (Charts)

`organism-chart-single-large`

One picture of the data with its words and its range.

- Good for: one question about one measure.
- Seen: 113 screens, 11 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, chips*4:9, card(chart))):83)`
- Plan, phone: `c(back:9, pad5(c(figure:12, chart:44, seg*4:9, list*3)))`

### Small copies of one chart (Small Multiples)

`organism-chart-small-multiples`

The same small chart for each item, on the same scale.

- Good for: comparing the shape of many lines.
- Seen: 14 screens, 3 publishers.
- Plan, desktop: `pad(c(head:10, g4(card3(c(label:16, chart))*12)))`

### Charts over one time line (Multi-y graph)

`organism-chart-shared-axis`

Several charts stand one under another and share the time at the foot.

- Good for: events that hit several measures at once.
- Seen: 1 screen, 1 publisher.
- Plan, desktop: `pad(c(head:10, chart, bars*14, area))`

### Heat map (Heatmap)

`organism-chart-heat-map`

A grid of cells, darker for more.

- Good for: patterns by hour and day, or two facts.
- Seen: 9 screens, 4 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, r(text*8:12, heat16*8))):83)`

### Dots on two scales (Scatter)

`organism-chart-scatter`

Each item is a dot; its place gives two values.

- Good for: finding the odd ones.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `pad(c(head:10, dotsxy))`

### Four fields (Matrix (2x2))

`organism-chart-quadrants`

Two scales cut the area in four fields with names; items stand in them.

- Good for: first things first: effort against gain.
- Seen: 1 publisher.
- Plan, desktop: `pad(c(head:10, r(c(panel(c(label:20, list*2)), panel(c(label:20, list*1))), c(panel(c(label:20, list*2)), panel(c(label:20, list*2))))))`

### Bars against a limit (Progress list)

`molecule-progress-against-limit`

One bar per line, with a mark for the limit or the plan.

- Good for: budgets, stock, goals.
- Seen: 56 screens, 3 publishers.
- Plan, phone: `c(back:9, pad5(c(title:8, c(label, meter), c(label, meter), c(label, meter), c(label, meter), c(label, meter))))`
- Plan, desktop: `r(side:17, pad(c(head:11, card(hbars*8))):83)`

### One mark for each thing (Waffle chart)

`organism-chart-unit-grid`

Small equal squares or dots, one for each thing or each day; the shade of a mark tells its state.

- Good for: a whole that a person can count, up to about 100.
- Seen: 4 screens, 2 publishers.
- Plan, desktop: `pad5(r(c(figure:34, text*3:26, gap):34, gap:4, units*64:62))`
- Plan, phone: `pad5(c(gap:6, figure:16, units*64:52, gap:4, text*2))`

### Parts of one total (Donut)

`organism-chart-parts-of-total`

One bar or ring is cut in parts; a list names them with their share.

- Good for: what a sum is made of.
- Seen: 33 screens, 2 publishers.
- Plan, phone: `c(back:9, pad5(c(ring:40, list*5)))`
- Plan, desktop: `pad(r(ring:44, list*6))`

## Choosing and ordering

### Cards to choose from (Checkcard)

`molecule-choice-cards`

Two to five options as boxes; the chosen one has a strong edge.

- Good for: one choice with facts to weigh.
- Seen: 27 screens, 5 publishers.
- Plan, phone: `c(back:9, pad5(c(title:9, card(text*2), card(text*2), card(text*2), gap, btn:11)))`
- Plan, desktop: `pad10(c(cbig*1:16, r(card(c(face:30, text*3)), card(c(face:30, text*3)), card(c(face:30, text*3))), cbtn:14))`

### Two lists with a move between (List builder)

`organism-list-transfer`

What can be taken at the left, what is taken at the right.

- Good for: building a set out of a large one.
- Seen: 2 publishers.
- Plan, desktop: `pad(r(card(c(find:12, list*6)), c(gap, btn:12, ghost:12, gap):12, card(c(title:12, list*4))))`

### Things in line (Queue)

`organism-list-queue`

The first one is large and ready; the others wait in order.

- Good for: calls, prints, songs, cases.
- Seen: 1 screen.
- Plan, phone: `c(back:9, pad5(c(card(r(pic:30, text*3)):22, label:6, list*7)))`

### Pages of a set (Pagination)

`molecule-pagination-set`

A fixed number of items, and the numbers of the pages at the foot.

- Good for: large sets where a place must be found again.
- Seen: 8 screens, 10 publishers.
- Plan, desktop: `r(side:17, pad(c(head:11, rows5*8, r(gap, chips*5:46, gap):9)):83)`
