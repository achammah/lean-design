# Showcase Pages

Pillars: 1, 3.

---

### SHOW-1 — The first screen works and says one thing
**Rule.** The first screen of a showcase page holds the visitor's main action in working form and leaves one nameable thing.
**Grounding.**
- heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky: the main task starts on the first screen; the top bar holds one filled button; no large empty band.
- pbakaus/impeccable (Apache-2.0): a visitor names what the page offers after the first screen.
- Leonxlnx/taste-skill (MIT): the first screen holds one hard fact; the hero holds few actions; a phone action bar never repeats an action already on screen.
**Objective test.** (a) The main task (search, slots, add to cart) can start in the first viewport; a "Learn more" where a form belongs = fail. (b) After one viewport a reader names one thing, not a mood; NAV-1 asks the same of a home hero. (c) The first screen holds one hard fact: a number, a place, a price or a date. (d) The hero holds one primary action and at most one secondary action. (e) The top bar holds one filled button; "Log in" is a text link. (f) At 1440x900, no empty band takes more than 25% of the height. (g) A fixed phone action bar appears only once the page's own copy of that action has scrolled away.
**✗ WRONG.** A hero of a slogan, three buttons and a "Learn more".
**✓ RIGHT.** A hero with the booking form, "From €19 a night" and one button.
**Crop.** none (a check of the first viewport of a live page).
**Score — grounded ladder (0→10).**
- **0** — the first viewport offers no working start of the main task, and the hero holds ≥3 actions *(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky; Leonxlnx/taste-skill)*.
- **5 — THRESHOLD:** the main task starts in the first viewport, the hero holds one primary and at most one secondary action, one hard fact shows, and no empty band exceeds 25% of the height *(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky; Leonxlnx/taste-skill)*.
- **10** — + a cold reader names the one thing after one viewport, the top bar holds one filled button, and a phone action bar waits until the page's own copy has scrolled away *(source: pbakaus/impeccable; heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky; Leonxlnx/taste-skill)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. N/A on an app screen.
**Weight.** high (3): the first screen decides whether a visitor stays, in every look.

### SHOW-2 — Hero composition
**Rule.** A hero with a visual gives it half the width or more, centres text on it, and puts scene text on the calm part.
**Grounding.**
- heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky: a split hero gives the visual real width and centres the text block on it; text over a scene sits on its calm part.
- pbakaus/impeccable (Apache-2.0): a multi-column opening keeps its columns of similar length.
- Conflict K44: unslop's centring stands for a split hero; a ban on vertical centring is one house style and is not taken.
**Objective test.** (a) A split hero gives the visual half the width or more, or stacks the text above a large product view; a small visual under a centred stack = flag. A hero led by text alone, with no visual, passes. (b) In a split, the centre of the text block sits within 5% of the hero height of the visual's centre. (c) In a full-bleed scene the text sits on the calm part, above the middle. (d) In a multi-column opening, no column runs far past the fold while its sibling ends inside it.
**✗ WRONG.** A centred headline, two buttons and a thumbnail screenshot below.
**✓ RIGHT.** Text on the left and a large product view on the right; or a quiet centred text hero with no picture.
**Crop.** none (a check of the hero of a live page).
**Score — grounded ladder (0→10).**
- **0** — a thumbnail visual under a centred stack, or text set on the busy part of a scene *(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky)*.
- **5 — THRESHOLD:** the visual takes half the width or more, or sits large under stacked text; split text centres within 5% of the hero height; scene text sits on the calm part *(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky)*.
- **10** — + no column of a multi-column opening runs far past the fold while a sibling ends inside it *(source: pbakaus/impeccable)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. A hero with no visual passes this rule. N/A on an app screen.
**Weight.** med (2): a weak hero costs a showcase page attention, not function.

### SHOW-3 — A long page has pacing and proof
**Rule.** A long showcase page alternates dense and quiet bands, shows what each heading promises, and ends on a real close.
**Grounding.**
- pbakaus/impeccable (Apache-2.0): a long page alternates dense and quiet bands and ends on a close; an article keeps one reading path; a themed look keeps its function.
- Leonxlnx/taste-skill (MIT): every promise in a heading is shown in a picture; only a price list, an FAQ, a specs table or a form goes without one.
**Objective test.** (a) Two dense bands in a row with no quiet band between = flag. (b) The last viewport holds a primary action or a summary, not footer links alone. (c) Each heading's claim has a picture or a live example on the same screen. (d) A section shows the real thing; only a price list, an FAQ, a specs table or a form goes without a picture, and two such sections never touch. (e) An article keeps one reading path, with related links in one block at the end. (f) A world look still lets its navigation, text and actions work. (g) An object look keeps the object's real form: a book opens to two pages, never three.
**✗ WRONG.** A page of eight dense feature grids that ends in a footer.
**✓ RIGHT.** Grids broken by a quiet quote band, ending on "Start free".
**Crop.** none (a check of a full-page scroll).
**Score — grounded ladder (0→10).**
- **0** — ≥3 dense bands in a row, and the page ends on footer links alone *(source: pbakaus/impeccable)*.
- **5 — THRESHOLD:** no two dense bands touch, every heading's claim is shown on its screen, and the last viewport holds a primary action or a summary *(source: pbakaus/impeccable; Leonxlnx/taste-skill)*.
- **10** — + only a price list, an FAQ, a specs table or a form goes without a picture and no two such touch; an article keeps one path; a world or object look keeps its navigation and its real form *(source: Leonxlnx/taste-skill; pbakaus/impeccable)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. N/A on an app screen and on a page of one screen.
**Weight.** med (2): pacing and proof keep a visitor reading; a lapse costs attention, not function.
