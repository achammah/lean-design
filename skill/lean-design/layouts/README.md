# The layout list

488 layouts in 9 parts. They merge 3,638 entries of 172 published catalogues (design systems, platform rules, books, galleries) and the reading of 962 whole screens.

A screen is one choice from several parts at the same time:

| Part | The question it answers | How many | File |
|---|---|---|---|
| Frame | What stays on the screen while the content changes | 33 | `frames.md` |
| Arrangement | How the blocks of one page share the area, whatever the page is about | 59 | `arrangements.md` |
| View | How many things of one kind are drawn together | 87 | `views.md` |
| App screen | What the person comes to the screen to do | 141 | `app-screens.md` |
| Site page | What a visitor who does not know the product reads | 28 | `site-pages.md` |
| Band | One horizontal part of a site, and the shapes it takes | 43 | `bands.md` |
| Layer | What opens on top of the page, and where it sits | 30 | `layers.md` |
| Width change | What a layout becomes when the window gets narrower | 18 | `width-changes.md` |
| Other device | Watch, widget, lock screen, television, car, headset, paper | 49 | `other-devices.md` |

## How to choose

1. Find the job of the screen in `app-screens.md` or `site-pages.md`. Its entry gives what most screens of that job take, for a phone, a tablet and a desktop.
2. Take that frame and that arrangement. Leave one only for a property of the content, and write it down.
3. For each set of things on the screen, choose one view in `views.md`. A phone screen holds at most two views, a desktop at most three.
4. Choose the phone screen on its own. `width-changes.md` says what each region becomes.
5. Choose each layer by its place in `layers.md`.
6. Write the five names into the design file: frame, screen, arrangement, views, layers.

No entry fits: say in one sentence what stands where, and which property of the content asks for it.

## How to read a plan line

| Sign | Meaning |
|---|---|
| `r(a:20, b)` | parts side by side; the number is the share of the width in per cent |
| `c(a:10, b)` | parts one above the other; the number is the share of the height |
| `g3(card*6)` | a grid of three columns with six cards |
| `z(a, b)` | b lies on top of a |
| `at[10 20 30 40](a)` | a part at 10% from the left and 20% from the top, 30% wide and 40% high |
| `card(a)` `panel(a)` `sheet(a)` `dark(a)` | a white box, a pale ground, a raised sheet, a dark ground round a part |
| `pad(a)` | air round a part |
| `list*6` | a part with six items |
| `gap` `dim` `split` | empty room, a dark layer over the page, a thin line |

## What most screens take, by job

Counted on jobs with six screens or more of one kind. The number says how many of them take it.

| Screen | Kind | Screens | Arrangement | Frame |
|---|---|---|---|---|
| Analysis of one question | desktop | 20 | Bands from summary to detail, 17 | Side menu with groups that fold, 7 |
| Article | phone | 13 | One column, 7 | Back arrow only, 7 |
| Balance with its movements | phone | 6 | One column, 6 | No menu at all, 2 |
| Board of work | desktop | 12 | Columns of equal width, 12 | Top bar, 4 |
| Calendar | desktop | 8 | Main part and side column, 4 | Side menu, 3 |
| Calendar | phone | 8 | One column, 8 | No menu at all, 3 |
| Choice among priced options | phone | 9 | One column, 6 | No menu at all, 4 |
| Day, then hour | phone | 6 | One column, 5 | Back arrow only, 3 |
| Design tool | desktop | 8 | Panels a person docks, 5 | Tools round a canvas, 7 |
| Editor of linked steps | desktop | 8 | Panels over a canvas, 5 | Icon rail, 3 |
| Files | desktop | 7 | Main part and side column, 2 | Tree as the menu, 2 |
| Follow something on its way | phone | 10 | Picture over a sheet, 7 | No menu at all, 6 |
| Form with its result beside it | desktop | 7 | Controls beside the result, 6 | No menu at all, 2 |
| Guidance | phone | 6 | Panels over a canvas, 5 | No menu at all, 6 |
| Inbox | phone | 8 | One column, 8 | Bar of places at the foot, 3 |
| Landing page | desktop | 60 | One heavy side, 21 | Site frame, 34 |
| Last look before the act | phone | 8 | One column, 6 | No menu at all, 5 |
| Library | desktop | 12 | Grid of equals, 3 | Top bar over a side menu, 4 |
| Library | phone | 16 | One column, 11 | Bar of places at the foot, 6 |
| Notes | desktop | 8 | Three panes, 5 | Side menu, 3 |
| Notices | phone | 6 | One column, 6 | No menu at all, 2 |
| Number on keys | phone | 7 | One column, 7 | No menu at all, 5 |
| Overview | desktop | 74 | Bands from summary to detail, 59 | Side menu, 28 |
| Overview | phone | 8 | One column, 4 | Two bars at the top, 3 |
| Page to look around | phone | 16 | Shelves, 11 | Bar of places at the foot, 9 |
| Page to look around | tablet | 10 | Shelves, 8 | Top bar, 6 |
| Payment | desktop | 16 | Main part and side column, 15 | Top bar, 10 |
| Pile to finish | phone | 10 | One column, 8 | Back arrow only, 5 |
| Place to try | desktop | 6 | Controls beside the result, 3 | Top bar, 2 |
| Plan of the day | phone | 11 | One column, 11 | Back arrow only, 4 |
| Portfolio | desktop | 12 | One heavy side, 7 | Site frame, 6 |
| Pricing page | desktop | 6 | Side by side, 3 | No menu at all, 4 |
| Record with a side column | desktop | 11 | Main part and side column, 9 | Side menu, 5 |
| Record with a side column | phone | 18 | One column, 15 | Back arrow only, 12 |
| Results as cards | desktop | 7 | Grid of equals, 7 | Top bar, 4 |
| Search with results | desktop | 7 | One column, 3 | Everything by typing, 4 |
| Short form | phone | 8 | One column, 6 | Back arrow only, 4 |
| Sign in beside a picture | desktop | 6 | Split screen, 5 | No menu at all, 6 |
| Start page of a person | desktop | 13 | Bands from summary to detail, 4 | Side menu, 7 |
| Start page of a person | phone | 12 | One column, 10 | Top bar, 3 |
| Talk with an assistant | desktop | 13 | Talk beside the work, 7 | Side menu, 5 |
| Talk with an assistant | phone | 7 | One column, 6 | Back arrow only, 5 |
| Talk with one or a few | phone | 10 | One column, 10 | Back arrow only, 10 |
| Text editor | phone | 9 | One column, 4 | Back arrow only, 8 |
| Trip by day | phone | 6 | Picture over a sheet, 4 | Bar of places at the foot, 3 |
| Work list of records | desktop | 29 | One column, 17 | Side menu with groups that fold, 8 |

## All names

**Frame.** Side menu; Icon rail; Rail beside a menu; Floating menu panel; Top bar; Two bars at the top; Top bar over a side menu; Menu, content and aid; Bar of places at the foot; Foot bar with a raised act; Floating capsule bar; Foot bar with a running strip; Back arrow only; Hub of places; Menu behind a button; Bar of acts at the foot; Tools round a canvas; Tabs of open items; Free windows; Trail of parents; No menu at all; Fixed act at the foot; Everything by typing; Panel inside another product; Tools that float in front; Site frame; Side menu with groups that fold; Tree as the menu; Menu at the right; Floating top bar; Bar of word menus; Title band over the content; Strip that opens panels.

**Arrangement.** One column; Narrow centred column; Split screen; Main part and side column; List and detail; List over detail; Three panes; Columns of levels; Fold-out panels; Grid of equals; Columns of equal width; Bento grid; Masonry; Bands from summary to detail; Rows and columns with a meaning; Boxed groups; Free mix of blocks; Placed on a real shape; Four quarters; One block in the middle; Centre stage; Picture from edge to edge; Panels over a canvas; Picture over a sheet; Tabs; Folding parts; Screens side by side; Long page with an index; Head that shrinks; Shelves; Rows that swap sides; One heavy side; Parts that overlap; Lead story and columns; Columns of text; One block of text; Grid of modules; Side by side; Linked pictures of one data set; Controls beside the result; Talk beside the work; Panels a person docks; Line that opens in place; One screen per point; Round a centre; Two ends of one line; Mirror round the middle; On the lines of thirds; Bands over the full width; Page that runs sideways; Order along a Z; Order along an F; Headings that tell the story; Filters on one line; Assistant beside the work; Column with parts that break out; Picture stays, words pass; Large area with a small overview; Look above, press below.

**View.** Plain lines; Lines that start with an object; Lines under sticky heads; Lines with a letter index; Lines to tick; Lines with acts behind; Log lines; Numbered lines of code; Table; Table with fixed columns; Table with groups and sums; Table with nested lines; Table whose line opens; Sheet of cells; Cross table; Matrix of ticks; Names and values; Cards; Cards as wide rows; Wall of pictures; Pictures in a pattern; Versions side by side; Two states under one divider; One thing moved through time; Shelf of spines; Panels that widen; Picture with points; Things strewn on open ground; Words by weight; Carousel; Pile of cards; One large cover; Folders and files; Faces in a row; Board of columns; Board with rows; One box per owner; Funnel; Flow of steps; Process in lanes; States with their ways; Messages between parties; Streams; Month; Week by hours; Day by hours; List by day; Year of days; People by time; Day with one column per person; Load against room; Bars on a time line; Bars with a table and links; Vertical line of events; Events on both sides of a line; Stream of posts; One post per screen; Who did what; Bubbles; Answers under answers; Ranking; Tree; Tables joined by their keys; Steps inside steps over time; Organisation chart; Mind map; Network; Boxes in boxes; Map with pins; Map and list together; Route; Coloured areas; Places in a room; Row of figures; One large chart; Small copies of one chart; Charts over one time line; Heat map; Dots on two scales; Four fields; Bars against a limit; One mark for each thing; Parts of one total; Cards to choose from; Two lists with a move between; Things in line; Pages of a set.

**App screen.** Overview; Board of blocks a person arranges; Wall of live panels; Analysis of one question; List with charts as filters; Trading screen; Report in words and pictures; Start page of a person; State of services; Plan and use; Parts and values of a design; One goal and its progress; Balance with its movements; Points and what they buy; Plan of the day; Work list of records; Pile to finish; Inbox; Notes; One letter; Board of work; Calendar; Staff schedule; Project plan; Map of things; Library; Library of starting points; Files; People; Connected services; Past orders; Notices; Log; Page of raw data; Record with a side column; Record with tabs; Record as one long page; Document with lines; Recipe or guide to follow; Product a person sets up; Profile; Product; Place; What others say; Menu to order from; Ticket or pass; Receipt; Follow something on its way; Trip by day; Route to plan; Settings; Way out of a plan; Article; Notes of a meeting; Times of a stop; Documentation; Help inside the app; Player for sound; Film with its list; One picture large; Text editor; New post or message; Free board; Design tool; Photo editor; Drawing; Film editor; Code editor; Editor of linked steps; Form builder; Slides; Place to try; Check of changes; Marks on a document; Talk with one or a few; Channels of a team; Talk with an assistant; First page of an assistant; Helpers at work; Run of a helper; Fields beside their source; Call; Meeting; Questions and answers; Page of posts; Film by film; Headlines; Short form; Long form in parts; Parts to fill in any order; Form with its result beside it; Steps with a list at the side; Steps with a line on top; One question per screen; Number on keys; Day, then hour; Choice among priced options; Basket; Lot with live bids; Payment; Last look before the act; Upload; Choice of many; Filters on a screen of their own; First picture; Welcome; First pages to swipe; Sign in, card in the middle; Sign in beside a picture; New account; Short code; Way back in; Question for a right; Plans inside the app; First steps to do; Nothing yet; Waiting; Page that failed; Page that stops the person; Done; Invite others; One thing that runs; Guidance; Panel of controls; Thing to turn; Camera; Scanner; Things placed in the room; Game; Start of a game; Room before a game; Things and figure; Tree of abilities; Talk in a game; One exercise; Story; Search with results; Search as the whole start; Page to look around; Results as cards; Results beside their map.

**Site page.** Landing page; Features page; Pricing page; Page against a rival; Page of customers; One customer story; About the company; Open jobs; Contact; Journal; Live report; Story in pictures; What is new; Help centre; Rules and safety; Event; Portfolio; Shop front; Download; Page before the product; Page with a form for one thing; Start page of a service; Directory; Appeal; Goal with rewards; Choice of who you are; Partner programme; Front page of news.

**Band.** Words in the middle; Words at the left; Words beside a picture; Words over the product; Words on a film or photo; Headline with a field; Headline with proof; Thin line of news; Title band of an inner page; Time that runs down; Names of customers; One voice, large; Wall of voices; Large numbers; Seals; One story in short; Abilities in a grid; Abilities in rows; Abilities in a bento; One ability, large; Abilities behind tabs; How it works; Code beside words; Marks of other tools; With and without; Words that carry a page; Plans; Plans line by line; Questions; Comments; Box with the sum; Articles; Portraits; Pictures; Dates on a line; Row of goods; Kinds as tiles; Map with an address; Last call; Field for a mail; Way to the app; Foot with columns; Foot in one line.

**Layer.** Dialog in the middle; Dialog that asks twice; Dialog with a form; Dialog in two halves; Layer over the whole screen; Sheet from the foot; List of acts from the foot; Panel from the side; Panel that stays beside; Tall sheet over the page; Small card at a control; Word at the pointer; Small tools at the selection; Table that drops from a field; Menu that drops; Wide menu; Menu at the pointer; Field over the page; Short message at an edge; Panel of notices; Panel of filters; Basket from the side; Picture over a dark page; Marks on the real screen; Bar for what is chosen; Small window in the corner; Question about cookies; Offer over the page; Small film that stays; Panel at the foot.

**Width change.** Fluid, then one column; Columns that drop; Another layout for each width; Small changes only; Parts that wait outside; Menu to bar at the foot; Menu that folds to icons; Rest behind more; Two panes to two screens; Side column to sheet; Table to lines; Table with fewer columns; Tabs to folding parts; Dialog to whole screen; More columns, same cards; Chart to its main facts; Half folded, on a table; Half folded, like a book.

**Other device.** Watch face with slots; One figure in a ring; Words and one act; Round buttons; Figures or a small chart; List on a watch; Turning columns; Question on a watch; What runs on a watch; Small widget; Wide widget; Large widget; Widget of buttons; Picture widget; Stack of widgets; Facts on the lock screen; Live card; Pill at the camera; Sign in the bar of the computer; Notice; Notice with a picture; Rows of films; Side menu on television; Tabs on top of television; Grid for a remote; One film on television; Seasons and episodes; Player on television; Screen on a wall; Screen in zones; Board of departures; Lines in a car; Large signs in a car; Map in a car; Cards beside the map in a car; Places in a car; One thing in a car; Sound in a car; Voice in a car; Window in the room; Thing in the room; Panels round the person; World all round; Screen on a kitchen shelf; Machine in a hall; Letter by mail; Digest by mail; Page on paper; Slide.
