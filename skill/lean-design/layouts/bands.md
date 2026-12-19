# Bands of a long page

One horizontal part of a site, and the shapes it takes.

How to read a plan line: `README.md` beside this file.

## First band

### Words in the middle (Hero section)

`organism-hero-centered`

Headline, one sentence and one or two acts on the middle axis; nothing else.

- Good for: a promise strong enough alone.
- Seen: 21 screens, 21 publishers.
- Plan, one band of a page: `pad8(c(gap:2, cbig*2:40, ctext*2:20, cbtn:20))`

### Words at the left (Left-aligned hero)

`organism-hero-left`

Headline, sentence and act start on the left edge; a wide picture or nothing stands under them.

- Good for: a calm, sure tone; a long headline.
- Seen: 6 screens, 1 publisher.
- Plan, whole page: `pad6(c(lbig*2:15, text*2:6, lbtn:6, pic:44, gap))`
- Plan, one band of a page: `pad8(c(lbig*2:46, r(text*2:46, gap):22, lbtn:20))`

### Words beside a picture (Split hero)

`organism-hero-split`

Words and act at one side, the product or a scene at the other.

- Good for: a product that a picture explains.
- Seen: 17 screens, 6 publishers.
- Plan, one band of a page: `pad8(r(c(gap:2, lbig*2:38, text*2:22, lbtn:20):46, pic:54))`

### Words over the product (Centered hero with product)

`organism-hero-media-under`

Words in the middle on top; a large picture of the product under them, cut by the foot.

- Good for: a program for a screen.
- Seen: 19 screens, 3 publishers.
- Plan, whole page: `pad6(c(cbig*2:16, ctext*2:7, cbtn:7, pic))`

### Words on a film or photo (Fullscreen image layout)

`organism-hero-full-bleed`

The picture fills the band; the words stand on its calm part.

- Good for: a place, a brand, a mood.
- Seen: 17 screens, 9 publishers.
- Plan, one band of a page: `z(pic, at[6 34 44 52](c(lbig*2:50, text*1:16, lbtn)))`

### Headline with a field (Hero with input)

`organism-hero-with-field`

The first act is to type: an address, a question, a mail.

- Good for: a tool that can be tried at once.
- Seen: 6 screens, 2 publishers.
- Plan, one band of a page: `pad8(c(gap:2, cbig*2:38, ctext*1:12, r(gap:22, field:40, btn:16, gap:22):24))`

### Headline with proof (Hero with social proof)

`organism-hero-with-proof`

Words at one side; stars, faces or a live number at the other.

- Good for: trust counts more than the look.
- Seen: 5 screens, 2 publishers.
- Plan, one band of a page: `pad8(r(c(lbig*2:40, text*2:22, lbtn:22):56, card6(c(faces*4:34, text*2, figure:24)):44))`

### Thin line of news (Banners)

`molecule-alert-announcement-bar`

One sentence and a link over the bar of the site.

- Good for: one thing that is true for a few weeks.
- Seen: 9 screens, 13 publishers.
- Plan, one band of a page: `c(dark2(ctext*1):12, bar:14, pad(plain))`

### Title band of an inner page (Page header)

`organism-page-header-inner-page`

Trail, title, one sentence and perhaps a small picture; lower than a first band.

- Good for: every page that is not the home page.
- Seen: 5 screens, 8 publishers.
- Plan, one band of a page: `panel10(c(gap:6, label:12, lbig*1:30, text*2:26, gap))`

### Time that runs down (Countdown)

`organism-section-countdown`

Days, hours and minutes as four boxes, what begins then, one act.

- Good for: a launch, a sale, an event.
- Seen: 2 publishers.
- Plan, one band of a page: `pad8(c(cbig*1:24, r(gap:26, card2(figure), card2(figure), card2(figure), card2(figure), gap:26):38, cbtn:24))`

## Proof

### Names of customers (Customer Logos)

`molecule-logo-row-customers`

One grey line of marks, or a line that runs.

- Good for: who already uses it.
- Seen: 5 screens, 7 publishers.
- Plan, one band of a page: `pad10(c(gap:20, ctext*1:20, logos*6, gap:20))`

### One voice, large (Testimonials)

`molecule-quote-single-large`

One sentence of a customer, with face, name and role.

- Good for: one strong voice.
- Seen: 1 screen, 12 publishers.
- Plan, one band of a page: `pad10(r(gap:14, quote, gap:14))`

### Wall of voices (Reviews)

`molecule-quote-wall`

Many short quotes as cards, in columns of different height.

- Good for: many people, many fields.
- Seen: 9 publishers.
- Plan, one band of a page: `pad6(r(c(card3(text*3):44, card3(text*4)), c(card3(text*5):58, card3(text*2)), c(card3(text*2):36, card3(text*5)), c(card3(text*4):52, card3(text*3))))`

### Large numbers (Stats)

`organism-stat-row-large-numbers`

Three or four numbers with a few words each.

- Good for: facts that can be checked.
- Seen: 3 screens, 11 publishers.
- Plan, one band of a page: `pad10(c(gap:24, r(c(figure, label:30), c(figure, label:30), c(figure, label:30), c(figure, label:30)), gap:24))`

### Seals (Awards)

`molecule-logo-row-trust-badges`

Small signs of prizes, norms and press.

- Good for: safety and rank in one look.
- Seen: 4 publishers.
- Plan, one band of a page: `pad10(c(gap:18, r(ring, ring, ring, ring, ring), gap:18))`

### One story in short (Case Study)

`organism-section-case-study`

A picture, the result as a number, a link to the story.

- Good for: the jump to a case page.
- Seen: 5 publishers.
- Plan, one band of a page: `pad8(card0(r(pic:46, pad8(c(figure:34, text*3, lbtn:24)))))`

## What it does

### Abilities in a grid (Feature)

`organism-section-features-grid`

Three or six small parts: a sign, a name, one sentence.

- Good for: six things of equal weight.
- Seen: 3 screens, 12 publishers.
- Plan, one band of a page: `pad10(c(cols*3, cols*3))`

### Abilities in rows (Content)

`organism-section-features-alternating`

One row for each, picture and words change sides.

- Good for: three things that need a picture.
- Seen: 9 publishers.
- Plan, whole page: `pad6(c(r(pic, c(gap, title:16, text*4, gap)), r(c(gap, title:16, text*4, gap), pic), r(pic, c(gap, title:16, text*4, gap))))`

### Abilities in a bento (Bento grid (band))

`organism-section-features-bento`

Tiles of unequal size in one box; the largest has the main ability.

- Good for: five to seven abilities with one lead.
- Seen: 2 screens.
- Plan, one band of a page: `pad6(r(card3(c(title:20, chart)):44, c(card3(figure), card3(list*2)):28, card3(c(pic, label:16)):28))`

### One ability, large (Video)

`organism-section-feature-spotlight`

One wide picture or film of the product with a short line.

- Good for: the ability that sells the product.
- Seen: 1 screen, 7 publishers.
- Plan, one band of a page: `pad6(c(cbig*1:20, film))`

### Abilities behind tabs (Tabs)

`organism-section-features-tabs`

Names on a line or at the side; the picture changes with the name.

- Good for: four to six abilities in little height.
- Seen: 2 publishers.
- Plan, one band of a page: `pad8(r(c(card2(label), panel2(label), panel2(label), panel2(label)):30, pic:70))`

### How it works (Steps)

`organism-section-how-it-works`

Three or four numbered steps in a row or down a line.

- Good for: something new that must feel easy.
- Seen: 1 screen, 9 publishers.
- Plan, one band of a page: `pad10(c(steps*4:26, cols*4))`

### Code beside words (Api section)

`organism-section-code-and-text`

A short piece of code at one side, what it does at the other.

- Good for: people who build.
- Seen: 3 publishers.
- Plan, one band of a page: `pad8(r(c(gap:4, title:18, text*3, lbtn:22):42, dark5(code*8):58))`

### Marks of other tools (Integrations)

`organism-section-integrations`

Signs of other products round or under the own sign.

- Good for: it fits with what you have.
- Seen: 2 publishers.
- Plan, one band of a page: `pad8(r(c(gap:6, lbig*2:34, text*2, lbtn:22):42, net:58))`

### With and without (Comparison)

`organism-section-comparison`

The old way at one side, the new way at the other.

- Good for: the gain in one look.
- Seen: 5 publishers.
- Plan, one band of a page: `pad8(r(panel5(c(title:18, text*4)), card5(c(title:18, text*4))))`

### Words that carry a page (About)

`organism-section-text-only`

One large paragraph, with nothing beside it.

- Good for: a belief, a reason to exist.
- Seen: 2 screens, 4 publishers.
- Plan, one band of a page: `pad12(lbig*4)`

## Choose, read, meet

### Plans (Pricing)

`organism-pricing-card-side-by-side`

Two to four plans side by side, one of them raised, one act each.

- Good for: price inside a page.
- Seen: 5 screens, 11 publishers.
- Plan, one band of a page: `pad8(prices*3)`

### Plans line by line (Pricing comparison table)

`organism-pricing-card-comparison-table`

Abilities down, plans across, marks in the cells.

- Good for: a choice that needs every detail.
- Seen: 1 publisher.
- Plan, one band of a page: `pad8(rows4*7)`

### Questions (FAQ)

`organism-accordion-faq`

Questions as lines that open; the first one is open.

- Good for: the last doubts before the act.
- Seen: 11 publishers.
- Plan, one band of a page: `pad8(r(lbig*2:34, c(panel2(title):20, text*2:26, panel2(title):20, panel2(title):20)))`

### Comments (Comments sections)

`organism-conversation-comments`

Short texts with face, name and time, and a field on top.

- Good for: an article, a product, a task.
- Seen: 4 publishers.
- Plan, one band of a page: `pad8(c(r(face:7, field):24, r(face:7, text*2), r(gap:7, face:7, text*2)))`

### Box with the sum (Order Summary)

`molecule-description-list-order-summary`

The lines of goods or fees, then the total in strong ink, then the act.

- Good for: beside a form to pay, at the end of a basket.
- Seen: 3 publishers.
- Plan, one band of a page: `pad6(r(gap:30, card6(c(setrows*3, figure:24, btn:20)), gap:30))`

### Articles (Blog)

`organism-card-grid-articles`

Three cards with picture, title and date.

- Good for: a way on for readers.
- Seen: 1 screen, 7 publishers.
- Plan, one band of a page: `pad8(cards3*3)`

### Portraits (Team)

`organism-card-grid-people`

Portraits in a grid, with name and role.

- Good for: faces behind a service.
- Seen: 7 publishers.
- Plan, one band of a page: `pad8(g5(c(face:60, ctext*2)*5))`

### Pictures (Gallery (band))

`organism-gallery-full-band`

A grid or a moving strip of pictures.

- Good for: the thing speaks for itself.
- Seen: 5 screens, 8 publishers.
- Plan, one band of a page: `pad4(mix5*15)`

### Dates on a line (Timelines)

`organism-timeline-horizontal`

Years or versions on one line, across or down.

- Good for: a history, a plan.
- Seen: 7 publishers.
- Plan, one band of a page: `pad10(c(steps*5:30, cols*5))`

### Row of goods (Product Cards)

`organism-card-grid-products`

Product cards that move sideways, with price and a quick act.

- Good for: a shop or a page that sells things.
- Seen: 12 publishers.
- Plan, one band of a page: `pad6(c(title:16, peek*5))`

### Kinds as tiles (Product Categories)

`organism-card-grid-categories`

Large tiles with a picture and a word lead into the parts of the shop.

- Good for: a way in for people who browse.
- Seen: 2 screens, 6 publishers.
- Plan, one band of a page: `pad6(r(z(pic, at[8 72 60 16](big)):40, g2(pic*4):60))`

### Map with an address (Map (band))

`organism-map-address`

The place at one side, address and hours at the other.

- Good for: a shop or an office to visit.
- Seen: 3 publishers.
- Plan, one band of a page: `r(map:60, pad8(c(gap:8, title:18, text*3, lbtn:22)):40)`

## Last act

### Last call (Call To Action)

`organism-section-call-to-action`

One sentence and one act on a strong ground.

- Good for: the end of every page that sells.
- Seen: 10 publishers.
- Plan, one band of a page: `z(blue, pad10(c(gap:8, r(gap:18, card1(gap), gap:18):22, gap:10, cbtn:30, gap)))`

### Field for a mail (Newsletter)

`organism-section-newsletter`

One field, one act, what will be sent and how often.

- Good for: people who are not ready to buy.
- Seen: 1 screen, 8 publishers.
- Plan, one band of a page: `pad10(r(c(lbig*1:40, text*2), c(gap:26, r(field:68, btn), gap:26)))`

### Way to the app (Download call to action)

`organism-section-app-stores`

Store buttons or a code to scan beside a picture of the phone.

- Good for: an app for a phone.
- Seen: 1 screen, 3 publishers.
- Plan, one band of a page: `pad8(r(c(gap:6, lbig*2:36, text*2, r(btn, ghost, gap):26):58, phonepic:42))`

### Foot with columns (Footers)

`organism-site-footer-columns`

Columns of links, the rules, the other places, the language.

- Good for: every page of a site.
- Seen: 17 publishers.
- Plan, one band of a page: `foot`

### Foot in one line (Dashboard footers)

`organism-site-footer-slim`

Name, three links and a year.

- Good for: a small site, a page inside an app.
- Seen: 1 screen, 1 publisher.
- Plan, one band of a page: `c(gap, panel6(r(label, gap, label, label, label)):30)`
