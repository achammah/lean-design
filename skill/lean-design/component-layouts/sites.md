# Sites

How to read a structure: `README.md` beside this file.

## Hero

`organism-hero` · class `o-hero`. The first band of a site. Read 450 times on 425 pictures; 2 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-hero-words-only-no-button` | 65 | `c(title!, body)` |
| `organism-hero-words-only-two-buttons-small-label-top` | 50 | `c(tag, title!, body, r(button-primary, button))` |
| `organism-hero-words-only-two-buttons` | 40 | `c(title!, body, r(button-primary, button))` |
| `organism-hero-words-only-one-button-small-label-top` | 32 | `c(box(r(dot, eyebrow)), title!^, body^, r(button-primary, link))` |
| `organism-hero-words-only-one-button` | 27 | `c(title!, body, button-primary)` |
| `organism-hero-words-image-no-button` | 23 | `z(image, title!@bl, body@br)` |
| `organism-hero-words-only-no-button-small-label-top` | 22 | `c(eyebrow, title!, body)` |
| `organism-hero-image-under-words-two-buttons` | 18 | `c(title!, body, r(button-primary, button))` |
| `organism-hero-words-image-one-button` | 17 | `z(image, c(title!, body, button-primary)@mm)` |
| `organism-hero-image-right-two-buttons` | 13 | `c(title!, body, r(button-primary, button))` |
| `organism-hero-image-under-words-no-button` | 13 | `c(title!, body)` |
| `organism-hero-image-right-one-button` | 11 | `r(c(title!, body, button-primary), image)` |
| `organism-hero-image-right-no-button` | 10 | `c(title!, body)` |
| `organism-hero-image-right-two-buttons-small-label-top` | 9 | `c(eyebrow, title!, body, r(button-primary, button))` |
| `organism-hero-image-right-one-button-small-label-top` | 8 | `r(c(eyebrow, title!, body, button-primary), image)` |
| `organism-hero-image-top-no-button` | 7 | `c(title!, body)` |
| `organism-hero-image-top-one-button` | 7 | `r(c(title!, body), spacer, button-primary)` |
| `organism-hero-image-under-words-one-button` | 7 | `c(title!, body, button-primary)` |
| `organism-hero-image-under-words-two-buttons-small-label-top` | 7 | `c(r(label, icon, value), title!, body, r(button-primary, button))` |
| `organism-hero-image-under-words-no-button-small-label-top` | 6 | `c(r(body, icon), divider, title!, r(illustration, icon-button, label))` |
| `organism-hero-words-image-two-buttons` | 6 | `z(illustration, c(title!, body, r(button-primary, button))@mm)` |
| `organism-hero-words-only-field-fill-small-label-top` | 6 | `c(tag, title!, body, r(input, button-primary))` |
| `organism-hero-words-image-no-button-small-label-top` | 5 | `z(image!, c(caption, title)@ml)` |
| `organism-hero-words-image-one-button-small-label-top` | 5 | `z(image, c(r(divider, eyebrow), title!, body, r(button-primary, link))@ml)` |

10 more layouts were seen two to 4 times.

**Larger layouts: the whole block on a screen**

- `organism-hero-centered` Words in the middle. Headline, one sentence and one or two acts on the middle axis; nothing else. Good for: a promise strong enough alone. Plan: `pad8(c(gap:2, cbig*2:40, ctext*2:20, cbtn:20))`.
- `organism-hero-media-under` Words over the product. Words in the middle on top; a large picture of the product under them, cut by the foot. Good for: a program for a screen. Plan: `pad6(c(cbig*2:16, ctext*2:7, cbtn:7, pic))`.
- `organism-hero-split` Words beside a picture. Words and act at one side, the product or a scene at the other. Good for: a product that a picture explains. Plan: `pad8(r(c(gap:2, lbig*2:38, text*2:22, lbtn:20):46, pic:54))`.
- `organism-hero-full-bleed` Words on a film or photo. The picture fills the band; the words stand on its calm part. Good for: a place, a brand, a mood. Plan: `z(pic, at[6 34 44 52](c(lbig*2:50, text*1:16, lbtn)))`.
- `organism-hero-left` Words at the left. Headline, sentence and act start on the left edge; a wide picture or nothing stands under them. Good for: a calm, sure tone; a long headline. Plan: `pad6(c(lbig*2:15, text*2:6, lbtn:6, pic:44, gap))`.
- `organism-hero-with-field` Headline with a field. The first act is to type: an address, a question, a mail. Good for: a tool that can be tried at once. Plan: `pad8(c(gap:2, cbig*2:38, ctext*1:12, r(gap:22, field:40, btn:16, gap:22):24))`.
- `organism-hero-with-proof` Headline with proof. Words at one side; stars, faces or a live number at the other. Good for: trust counts more than the look. Plan: `pad8(r(c(lbig*2:40, text*2:22, lbtn:22):56, card6(c(faces*4:34, text*2, figure:24)):44))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-hero__title` | 96% | top left | 59% | 95% |
| `o-hero__body` | 77% | middle centre | 65% |  |
| `o-hero__button-primary` | 55% | bottom left | 77% |  |
| `o-hero__button-secondary` | 40% | bottom left | 82% |  |
| `o-hero__caption` | 21% | bottom left | 46% |  |
| `o-hero__label` | 16% | top left | 51% |  |
| `o-hero__tag` | 15% | top left | 86% |  |
| `o-hero__icon` | 14% | top left | 32% |  |
| `o-hero__eyebrow` | 14% | top left | 88% |  |
| `o-hero__image-photo` | 11% | middle centre | 57% |  |
| `o-hero__link` | 9% | bottom left | 69% |  |
| `o-hero__subtitle` | 7% | middle left | 28% |  |

**Choices**

- Image: words only 57%, words on the image 14%, image at the right 12%, image under the words 12%, image on top 4%, image at the left 1%.
- Acts: no button 35%, two buttons 33%, one button 26%, a field to fill 3%, link 2%, three buttons or more 0%.
- Over the title: none 63%, small label on top 37%, faces on top 0%.
- Proof: none 91%, logos, faces or a score 9%.

Rules: COMP-13, SHOW-1, SHOW-2, TYPE-1, AFFORD-10, COPY-5, LAY-12, COMP-2, COMP-1.

## Site footer

`organism-site-footer` · class `o-site-footer`. The last band of a site. Read 37 times on 37 pictures; 0 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-site-footer-one-line` | 21 | `r(caption!, link)` |
| `organism-site-footer-one-line-signs` | 10 | `r(link!, caption, spacer, icon)` |
| `organism-site-footer-columns-links-signs` | 3 | `r(caption, link*, spacer, r(icon, label), label, r(link!, chevron))` |
| `organism-site-footer-one-line-logo` | 2 | `c(logo!, r(body, flag), r(body, link, body, link))` |

**Larger layouts: the whole block on a screen**

- `organism-site-footer-slim` Foot in one line. Name, three links and a year. Good for: a small site, a page inside an app. Plan: `c(gap, panel6(r(label, gap, label, label, label)):30)`.
- `organism-site-footer-columns` Foot with columns. Columns of links, the rules, the other places, the language. Good for: every page of a site. Plan: `foot`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-site-footer__link` | 78% | middle centre | 34% | 35% |
| `o-site-footer__caption` | 76% | middle left | 57% | 49% |
| `o-site-footer__icon` | 32% | middle right | 50% |  |
| `o-site-footer__label` | 16% | middle right | 67% | 5% |
| `o-site-footer__body` | 8% | middle centre | 33% |  |
| `o-site-footer__avatar` | 5% | middle left | 100% |  |
| `o-site-footer__button-icon` | 5% | middle right | 50% |  |
| `o-site-footer__button-secondary` | 5% | bottom right | 50% |  |
| `o-site-footer__chevron` | 5% | middle right | 100% |  |
| `o-site-footer__logo` | 5% | top left | 50% |  |

**Choices**

- Form: one line 89%, columns of links 11%.
- Signs: none 59%, signs 35%, logo 5%.

Rules: NAV-3, SHOW-3, COPY-7, XCON-7, COMP-2, COMP-1.

## Logo row

`molecule-logo-row` · class `m-logo-row`. Who uses it, as a row of logos. Read 35 times on 34 pictures; 1 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `molecule-logo-row-logos-alone` | 17 | `r(r(logo, name!)*)` |
| `molecule-logo-row-line-over-logos` | 15 | `c(caption, r(logo!*))` |
| `molecule-logo-row-line-beside-logos` | 3 | `r(caption!, logo*)` |

**Larger layouts: the whole block on a screen**

- `molecule-logo-row-customers` Names of customers. One grey line of marks, or a line that runs. Good for: who already uses it. Plan: `pad10(c(gap:20, ctext*1:20, logos*6, gap:20))`.
- `molecule-logo-row-trust-badges` Seals. Small signs of prizes, norms and press. Good for: safety and rank in one look. Plan: `pad10(c(gap:18, r(ring, ring, ring, ring, ring), gap:18))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `m-logo-row__logo` | 89% | bottom left | 45% | 51% |
| `m-logo-row__caption` | 34% | top left | 67% | 17% |
| `m-logo-row__name` | 26% | middle centre | 67% | 14% |
| `m-logo-row__label` | 20% | top left | 43% | 6% |
| `m-logo-row__title` | 11% | top left | 100% | 9% |
| `m-logo-row__icon` | 6% | bottom centre | 50% |  |
| `m-logo-row__eyebrow` | 6% | top left | 100% |  |

**Choices**

- Words: logos alone 49%, line over the logos 43%, line beside the logos 9%.

Rules: SHOW-3, HIER-3, SPACE-3, DATA-12, COMP-2, COMP-1.

## Section

`organism-section` · class `o-section`. A later band of a long page, with one point. Read 26 times on 23 pictures; 1 design systems publish it.

**Layouts**, most frequent first

| Name | Seen | Structure |
|---|---|---|
| `organism-section-words-only` | 10 | `c(c(title!, subtitle), body)` |
| `organism-section-words-only-one-button` | 5 | `r(c(title!, body), spacer, button)` |
| `organism-section-image-under-words` | 4 | `c(tag^, title!^, body^, r(box(c(icon, title, body, illustration))*))` |
| `organism-section-words-only-two-buttons` | 2 | `r(c(r(icon, eyebrow), title!, body), spacer, button-primary, button)` |

**Larger layouts: the whole block on a screen**

- `organism-section-features-grid` Abilities in a grid. Three or six small parts: a sign, a name, one sentence. Good for: six things of equal weight. Plan: `pad10(c(cols*3, cols*3))`.
- `organism-section-features-bento` Abilities in a bento. Tiles of unequal size in one box; the largest has the main ability. Good for: five to seven abilities with one lead. Plan: `pad6(r(card3(c(title:20, chart)):44, c(card3(figure), card3(list*2)):28, card3(c(pic, label:16)):28))`.
- `organism-section-text-only` Words that carry a page. One large paragraph, with nothing beside it. Good for: a belief, a reason to exist. Plan: `pad12(lbig*4)`.
- `organism-section-feature-spotlight` One ability, large. One wide picture or film of the product with a short line. Good for: the ability that sells the product. Plan: `pad6(c(cbig*1:20, film))`.
- `organism-section-how-it-works` How it works. Three or four numbered steps in a row or down a line. Good for: something new that must feel easy. Plan: `pad10(c(steps*4:26, cols*4))`.
- `organism-section-newsletter` Field for a mail. One field, one act, what will be sent and how often. Good for: people who are not ready to buy. Plan: `pad10(r(c(lbig*1:40, text*2), c(gap:26, r(field:68, btn), gap:26)))`.
- `organism-section-app-stores` Way to the app. Store buttons or a code to scan beside a picture of the phone. Good for: an app for a phone. Plan: `pad8(r(c(gap:6, lbig*2:36, text*2, r(btn, ghost, gap):26):58, phonepic:42))`.
- `organism-section-countdown` Time that runs down. Days, hours and minutes as four boxes, what begins then, one act. Good for: a launch, a sale, an event. Plan: `pad8(c(cbig*1:24, r(gap:26, card2(figure), card2(figure), card2(figure), card2(figure), gap:26):38, cbtn:24))`.
- `organism-section-case-study` One story in short. A picture, the result as a number, a link to the story. Good for: the jump to a case page. Plan: `pad8(card0(r(pic:46, pad8(c(figure:34, text*3, lbtn:24)))))`.
- `organism-section-features-alternating` Abilities in rows. One row for each, picture and words change sides. Good for: three things that need a picture. Plan: `pad6(c(r(pic, c(gap, title:16, text*4, gap)), r(c(gap, title:16, text*4, gap), pic), r(pic, c(gap, title:16, text*4, gap))))`.
- `organism-section-features-tabs` Abilities behind tabs. Names on a line or at the side; the picture changes with the name. Good for: four to six abilities in little height. Plan: `pad8(r(c(card2(label), panel2(label), panel2(label), panel2(label)):30, pic:70))`.
- `organism-section-code-and-text` Code beside words. A short piece of code at one side, what it does at the other. Good for: people who build. Plan: `pad8(r(c(gap:4, title:18, text*3, lbtn:22):42, dark5(code*8):58))`.
- `organism-section-integrations` Marks of other tools. Signs of other products round or under the own sign. Good for: it fits with what you have. Plan: `pad8(r(c(gap:6, lbig*2:34, text*2, lbtn:22):42, net:58))`.
- `organism-section-comparison` With and without. The old way at one side, the new way at the other. Good for: the gain in one look. Plan: `pad8(r(panel5(c(title:18, text*4)), card5(c(title:18, text*4))))`.
- `organism-section-call-to-action` Last call. One sentence and one act on a strong ground. Good for: the end of every page that sells. Plan: `z(blue, pad10(c(gap:8, r(gap:18, card1(gap), gap:18):22, gap:10, cbtn:30, gap)))`.

**What goes where**

| Piece | There | Usual place | At that place | Leads |
|---|---|---|---|---|
| `o-section__title` | 77% | top left | 55% | 77% |
| `o-section__body` | 73% | middle centre | 42% |  |
| `o-section__caption` | 27% | bottom left | 29% |  |
| `o-section__image-photo` | 27% | middle left | 29% |  |
| `o-section__label` | 23% | middle left | 33% | 8% |
| `o-section__button-primary` | 23% | bottom left | 50% |  |
| `o-section__button-secondary` | 23% | middle right | 50% |  |
| `o-section__eyebrow` | 19% | top left | 80% |  |
| `o-section__subtitle` | 15% | middle left | 50% |  |
| `o-section__icon` | 15% | middle left | 50% |  |
| `o-section__tag` | 15% | middle centre | 25% |  |
| `o-section__name` | 12% | top left | 33% |  |

**Choices**

- Image: words only 65%, image under the words 15%, image at the right 12%, image at the left 4%, words on the image 4%.
- Acts: none 58%, one button 31%, two buttons 8%, link 4%.

Rules: COMP-13, SHOW-3, LAY-2, LAY-11, SPACE-1, COPY-5, COMP-2, COMP-1.

