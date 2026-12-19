# Pages of a site

What a visitor who does not know the product reads.

How to read a plan line: `README.md` beside this file.

### Landing page (Single Page)

`template-site-landing`

Bands that lead to one act: promise, proof, how it works, price, questions, last call.

- Good for: one product, one visitor, one act.
- Seen: 60 screens, 17 publishers.
- Usual on a desktop (60 screens): frame site frame 34 or top bar 26; arrangement one heavy side 21; view mixed.
- Plan, whole page: `c(bar:5, pad8(c(cbig*2:34, ctext*2:18, cbtn:16, pic)):30, logos:4, pad6(cols*3):15, pad6(r(pic, c(title:24, text))):17, pad6(quote):9, pad6(c(cbig*1, cbtn)):9, foot:9)`
- Plan, phone: `c(bar:7, pad5(c(cbig*2:24, ctext*2:14, cbtn:14, pic)):56, logos*3:5, pad5(list*3))`

### Features page (Feature page)

`template-site-features`

One band per ability, each with its own picture.

- Good for: a visitor who already knows the promise.
- Seen: 1 screen, 3 publishers.
- Plan, whole page: `c(bar:5, pad8(c(cbig*1:40, ctext*2)):12, pad6(r(pic, c(title:24, text))):20, pad6(r(c(title:24, text), pic)):20, pad6(r(pic, c(title:24, text))):20, pad6(cbtn):9, foot:10)`

### Pricing page (Pricing)

`template-site-pricing`

Plans side by side, a switch for month or year, the full comparison under them.

- Good for: which plan, what it costs.
- Seen: 6 screens, 9 publishers.
- Usual on a desktop (6 screens): frame no menu at all 4 or site frame 2; arrangement side by side 3 or one column 3; view cards to choose from 2, cards 2.
- Plan, whole page: `c(bar:5, pad8(c(cbig*1:50, seg*2)):11, pad6(prices*3):31, pad6(rows4*8):26, pad6(setrows*3):14, foot:11)`
- Plan, desktop: `c(bar:8, pad(c(cbig*1:14, seg*2:9, prices*3)))`

### Page against a rival (Comparison page)

`template-site-comparison`

The same questions down, the two products across, the proof under it.

- Good for: a visitor who weighs two names.
- Seen: 2 publishers.
- Plan, whole page: `c(bar:5, pad8(c(cbig*2:56, ctext*1)):14, pad6(rows3*10):38, pad6(quote):14, pad6(cbtn):9, foot:11)`

### Page of customers (Customers page)

`template-site-customers`

Names and faces, one large story, then cards of stories by field.

- Good for: has this worked for people like me.
- Seen: 2 publishers.
- Plan, whole page: `c(bar:5, pad8(cbig*1):8, pad6(r(pic:58, quote)):20, logos:5, pad6(cards3*9):46, foot:11)`

### One customer story (Case Study)

`template-site-case-study`

The result as a headline, the facts in a side column, the story as text.

- Good for: proof in detail.
- Seen: 4 publishers.
- Plan, whole page: `c(bar:5, pad8(c(lbig*2:60, kpi*3)):18, pic:18, pad6(r(setrows*5:30, text)):40, foot:11)`

### About the company (About Us)

`template-site-about`

Why it exists, a few dates, the people, where they work.

- Good for: who is behind this.
- Seen: 9 publishers.
- Plan, whole page: `c(bar:5, pad8(lbig*3):16, pic:18, pad6(r(text, text)):14, pad6(faces*6):9, pad6(cards4*4):18, foot:11)`

### Open jobs (Careers)

`template-site-careers`

What it is like to work there, then the jobs as lines with a filter.

- Good for: a person who looks for work.
- Seen: 7 publishers.
- Plan, whole page: `c(bar:5, pad8(c(cbig*2, cbtn)):16, pad6(tiles3*3):16, pad6(cols*3):14, pad6(c(chips*4:12, list*6)):36, foot:11)`

### Contact (Contact Page)

`template-site-contact`

A short form at one side; address, map and direct ways at the other.

- Good for: a question that the site does not answer.
- Seen: 9 publishers.
- Plan, desktop: `c(bar:8, pad10(r(c(lbig*1:14, text*2:12, setrows*3):42, card6(c(form*3, btn:15)))))`
- Plan, phone: `c(bar:8, pad5(c(lbig*1:9, form*4, btn:9, map:22)))`

### Journal (Blog)

`template-site-blog`

One lead article, then the others as cards, with subjects to filter.

- Good for: things to read that bring people back.
- Seen: 2 screens, 16 publishers.
- Plan, desktop: `c(bar:8, pad(c(r(pic:54, c(lbig*2:40, text*3)):44, chips*5:8, cards3*3)))`
- Plan, whole page: `c(bar:5, pad6(r(pic:56, c(lbig*2:40, text*3))):20, pad6(chips*4):5, pad6(cards3*9):59, foot:11)`

### Live report (Livelayout)

`template-site-live-report`

The newest entry on top with its time; the main facts stay in a box; a score or a map above.

- Good for: an event that goes on for hours.
- Seen: 1 publisher.
- Plan, desktop: `c(bar:8, pad(c(panel(r(figure, title, figure)):20, r(panel4(text*6):28, line*6:72))))`
- Plan, phone: `c(bar:8, panel5(r(figure, label, figure)):12, pad5(c(card(text*3):18, line*6)))`

### Story in pictures (Gallerylayout)

`template-site-photo-story`

Large pictures one after another, each with one line; text between them.

- Good for: places and events that must be seen.
- Seen: 1 publisher.
- Plan, whole page: `c(z(pic, at[8 60 60 24](lbig*2)):30, pad8(text*4):10, pic:24, pad8(text*3):8, r(pic, pic):18, foot:8)`

### What is new (Changelog)

`template-site-changelog`

Dated parts, the newest on top, each with a picture and short lines.

- Good for: people who use the product.
- Seen: 2 screens, 5 publishers.
- Plan, desktop: `r(gap:14, pad(c(lbig*1:10, r(label:20, c(title:14, pic:50, text)):42, r(label:20, c(title:16, pic:50, text)))):72, gap:14)`

### Help centre (Help Center)

`template-site-help-center`

One search field, tiles of subjects, the most read questions.

- Good for: a person who is stuck.
- Seen: 5 publishers.
- Plan, desktop: `c(panel10(c(cbig*1:34, r(gap:20, find, gap:20))):34, pad10(c(g3(card3(c(title:34, text*2))*6))))`

### Rules and safety (Legal, security, and trust pages)

`template-site-legal`

Plain long text with an index; a date; a way to ask.

- Good for: terms, private data, safety.
- Seen: 6 publishers.
- Plan, desktop: `c(bar:8, pad10(r(tree*7:22, c(lbig*1:10, text*14))))`

### Event (Event page)

`template-site-event`

What, when, where on top; the programme by hour; the speakers; the act to sign up.

- Good for: a talk, a fair, a launch.
- Seen: 1 screen, 5 publishers.
- Plan, whole page: `c(z(pic, pad8(c(gap, lbig*2:40, lbtn:20))):26, pad6(kpi*3):9, pad6(line*5):22, pad6(c(title:12, r(pic, text))):15, pad6(faces*5):10, pad6(cbtn):8, foot:10)`

### Portfolio (Project portfolio)

`template-site-portfolio`

The works first, large; a few words on the person; how to reach them.

- Good for: a person or a studio that shows its work.
- Seen: 12 screens, 6 publishers.
- Usual on a desktop (12 screens): frame site frame 6 or top bar 6; arrangement one heavy side 7 or one block in the middle 3; view mixed.
- Plan, desktop: `c(bar*3:8, pad(c(lbig*2:22, mix3*9)))`
- Plan, whole page: `c(bar:5, pad8(lbig*2):14, pad4(mix2*8):62, pad8(cbig*1):9, foot:10)`

### Shop front (Shop storefront)

`template-site-storefront`

One offer large, kinds as tiles, then rows of goods.

- Good for: a visit without an exact wish.
- Seen: 5 screens, 8 publishers.
- Usual on a desktop (5 screens): frame site frame 3; arrangement centre stage 3; view mixed.
- Plan, whole page: `c(bar*4:5, pic:20, pad6(tiles4*4):12, pad6(c(title:10, cards4*4)):22, pad6(r(pic, pic)):16, pad6(c(title:10, cards4*4)):16, foot:9)`
- Plan, phone: `c(bar:8, pic:26, pad5(c(chips*4:10, cards2*4)))`

### Download (Download page)

`template-site-download`

The right file for this machine as the one act, the others small under it.

- Good for: a program for a computer or a phone.
- Seen: 2 publishers.
- Plan, desktop: `c(bar:8, pad10(c(gap:6, cbig*1:16, ctext*1:8, cbtn:14, logos*4:9, pic)))`

### Page before the product (Maintenance Pages)

`template-site-waitlist`

One promise, one field, how many already wait.

- Good for: interest before the launch.
- Seen: 1 screen, 6 publishers.
- Plan, desktop: `z(tint, pad10(c(gap:20, cbig*2:26, ctext*1:8, r(gap:26, field:34, btn:14, gap:26):13, faces*5:10, gap)))`

### Page with a form for one thing (Ebook page)

`template-site-lead-magnet`

What the person gets at one side, a short form at the other, nothing else.

- Good for: a guide, a demo, a trial against an address.
- Seen: 3 publishers.
- Plan, desktop: `c(r(gap:4, label:14, gap):9, pad10(r(c(lbig*2:26, text*3:20, pic):54, card8(c(title:11, form*4, btn:14)):46)))`
- Plan, phone: `c(bar:8, pad5(c(lbig*2:13, text*2:8, pic:20, form*3, btn:9)))`

### Start page of a service (Start page)

`template-site-service-start`

What the service does, who can use it, what to have ready, one start act.

- Good for: a public service, an application.
- Seen: 2 publishers.
- Plan, desktop: `c(bar:8, r(gap:4, pad8(c(lbig*1:13, text*3:16, label:6, text*3:14, lbtn:12, title:10, text*3)):62, pad8(list*4):30, gap:4))`
- Plan, phone: `c(bar:8, pad5(c(lbig*2:13, text*5:20, lbtn:10, title:7, text*5)))`

### Directory (Developers Page)

`template-site-directory`

A search, kinds at the side, tiles that lead out to other pages.

- Good for: a collection of links, tools, places.
- Seen: 6 publishers.
- Plan, desktop: `c(bar:8, pad(c(r(gap:20, find, gap:20):10, r(tree*9:18, cards4*8:82))))`

### Appeal (Donation page)

`template-site-donation`

One story with a picture, sums as buttons, what each sum does.

- Good for: giving money to a cause.
- Seen: 1 publisher.
- Plan, desktop: `c(bar:8, r(z(pic, at[8 60 70 30](lbig*2)):56, pad10(c(title:12, g3(ghost*6):30, field:12, btn:14, text*2)):44))`

### Goal with rewards (Crowdfunding platform page)

`template-site-crowdfunding`

The sum raised, its bar and the days left on top; what each sum gives as cards; news under them.

- Good for: a project that many people pay for.
- Seen: 1 publisher.
- Plan, desktop: `c(bar*4:9, pad(c(r(pic:58, c(cbig:14, hbars:8, kpi*3:20, btn:12, gap):42):52, r(card(text*3), card(text*3), card(text*3)):40)))`

### Choice of who you are (Enterprise gateway)

`template-site-audience-gateway`

Two rows of tiles, by trade or by role; each leads to a page of its own.

- Good for: a product that serves very different people.
- Seen: 1 publisher.
- Plan, desktop: `c(bar*4:9, pad(c(cbig:14, ctext*1:8, g4(card(title)*4):36, gap:4, g4(card(title)*4):36)))`

### Partner programme (Partner and affiliate programs)

`template-site-partners`

What a partner gains, how it works in steps, the form to join.

- Good for: people who could sell or recommend it.
- Seen: 3 publishers.
- Plan, whole page: `c(bar:5, pad8(c(cbig*2, cbtn)):18, pad6(kpi*3):9, pad6(cols*3):18, pad6(c(title:8, form*3, btn:10)):34, foot:11)`

### Front page of news (Newspaper front page)

`template-site-news-front`

One lead, columns of smaller stories, lists by subject, the live one marked.

- Good for: many stories a day, weighed by an editor.
- Seen: 1 screen, 2 publishers.
- Plan, desktop: `c(bar*6:8, pad(c(r(c(lbig*3:34, pic, text*2:12):52, c(pic:36, title:10, text*3, title:10, text*2):24, list*6:24))))`
- Plan, whole page: `c(bar*4:4, pad6(c(pic:54, lbig*2:22, text*2)):26, pad6(r(c(pic:40, title:12, text*3), c(pic:40, title:12, text*3), c(pic:40, title:12, text*3))):24, pad6(r(list*5, list*5)):22, pad6(cards4*4):14, foot:8)`
