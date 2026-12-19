# Small, far and special screens

Watch, widget, lock screen, television, car, headset, paper.

How to read a plan line: `README.md` beside this file.

## Watch

### Watch face with slots (Watch face)

`template-device-watch-face`

The time in the middle, small facts in the corners.

- Good for: a look of one second.
- Seen: 1 screen, 2 publishers.
- Plan, watch: `z(dial, slots)`

### One figure in a ring (Edgecontentlayout template)

`template-device-watch-ring`

A ring along the edge tells how far; the figure stands in it.

- Good for: a goal, a timer, a charge.
- Seen: 1 publisher.
- Plan, watch: `ring`

### Words and one act (Primarylayout template)

`template-device-watch-tile-text`

Two lines and one button of the full width.

- Good for: one thing to know, one to do.
- Seen: 1 publisher.
- Plan, watch: `pad8(c(gap:8, ctext*2:34, gap:6, btn:28))`

### Round buttons (Button-centric (buttons))

`template-device-watch-tile-buttons`

Two to six round signs in a grid.

- Good for: calling, starting, switching.
- Seen: 1 publisher.
- Plan, watch: `pad9(c(gap:4, g3(face*6), gap:4))`

### Figures or a small chart (Data-centric layouts)

`template-device-watch-tile-data`

Up to three figures side by side, or one line of data.

- Good for: weather, health, money at a glance.
- Seen: 2 publishers.
- Plan, watch: `pad8(c(label:14, figure:34, chart))`

### List on a watch (Scaling list)

`template-device-watch-list`

Full-width round buttons, the middle one largest; a turn of the crown moves them.

- Good for: choosing among a few.
- Seen: 1 publisher.
- Plan, watch: `pad6(c(panel2(label):22, card2(r(face:24, label)), panel2(label):22, gap:8))`

### Turning columns (Time picker)

`template-device-watch-picker`

Two or three columns that turn: hour, minute, day.

- Good for: setting a value with a crown.
- Seen: 1 publisher.
- Plan, watch: `pad8(c(label:14, r(c(label:22, figure, label:22), c(label:22, figure, label:22)), btn:22))`

### Question on a watch (Dialog with bottom double buttons)

`template-device-watch-question`

Two lines and two round answers side by side.

- Good for: yes or no from the wrist.
- Seen: 1 publisher.
- Plan, watch: `pad8(c(gap:8, ctext*2:34, gap:6, r(ghost, btn):28, gap:4))`

### What runs on a watch (Workout screen)

`template-device-watch-live`

One large value, two smaller ones, the rest on the next page.

- Good for: a run, a song, a timer.
- Seen: 1 publisher.
- Plan, watch: `pad8(c(label:12, figure:36, figure:24, meter:12, gap:4))`

## Widgets and the lock screen

### Small widget (Widget)

`template-device-widget-small`

One fact with its name; the whole square is one press.

- Good for: one value a person checks often.
- Seen: 2 screens, 4 publishers.
- Plan, widget: `pad9(c(label:16, figure:38, gap:6, meter:14, gap))`

### Wide widget (System medium)

`template-device-widget-medium`

Two parts side by side: the fact, and what explains it.

- Good for: weather, the next event, a share price.
- Seen: 2 publishers.
- Plan, widget: `pad9(r(c(label:18, figure:44, text*1):44, chart))`

### Large widget (System large)

`template-device-widget-large`

A short list or a small picture of the week.

- Good for: a plan for the day, tasks to tick.
- Seen: 3 screens, 2 publishers.
- Plan, tablet: `r(gap:12, card8(c(r(title, gap, face:12):14, list*4)):76, gap:12)`

### Widget of buttons (Search toolbar)

`template-device-widget-buttons`

A field or a row of round signs; each starts one thing.

- Good for: things done many times a day.
- Seen: 1 publisher.
- Plan, widget: `pad9(c(field:40, faces*5:50))`

### Picture widget (Image only)

`template-device-widget-image`

One picture fills the square, with one line on it.

- Good for: a memory, a cover, a place.
- Seen: 1 publisher.
- Plan, widget: `z(pic, at[10 76 66 12](big))`

### Stack of widgets (Smart stack)

`template-device-widget-stack`

Several cards lie on one another; a turn shows the next.

- Good for: many facts, one place.
- Seen: 1 publisher.
- Plan, widget: `z(at[14 4 72 60](card(gap)), at[9 12 82 62](card(gap)), at[4 22 92 74](card6(c(label:18, figure:40, meter))))`

### Facts on the lock screen (Accessory rectangular)

`template-device-lock-screen-facts`

One line over the clock, a few round or wide facts under it.

- Good for: without unlocking.
- Seen: 2 screens, 1 publisher.
- Plan, phone: `z(tint, pad6(c(gap:8, ctext*1:5, cfigure:18, r(gap:6, face:20, face:20, card2(text*2):40, gap:6):12, gap)))`

### Live card (Live activity)

`template-device-lock-screen-live`

What runs now, on the lock screen, with its time and one act.

- Good for: a match, a ride, an order.
- Seen: 1 screen, 2 publishers.
- Plan, phone: `z(tint, pad5(c(gap:8, cfigure:18, gap, card5(c(r(face:14, label, figure:26):40, steps*4:26, text*1)):24, gap:6)))`

### Pill at the camera (Dynamic island)

`template-device-dynamic-island`

A small pill that widens when pressed and shows the thing that runs.

- Good for: following one thing in every app.
- Seen: 2 publishers.
- Plan, widget: `z(gap, at[20 14 60 26](dark3(r(face:20, gap, plain:24))), at[6 52 88 40](dark6(r(face:20, text*2, figure:26))))`

### Sign in the bar of the computer (Menu bar extra)

`template-device-menu-bar-extra`

One small sign at the top edge; its colour and a few letters beside it tell the state; a press opens a small card.

- Good for: something that runs while a person does other work.
- Seen: 1 publisher.
- Plan, desktop: `c(r(gap:70, dots:8, accent:4, label:10, gap:2):6, r(gap:66, card(c(label:20, list*3)):28, gap):46, gap)`

### Notice (Standard)

`template-device-notification`

Who, what, when in two lines; a press opens it, a pull shows acts.

- Good for: one thing that just happened.
- Seen: 2 screens, 3 publishers.
- Plan, widget: `pad8(card5(r(pic:20, c(title:34, text*2), label:12)))`

### Notice with a picture (Big picture)

`template-device-notification-image`

The picture opens large under the words.

- Good for: a photo, a place, a product.
- Seen: 2 publishers.
- Plan, tablet: `pad8(card6(c(r(face:12, text*2):22, pic)))`

## Television

### Rows of films (Browse)

`template-device-tv-browse`

The chosen film large on top, rows of posters under it; the hand moves by four keys.

- Good for: choosing from the sofa.
- Seen: 4 publishers.
- Plan, television: `z(dark0(gap), at[0 0 100 62](pic), at[4 18 40 34](c(big:40, text*2:30, r(btn, ghost, gap):30)), at[4 66 96 14](peek*6), at[4 84 96 16](peek*6))`

### Side menu on television (Navigation drawer (tv))

`template-device-tv-sidebar`

A narrow line of signs at the left opens to words when the hand goes there.

- Good for: an app with several parts.
- Seen: 3 publishers.
- Plan, television: `dark0(r(rail*6:7, pad6(c(title:10, peek*5, peek*5)):93))`

### Tabs on top of television (Tab bar (tvos))

`template-device-tv-tabs`

A line of words on top, the content under it.

- Good for: 3 to 7 parts of equal rank.
- Seen: 2 publishers.
- Plan, television: `dark0(c(gap:4, r(gap:20, tabs*6, gap:20):9, pad6(c(pic:52, peek*5))))`

### Grid for a remote (Grid layouts)

`template-device-tv-grid`

Large tiles in 2 to 9 columns; the chosen one grows.

- Good for: a whole collection.
- Seen: 3 publishers.
- Plan, television: `dark8(c(title:10, tiles5*15))`

### One film on television (Details)

`template-device-tv-detail`

The film behind, its words and acts at the left, more like it at the foot.

- Good for: play it or go back.
- Seen: 1 publisher.
- Plan, television: `z(pic, at[5 22 44 46](c(big:30, text*3:40, r(btn, ghost, ghost, gap):26)), at[5 78 95 18](peek*6))`

### Seasons and episodes (Episodes screen)

`template-device-tv-episodes`

Seasons as lines at the left, the episodes of one season as large lines at the right.

- Good for: a series.
- Seen: 1 publisher.
- Plan, television: `dark8(r(c(label, label, label, label, gap):18, c(r(pic:26, text*3), r(pic:26, text*3), r(pic:26, text*3)):82))`

### Player on television (Playback)

`template-device-tv-player`

The film fills the screen; time and acts come up at the foot and go away.

- Good for: watching.
- Seen: 1 publisher.
- Plan, television: `z(film, at[5 74 60 10](big), at[5 88 90 6](slider))`

### Screen on a wall (Digital signage)

`template-device-signage`

One message at a time, very large, with no act.

- Good for: shops, stations, halls.
- Seen: 1 screen, 1 publisher.
- Plan, television: `dark8(c(big:20, rows4*6))`

### Screen in zones (Multi-zone layout)

`template-device-signage-zones`

The screen is cut in fixed zones: a film, a list, the weather, a running line.

- Good for: a hall, a canteen, a lift.
- Seen: 1 publisher.
- Plan, television: `dark4(c(r(film:66, c(card3(figure), card3(list*3)):34):86, card0(text*1):12))`

### Board of departures (Departure board)

`template-device-departure-board`

Rows of time, place and gate in large type, the state in a colour, with no act.

- Good for: stations, airports, a kitchen, a waiting room.
- Seen: 1 screen.
- Plan, television: `dark7(c(r(big:40, gap, label:12):14, rows5*7))`

## Car

### Lines in a car (List template)

`template-device-car-list`

At most six large lines, each with a sign.

- Good for: choosing with one look.
- Seen: 2 publishers.
- Plan, car: `r(rail:8, pad6(c(title:14, list*4)):92)`

### Large signs in a car (Grid template)

`template-device-car-grid`

Four to eight round signs with a word.

- Good for: calling, sources, places.
- Seen: 2 publishers.
- Plan, car: `r(rail:8, pad6(c(title:14, g4(c(face:66, ctext*1)*8))):92)`

### Map in a car (Navigation template)

`template-device-car-map`

The road fills the screen, the next turn at the top left, the time at the foot.

- Good for: driving.
- Seen: 3 publishers.
- Plan, car: `z(route, at[10 5 34 30](dark5(r(face:24, text*2))), at[10 80 34 15](card4(figure)), at[0 0 7 100](rail))`

### Cards beside the map in a car (Carplay dashboard)

`template-device-car-dashboard`

The map keeps the larger part; a column holds the song and the next meeting.

- Good for: several things in one look.
- Seen: 1 screen, 1 publisher.
- Plan, car: `r(rail:8, route:58, pad4(c(card3(c(title:26, ctrls*3)), card3(text*2))):34)`

### Places in a car (Place list (map) template)

`template-device-car-places`

A list of places at the left, their marks on the map at the right.

- Good for: charging, parking, food.
- Seen: 2 publishers.
- Plan, car: `r(rail:8, pad5(c(title:14, list*4)):38, map*4:54)`

### One thing in a car (Pane template)

`template-device-car-pane`

Up to four lines of facts and two acts.

- Good for: a place, a person, a message.
- Seen: 2 publishers.
- Plan, car: `r(rail:8, pad8(c(title:14, r(setrows*3, pic:30), r(btn, ghost):20)):92)`

### Sound in a car (Media playback template)

`template-device-car-player`

Cover, name, four large acts.

- Good for: changing the song without looking long.
- Seen: 2 publishers.
- Plan, car: `r(rail:8, pad8(r(pic:36, c(gap:4, big:22, text*1:12, slider:14, ctrls*4))):92)`

### Voice in a car (Cpvoicecontroltemplate)

`template-device-car-voice`

One sentence and a moving sign while it listens.

- Good for: hands on the wheel.
- Seen: 2 publishers.
- Plan, car: `z(gap, pad10(c(gap, cbig*1:20, ctrls*1:34, gap)))`

## Voice, headset, machines in halls

### Window in the room (Window (visionos))

`template-device-headset-window`

A glass window in front of the eyes, its places at the left edge, its acts under it.

- Good for: a program in a headset.
- Seen: 2 publishers.
- Plan, desktop: `z(pic, at[18 10 66 70](card6(c(title:12, cards3*6))), at[10 22 5 44](card1(c(face, face, face))), at[38 84 28 10](card2(logos*4)))`

### Thing in the room (Full Space)

`template-device-headset-volume`

A solid thing that one can walk round, with a small panel.

- Good for: a model, a toy, a body.
- Seen: 2 publishers.
- Plan, desktop: `z(tint, at[34 16 32 56](card(ring)), at[36 80 28 12](card2(logos*4)))`

### Panels round the person (Spatial panels)

`template-device-headset-panels`

Two or three flat panels side by side, the outer ones turned towards the eyes.

- Good for: a desk of screens in a headset.
- Seen: 1 publisher.
- Plan, desktop: `z(pic, at[4 26 24 48](card4(list*4)), at[31 16 38 62](card5(c(title:12, text*4, pic))), at[72 26 24 48](card4(c(chart, list*2))))`

### World all round (Full immersion)

`template-device-headset-immersive`

The scene takes the whole view; the few controls float near the hands.

- Good for: a place to visit, a training.
- Seen: 2 publishers.
- Plan, desktop: `z(pic, at[40 78 20 12](card2(ctrls*3)))`

### Screen on a kitchen shelf (Smart display)

`template-device-smart-display`

One large fact, a calm picture, few words that can be read from two metres.

- Good for: a voice helper with a screen.
- Seen: 1 publisher.
- Plan, desktop: `z(pic, at[6 54 60 34](c(lbig*2, text*1:24)))`

### Machine in a hall (Kiosk)

`template-device-kiosk`

One question per screen, large fields, the way back always at one place.

- Good for: orders, tickets, check-in.
- Seen: 2 publishers.
- Plan, whole page: `pad8(c(steps*4:8, cbig*2:14, g2(card(c(pic:60, label))*6), r(ghost:36, btn):10))`

## Paper and mail

### Letter by mail (Html email)

`template-device-email-letter`

One column of 600 points, a picture, one act, a foot with the way out.

- Good for: news, receipts, reminders.
- Seen: 3 publishers.
- Plan, whole page: `panel10(card6(c(label:4, pic:26, lbig*2:10, text*5:20, btn:7, gap:2, r(block, block):18, text*2)))`

### Digest by mail (Digest email)

`template-device-email-digest`

One line or card for each thing of the week, each with its own link.

- Good for: a summary that replaces many single mails.
- Seen: 1 publisher.
- Plan, whole page: `panel10(card6(c(label:4, lbig*1:8, r(pic:34, text*3):14, r(pic:34, text*3):14, r(pic:34, text*3):14, r(pic:34, text*3):14, btn:7, text*2)))`

### Page on paper (Print)

`template-device-print-page`

Margins, a head, columns on a common measure, a page number.

- Good for: a report, a contract, a price sheet.
- Seen: 2 publishers.
- Plan, paper: `pad10(c(lbig*2:12, r(text, text), pic:24, r(text, text), label:3))`

### Slide (Presentation slide)

`template-device-slide`

One claim as the title, one proof under it.

- Good for: a talk or a file that travels.
- Seen: 1 publisher.
- Plan, desktop: `pad10(c(lbig*1:15, r(text*4:34, card(bars):66)))`
