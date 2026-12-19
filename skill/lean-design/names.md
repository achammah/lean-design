# Names

One convention for everything that is designed: in design files, in folders, in code, in talk.

## The five levels

| Level | Letter | What it is | Test | Examples |
|---|---|---|---|---|
| Atom | `a` | one piece that cannot be split | take a part away and nothing is left | `atom-text-title`, `atom-button-primary` |
| Molecule | `m` | a few atoms that do one job together | it has one job | `molecule-stat`, `molecule-search-field` |
| Organism | `o` | a block with several jobs, or a set of like things | it holds molecules, or many like things | `organism-chart`, `organism-side-nav` |
| Template | `t` | how the organisms share a screen, with no content | all its words are placeholders | `template-screen-dashboard` |
| Page | `p` | a template with the content of one product | it shows real content | `page-acme-dashboard` |

The level of each component is fixed in this list, so nobody debates it. A new component takes the test above, once.

## The full name: level-component-variant

- Three pieces, lower case, joined by hyphens: `organism-chart-bars-title-top`.
- **Level:** one of the five words, in full, in the singular.
- **Component:** one noun from the list. It never holds a colour, a size or the name of a client.
- **Variant:** the layout. Its words follow the order of the choices in the component's file: the form first, then the head, then the rest. `plain` where there is nothing to add.
- A name is never used for two things. A thing never has two names.
- For a template, the component is the kind: `frame` (what stays on the screen), `arrangement` (how the blocks share the area), `screen` (its job in an app), `site` (a page of a site), `width` (what changes on a narrow window), `device` (watch, television, car).
- For a page, the component is the product and the variant is the job of the screen.

## The same name in code

| In a design file | In code | Rule |
|---|---|---|
| `organism-chart` | `o-chart` | first letter of the level, then the component |
| `organism-chart-bars-title-top` | `o-chart--bars-title-top` | two hyphens before the layout |
| a piece inside it | `o-chart__legend`, `o-chart__button-primary` | two underscores before the piece |
| a state | `o-side-nav__label--active` | two hyphens before the state, on the thing that changes |

Both forms name the same thing. Write the full name in design files, folders and plans. Write the class in HTML and CSS.

## The atoms

- **Text:** `atom-text-eyebrow` (small label over a title), `atom-text-title` (the heading of a block or page), `atom-text-scope` (period, place or part, beside a title), `atom-text-subtitle` (second line under a title or name), `atom-text-name` (the name of the one thing that a line, card or record is about), `atom-text-body` (running text), `atom-text-label` (the word of a menu line, a tab, a fact, a field or a button-like sign), `atom-text-value` (the number or word that answers a label), `atom-text-unit` (the unit of a value), `atom-text-delta` (how much up or down), `atom-text-comparison` (what a value is compared with), `atom-text-caption` (small note), `atom-text-time` (a date, an hour, an age), `atom-text-count` (how many), `atom-text-total` (the whole a value belongs to), `atom-text-price` (what it costs), `atom-text-old-price` (the price before), `atom-text-crumb` (a place above this one in a path), `atom-text-hint` (example words inside an empty field), `atom-text-help` (explains a field or a setting), `atom-text-error` (what is wrong with a field), `atom-text-shortcut` (signs of the keyboard), `atom-text-link` (words that lead somewhere), `atom-text-column-head` (the name of a table column).
- **Sign:** `atom-icon`, `atom-logo`, `atom-avatar` (the face or letters of one person or firm), `atom-avatar-group` (several faces that overlap), `atom-flag`, `atom-dot` (small coloured point for a state or a series), `atom-tag` (a word on a coloured or outlined ground), `atom-tag-set` (several tags in a row), `atom-badge` (a count or mark in a small round shape), `atom-stars`, `atom-grip` (handle to drag or resize), `atom-chevron` (arrow that says: opens or goes on), `atom-icon-close`, `atom-icon-more` (three dots), `atom-divider` (a thin line), `atom-legend` (what each colour means), `atom-callout` (a value printed at its point).
- **Image:** `atom-image-photo`, `atom-image-video`, `atom-image-map`, `atom-image-illustration` (a drawing or a 3D thing), `atom-image-qr`.
- **Plot:** `atom-plot-line`, `atom-plot-area`, `atom-plot-bars` (standing bars), `atom-plot-lying-bars`, `atom-plot-stacked-bars`, `atom-plot-ring` (donut or pie), `atom-plot-sparkline` (tiny plot with no axis), `atom-plot-heat`, `atom-plot-units` (one mark for each thing), `atom-plot-dots`, `atom-plot-funnel`, `atom-plot-time-bars` (bars on a time line), `atom-plot-flow` (lines between points or boxes), `atom-plot-radar`, `atom-plot-gauge`, `atom-plot-candles`.
- **Axis:** `atom-axis-bottom`, `atom-axis-left`, `atom-axis-right`.
- **Progress:** `atom-progress-bar`, `atom-progress-ring`.
- **Button:** `atom-button-primary` (filled button), `atom-button-secondary` (outlined, tinted or plain button with a word), `atom-button-icon` (a button that is only a sign), `atom-button-group` (several equal buttons or icon buttons), `atom-button-tab` (one word of a tab line), `atom-button-segment` (two to five joined choices), `atom-button-play`, `atom-button-pager` (page numbers or dots), `atom-button-day` (one day of a calendar grid).
- **Input:** `atom-input-select` (shows the choice, opens a list), `atom-input-search`, `atom-input-line` (box of one line), `atom-input-area` (box of several lines), `atom-input-checkbox`, `atom-input-radio`, `atom-input-switch`, `atom-input-slider`.

## The molecules and organisms

| Component | Name | Class | What it is |
|---|---|---|---|
| Stat | `molecule-stat` | `m-stat` | One number with its label and what it is compared with. |
| List item | `molecule-list-item` | `m-list-item` | One thing of a list, on one or two lines. |
| Description list | `molecule-description-list` | `m-description-list` | Short facts: a label at one side, its value at the other. |
| Progress | `molecule-progress` | `m-progress` | How far something is, against its limit. |
| Stepper | `molecule-stepper` | `m-stepper` | Where a person stands in an order. |
| Event | `molecule-event` | `m-event` | One thing with a time: in a calendar, on a time line, in a feed. |
| Legend block | `molecule-legend-block` | `m-legend-block` | A legend that stands outside its chart. |
| Card | `molecule-card` | `m-card` | One thing in a box: its image, its name, a few facts, its act. |
| Media | `molecule-media` | `m-media` | An image or video with what lies on it. |
| Player | `molecule-player` | `m-player` | Start, stop, the time gone and the time left. |
| Review | `molecule-review` | `m-review` | What a person says about a thing, with a score. |
| User | `molecule-user` | `m-user` | A small sign of a person: avatar, name, role. |
| Alert | `molecule-alert` | `m-alert` | A banner, an alert, a toast. |
| Message | `molecule-message` | `m-message` | One turn of a talk, or one letter. |
| Text block | `molecule-text-block` | `m-text-block` | A title and running text. |
| Empty state | `molecule-empty-state` | `m-empty-state` | What will stand here, and the one act that fills it. |
| Quote | `molecule-quote` | `m-quote` | The words of one person, set apart. |
| Code block | `molecule-code-block` | `m-code-block` | Lines of code or a terminal. |
| Skeleton | `molecule-skeleton` | `m-skeleton` | Grey shapes where the content will stand. |
| Button row | `molecule-button-row` | `m-button-row` | A group of buttons, one of them first. |
| Tabs | `molecule-tabs` | `m-tabs` | Parts of one place, side by side. |
| Filter bar | `molecule-filter-bar` | `m-filter-bar` | What narrows a set, and what is on. |
| Composer | `molecule-composer` | `m-composer` | The field of a talk with its tools. |
| Search field | `molecule-search-field` | `m-search-field` | One field that finds. |
| Field | `molecule-field` | `m-field` | One thing to enter or pick, with its label and its help. |
| Choice | `molecule-choice` | `m-choice` | An option to pick, with what it means. |
| Pagination | `molecule-pagination` | `m-pagination` | Goes to the next part of a set: page numbers, dots, arrows. |
| Time scrubber | `molecule-time-scrubber` | `m-time-scrubber` | A line of time with a handle that moves what is shown. |
| Upload | `molecule-upload` | `m-upload` | Where a file goes in, and how far it is. |
| Colour picker | `molecule-color-picker` | `m-color-picker` | Colours to choose from, or a field of colour. |
| Section header | `molecule-section-header` | `m-section-header` | The title line of a block, outside of a box. |
| Floating button | `molecule-floating-button` | `m-floating-button` | One act that stays over the page. |
| Breadcrumb | `molecule-breadcrumb` | `m-breadcrumb` | The path to this place. |
| Status bar | `molecule-status-bar` | `m-status-bar` | A thin line at the edge with the state of the work. |
| Logo row | `molecule-logo-row` | `m-logo-row` | Who uses it, as a row of logos. |
| Tooltip | `molecule-tooltip` | `m-tooltip` | A few words or values at the pointer. |
| List | `organism-list` | `o-list` | A titled block of list items that are not all alike, or with its own head and foot. |
| Chart | `organism-chart` | `o-chart` | One picture of the data, with its words. |
| Table | `organism-table` | `o-table` | Many records, one line each, the same facts in columns. |
| Stat row | `organism-stat-row` | `o-stat-row` | Several stats side by side, read as one line. |
| Calendar | `organism-calendar` | `o-calendar` | Days, weeks or hours as a grid. |
| Map | `organism-map` | `o-map` | Things at their place. |
| Canvas | `organism-canvas` | `o-canvas` | A free area on which a person draws, places or edits. |
| Diagram | `organism-diagram` | `o-diagram` | Boxes and lines: a process, a tree, a network. |
| Kanban board | `organism-kanban` | `o-kanban` | Columns of states, with the things of each state as cards. |
| Timeline | `organism-timeline` | `o-timeline` | Things in the order of time, along one line. |
| Tree | `organism-tree` | `o-tree` | Things inside things, with levels that open. |
| Card grid | `organism-card-grid` | `o-card-grid` | Cards of equal rank, side by side. |
| Record header | `organism-record-header` | `o-record-header` | The head of one record: a product, a company, a place. |
| Carousel | `organism-carousel` | `o-carousel` | Cards or images in a row, part of them out of view. |
| Pricing card | `organism-pricing-card` | `o-pricing-card` | A plan or an offer: its name, its price, what it holds, its act. |
| Profile | `organism-profile` | `o-profile` | A person or a firm as a whole: image, avatar, name, facts, acts. |
| Gallery | `organism-gallery` | `o-gallery` | Several images of equal weight, as a grid or a strip. |
| Feed | `organism-feed` | `o-feed` | Posts or events, the newest first. |
| Conversation | `organism-conversation` | `o-conversation` | Messages of two or more, in order. |
| Document | `organism-document` | `o-document` | A sheet as it is printed or sent: an invoice, a receipt, a letter. |
| Post | `organism-post` | `o-post` | Who, when, the words, the image, the ways to answer. |
| Accordion | `organism-accordion` | `o-accordion` | Lines that open to show their text. |
| Form | `organism-form` | `o-form` | Several fields and the act that sends them. |
| Top bar | `organism-top-bar` | `o-top-bar` | Where the person is, what they can search, who they are. |
| Side navigation | `organism-side-nav` | `o-side-nav` | The places of the product, in groups. |
| Toolbar | `organism-toolbar` | `o-toolbar` | The tools of the work, always at the same place. |
| Page header | `organism-page-header` | `o-page-header` | The name of the place with its main act. |
| Bottom navigation | `organism-bottom-nav` | `o-bottom-nav` | Three to five places, within reach of the thumb. |
| Panel | `organism-panel` | `o-panel` | A column beside the work with the facts or settings of the chosen thing. |
| Hero | `organism-hero` | `o-hero` | The first band of a site. |
| Site footer | `organism-site-footer` | `o-site-footer` | The last band of a site. |
| Section | `organism-section` | `o-section` | A later band of a long page, with one point. |
| Dialog | `organism-dialog` | `o-dialog` | A window or sheet that is open on top. |
| Popover | `organism-popover` | `o-popover` | A small card that hangs from a control. |
| Menu | `organism-menu` | `o-menu` | A list of acts or choices that dropped from a control. |
