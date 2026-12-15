# CROPS — figure-render manifest (book file · page · what it shows · principle anchored)

Render each to `/tmp/uibooks/out/crops/<ID>.png`. IDs are cited from the library docs.
Book files (in `<UI-BOOKS-DIR>` — resolve from the org's UI-books location at run time; absent → skip crop-rendering, cite page numbers only):
- LU = `lawsofux.pdf` · RU = `8724ae996f4390f885086d121a70e40a.pdf` (Refactoring UI) · KR = `Steve_Krug_Don’t_Make_Me_Think,.pdf` (PDF page numbers per extract) · AF = `alan-cooper-…about-face…wiley-2014.pdf` (printed page numbers) · DI = `Designing Interfaces …3rd Edition…(2020).pdf` · UP = `UniversalPrinciplesOfDesign.pdf`

| ID | Book | Page(s) | Shows | Anchors |
|---|---|---|---|---|
| LU-01 | LU | 5 | Fig 1-2 YouTube 2017 staged-redesign before/after | AFFORD-1 |
| LU-02 | LU | 18–20 | Table 2-1 + Fig 2-2 touch-minimums + Hoober accuracy heat map | SPACE-6 |
| LU-03 | LU | 22 | Fig 2-5/2-6 LinkedIn cramped accept/deny vs CarPlay spacing | SPACE-6, AFFORD-6 |
| LU-04 | LU | 33–34 | Fig 3-3/3-4 wall-of-text before/after chunking | GEST-5, DENS-2 |
| LU-05 | LU | 37 | Fig 3-8 Nike mega-nav >7 items, scannable | GEST-6, DENS-2 |
| LU-06 | LU | 49–50 | Fig 4-8/4-9 icon-only bar vs labeled nav | DENS-8, AFFORD-9 |
| LU-07 | LU | 81–82 | Fig 7-1/7-2 ATM layouts + beauty↔usability scatter | CRAFT-1, METH-2 |
| LU-08 | LU | 97 | Fig 8-1 two delete-confirm modals, plain vs emphasized | HIER-7, AFFORD-10 |
| LU-09 | LU | 45 | Fig 4-6 Netflix Trending/Popular weighted rows | HIER-9 |
| LU-10 | LU | 123 | Fig 10-2 Instagram skeleton screen | FEED-4 |
| LU-11 | LU | 21 | Fig 2-4 submit button adjacent to last field | AFFORD-6 |
| LU-12 | LU | 24 | Fig 2-8 macOS edge-pinned menu/dock | AFFORD-6 |
| LU-13 | LU | 44 | Fig 4-4 Google staged filter disclosure | DENS-1 |
| LU-14 | LU | 62 | Fig 5-6 Amazon priority-based link degradation | LAY-9 |
| LU-15 | LU | 69 | Fig 6-2 Uber wait-state triad sequence | FEED-2 |
| LU-16 | LU | 74 | Fig 6-6 Mailchimp live password checklist | ERR-2, FORM-6 |
| LU-17 | LU | 90 | Fig 7-6 identical-function pretty vs plain phone prototypes | CRAFT-2, METH-2 |
| LU-18 | LU | 100 | Fig 8-5 news sites isolating ONE headline via scale | HIER-8 |
| LU-19 | LU | 112 | Fig 9-3 "same as billing" checkbox | FORM-1, DENS-7 |
| LU-20 | LU | 116 | Fig 9-7 Stripe hover mega-menu | DENS-1 |
| LU-21 | LU | 126–128 | Fig 10-5/10-6/10-7 progress+ETA, optimistic comment, paced Privacy Checkup | FEED-1/3, ERR-5 |
| LU-22 | LU | 137 | Fig 11-2/11-3 goal→observation→rules framework | METH-1 |
| RU-01 | RU | 36–37 | Hierarchy before/after — only weighting changed | HIER-1 |
| RU-02 | RU | 60–62 | Button pyramid table + destructive downgrade + confirm modal | AFFORD-10 |
| RU-03 | RU | 70–74 | Arbitrary-pixel card vs 16px-multiple scale; 12–72px type scale | SPACE-2, TYPE-1 |
| RU-04 | RU | 85–90 | Sidebar %-vs-fixed across 3 widths; login-card breakpoint artifact | LAY-5 |
| RU-05 | RU | 96–99 | Ambiguous vs 2:1 grouped spacing (form/list/icon-row triad) | SPACE-4, GEST-1 |
| RU-06 | RU | 138–141 | Hex vs HSL donut + hue wheel + HSL/HSB squares | COLOR-1 |
| RU-07 | RU | 151–156 | Saturation-vs-lightness plots + muddy-olive vs warm-brown scale | COLOR-4 |
| RU-08 | RU | 173–178 | Door/cabinet light photos + raised button/inset well build-ups | DEPTH-1 |
| RU-09 | RU | 180–189 | Shadow-elevation tiers + 5-step scale + two-part shadows | DEPTH-2 |
| RU-10 | RU | 234–236 | Empty-state pair + hidden-dead-chrome discounts panel | EMPTY-1, TABLE-6 |
| RU-11 | RU | 241–246 | Dropdown/table/radio-cards "outside the box" triad | FORM-8, TABLE-4 |
| RU-12 | RU | 38–40 | Size-vs-weight tour-card pair | HIER-2 |
| RU-13 | RU | 46–47 | Active-nav de-emphasis + sidebar background removal | HIER-3 |
| RU-14 | RU | 48–52 | Label-removal profile card + folded-label pairs + heart-rate card | HIER-4 |
| RU-15 | RU | 54–55 | h1 restyled 24px→16px | HIER-5 |
| RU-16 | RU | 56–59 | Bold-glyph ink diagram + icon contrast + 2px soft border | HIER-6 |
| RU-17 | RU | 66–69 | Whitespace card pair + dense hockey-dashboard exception | SPACE-1 |
| RU-18 | RU | 76–77 | Full-width vs capped checkout panel; login card ≠ nav width | LAY-4 |
| RU-19 | RU | 92–95 | 2.5em headline mobile failure + disproportionate button padding | LAY-6 |
| RU-20 | RU | 114–120 | Measure pair + baseline-vs-center header | TYPE-3/4 |
| RU-21 | RU | 122–131 | Line-height pairs + link-color grid + alignment/justify pairs | TYPE-2/3/6 |
| RU-22 | RU | 142–147 | 5-hex garish chat UI vs full-palette rebuild + scale build-outs | COLOR-2 |
| RU-23 | RU | 158–160 | Neutral vs cool vs warm grey scales | COLOR-5 |
| RU-24 | RU | 162–165 | Contrast tables + pill flip-the-contrast + hue-rotated text | COLOR-6 |
| RU-25 | RU | 166–168 | Colorblind metric-card + donut single-hue fix | COLOR-7 |
| RU-26 | RU | 190–196 | Flat-depth lighter/darker + solid shadow + overlap/avatar-border | DEPTH-3 |
| RU-27 | RU | 202–206 | Headline-over-photo overlay/contrast/colorize/glow series | COLOR-9 |
| RU-28 | RU | 208–213 | Icon/screenshot/favicon scaling failure-fix series | CRAFT-9 |
| RU-29 | RU | 214–217 | Aspect-ratio grid fix + avatar inset-shadow fix | CRAFT-9 |
| RU-30 | RU | 220–232 | Supercharged defaults: icon lists, brand controls, accent borders, backgrounds | CRAFT-5 |
| RU-31 | RU | 238–241 | Over-bordered modal vs shadow/background/spacing alternatives | GEST-5 |
| RU-32 | RU | 20–26 | Personality pairs: serious/playful, radius trio, copy tone | CRAFT-3, COPY-4 |
| RU-33 | RU | 12–14, 28–31 | Greyscale-first sketches + choice-elimination sequence | CRAFT-4 |
| KR-01 | KR | ~107–109 | Tab "pop" active-state comparison | NAV-5 |
| KR-02 | KR | ~187 | "Report" button 4-way affordance spectrum | AFFORD-2 |
| KR-03 | KR | 186–188 | Flat-design heading/button/plain ambiguity | AFFORD-3 |
| KR-04 | KR | 97 | Persistent-navigation anatomy diagram | NAV-4 |
| KR-05 | KR | 109 | "You are here" 5-variant comparison | NAV-5 |
| KR-06 | KR | 115+ | Annotated homepage, competing content zones | DENS-6, NAV-1 |
| KR-07 | KR | ~130 | xkcd university-website Venn | DENS-6 |
| KR-08 | KR | 78–79 | 103→34 words instruction rewrite | COPY-1 |
| KR-09 | KR | 180–182 | CBS mobile pagination 4-panel tradeoff walkthrough | METH-7 |
| AF-01 | AF | 424 | Fig 17-5 title-bar icon leverage | DENS-4 |
| AF-02 | AF | 594–598 | Fig 21-4…21-9 selection controls across platforms | FORM-7, AFFORD-4 |
| AF-03 | AF | 595–596 | Fig 21-5/21-6 state-switching toggle ambiguity | AFFORD-5 |
| AF-04 | AF | 638 | Fig 21-30 stacked-tabs Options dialog | DLG-5 |
| AF-05 | AF | 640 | Fig 21-32 cascading dialogs | DLG-6 |
| AF-06 | AF | 642–650 | Fig 21-33/21-35/21-37 error+alert bad/good copy set | ERR-3 |
| AF-07 | AF | 651 | Fig 21-38 Recycle-Bin "cried wolf" confirmation | ERR-4 |
| AF-08 | AF | 426–427 | Fig 17-6/17-7 multi-stock comparison + integrated display | DATA-3/4 |
| AF-09 | AF | 331–333 | Fig 14-1 spell-check squiggle + Fig 14-2 Save dialog | ERR-7, DENS-7 |
| AF-10 | AF | 339 | Fig 14-5 inline rename | DLG-1, AFFORD-12 |
| AF-11 | AF | 303 | Fig 13-1 Magic Cap global-metaphor tyranny | DEPTH-4 |
| AF-12 | AF | 320 | Fig 13-9 static vs dynamic hinting | AFFORD-2 |
| AF-13 | AF | 284 | Fig 12-8 decor-indistinguishable-from-controls page | DENS-3 |
| AF-14 | AF | 637 | Fig 21-29 iTunes single-object tabbed dialog | DLG-2 |
| AF-15 | AF | 634 | Fig 21-27 Chrome tab-embedded progress | FEED-1 |
| AF-16 | AF | 603 | Fig 21-15 icon-differentiated lists | TABLE-1 |
| AF-17 | AF | 653 | Fig 21-39 "too little too late" print dialog | ERR-2 |
| DI-01 | DI | 436–438 | Fig 9-1…9-5 preattentive demos + 8-variable grid | DATA-1 |
| DI-02 | DI | 210, 223 | Fig 4-1 rectangles hierarchy A/B + Fig 4-19 jumbled hierarchy | HIER-1, HIER-11 |
| DI-03 | DI | 398–401 | Fig 8-9…8-13 Install button + JetBlue/Kayak/Southwest/Airbnb graded CTAs | AFFORD-10 |
| DI-04 | DI | 441–442 | Fig 9-7/9-8 alpha vs numeric sort reveals outlier | DATA-5 |
| DI-05 | DI | 493–498 | Fig 10-17/10-21 conditional hint + graduated strength meter | FORM-6 |
| DI-06 | DI | 216–217 | Fig 4-8/4-10/4-11 gridless vs gridded + margins/gutters | LAY-5, XCON-3 |
| DI-07 | DI | 218–221 | Fig 4-12…4-16 proximity/similarity/continuity/closure + Uber gaze line | GEST-1/2, HIER-11 |
| DI-08 | DI | 222 | Fig 4-17/4-18 implied lines + CTA after read-order | HIER-11 |
| DI-09 | DI | 225 | Fig 4-21 Moo.com click-to-reveal customization | DENS-1 |
| DI-10 | DI | 438–439 | Fig 9-6 redundant hue+shape scatter encoding | DATA-9 |
| DI-11 | DI | 444 | Fig 9-10 live in-context multi-filter ski map | DATA-6 |
| DI-12 | DI | 467–468 | Fig 9-26/9-27 small-multiples grids | DATA-10 |
| DI-13 | DI | 192–197 | Fig 3-53…3-57 progress maps + breadcrumbs | NAV-8, NAV-9 |
| DI-14 | DI | 204 | Fig 3-62 dock magnification + window-zoom-to-icon | FEED-5 |
| DI-15 | DI | 403 | Fig 8-14/8-15 dynamic "Undo Increase Clarity" / "Add [person]" labels | AFFORD-9 |
| DI-16 | DI | 406–407 | Fig 8-16/8-17 live filter thumbnails + configurator preview | ERR-5 |
| DI-17 | DI | 416–417 | Fig 8-24/8-25 per-operation cancel X | ERR-6 |
| DI-18 | DI | 421–424 | Fig 8-26/8-27/8-28 dynamic undo menu + history palettes | ERR-6, AFFORD-9 |
| DI-19 | DI | 427–428 | Fig 8-29/8-30 macro record + batch apply | FORM-10 |
| DI-20 | DI | 477–483 | Fig 10-1/10-5/10-6 forgiving search/date + structured 4-box code | FORM-2 |
| DI-21 | DI | 485–488 | Fig 10-9…10-12 fill-in-the-blanks builders | FORM-11 |
| DI-22 | DI | 490–496 | Fig 10-13/10-16/10-19/10-20 hints + prompts + floating label | FORM-4 |
| UP-01 | UP | 189 | More/Fewer Choices Find dialog | DENS-1 |
| UP-02 | UP | 225 | Six noisy-vs-clean chart/table pairs | DENS-3, DATA-4 |
| UP-03 | UP | 197 | Big Bend trail sign misparse + fix | GEST-1 |
| UP-04 | UP | 247 | Common-region/connecting-line + Windows Print dialog | GEST-3 |
| UP-05 | UP | 153 | Stove-knob poor/improved/good mapping trio | AFFORD-7 |
| UP-06 | UP | 221 | Serial-position graph + butterfly ballot | TABLE-3 |
| UP-07 | UP | 167 | Percentile chart on bell curve | METH-6 |
| UP-08 | UP | 209 | Rule-of-thirds Ali photos (rule + centered exception) | LAY-3 |
| UP-09 | UP | 251 | Three Mile Island visibility-failure timeline | DENS-5 |
| UP-10 | UP | 97 | Rubin vase + resort-logo stable/unstable figure placement | LAY-8 |
| UP-11 | UP | 177 | Orientation pop-out grids + 12h vs 24h clocks | GEST-7 |
| UP-12 | UP | 243 | Uncanny valley graph + mannequin series | XCON-5 |
| UP-13 | UP | 155 | Conventional vs ABS brakes mental-model diagrams | AFFORD-1 |
| UP-14 | UP | 191 | Obama logo propositional-density annotation | CRAFT-6 |
| UP-15 | UP | 57 | Bob Evans cross-location consistency photos | XCON-1 |
| UP-16 | UP | 235 | Notre Dame symmetry annotation | LAY-2 |
| UP-17 | UP | 21 | Nokia covers + TiVo refined-vs-plain menus | CRAFT-1 |
| UP-18 | UP | 181 | QWERTY vs Dvorak performance/preference | METH-4 |
| UP-19 | UP | 41 | Chunked course sidebar + phone-number chunking | GEST-5 |
| UP-20 | UP | 201 | CLI command list vs GUI Open Recent menu | AFFORD-14 |
| UP-21 | UP | 147 | 2D/3D layering diagrams + transparent overlay map | DENS-10 |
| UP-22 | UP | 231 | Civil Rights Memorial 6-element storytelling annotation | EMPTY-4 |
| UP-23 | UP | 211 | Apollo 13 CO2 adapter — satisficing under stakes | METH-4 |
| UP-24 | UP | 163 | Chair → Aeron → Balans MAYA continuum | AFFORD-1, XCON-4 |
