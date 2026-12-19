# Component layouts

1095 layouts of 71 components: the ways to place the pieces inside a chart, a card, a table, a form. They come from 9,985 components of 2,344 pictures (real products, templates, component libraries) and from 44 published design systems, written down piece by piece.

The screen comes first: `../layouts/README.md` says which organisms a screen holds. This list says how each of them is built. Names: `../names.md`.

## How to choose

1. For each organism and molecule of the screen, open its file.
2. Compare its layouts. Take the one that holds your data; among several, the most frequent one.
3. Read "What goes where". Those are the places that people know.
4. Write the name into the design file, for example `organism-chart-bars-figure-top`.
5. No layout holds your data: draw your own, and write what the usual ones fail to hold.
6. Two layouts of one component on one screen need two jobs, never two moods.

The count says what people are used to. It does not say what is best: the rules decide between two usual ones.

## The files

| Group | Components | File |
|---|---|---|
| Data | list, chart, stat, table, list item, stat row, description list, calendar, map, progress, stepper, canvas, event, diagram, kanban board, timeline, legend block, tree | `data.md` |
| Things and people | card, media, card grid, record header, carousel, pricing card, profile, gallery, player, review, user | `things-and-people.md` |
| Words | alert, message, text block, empty state, feed, conversation, quote, document, code block, post, accordion, skeleton | `words.md` |
| Entering and choosing | button row, tabs, form, filter bar, composer, search field, field, choice, pagination, time scrubber, upload, colour picker | `entering-and-choosing.md` |
| Frame | top bar, side navigation, toolbar, page header, section header, bottom navigation, floating button, breadcrumb, status bar, panel | `frame.md` |
| Sites | hero, site footer, logo row, section | `sites.md` |
| Overlays | dialog, popover, menu, tooltip | `overlays.md` |

## How to read a structure

| Sign | Meaning |
|---|---|
| `c(a, b)` | b stands under a |
| `r(a, b)` | b stands at the right of a |
| `spacer` | pushes apart: what follows goes to the right end |
| `z(a, b@br)` | b lies on a, at the bottom right (t, m, b for the height; l, m, r for the side) |
| `x*` | several like ones |
| `g3(x*)` | a grid of three columns |
| `box(...)` | an inner box with its own border or ground |
| `!` | the strongest piece: one in each component |
| `>` and `^` | set to the right edge; centred |
