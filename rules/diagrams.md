# Diagrams

Pillars: 2, 3.

---

### DIAG-1 — A diagram answers one question
**Rule.** Draw a diagram where the answer is a relation, an order, an exchange or a structure. It answers one question, its title says which, and what goes beyond goes into a second view.
**Grounding.** Outside sources, no book:
- tt-a1i/archify (Apache License): one short title, no subtitle that repeats it, and several views where all lines cross.
- Mechanism: boxes and lines show all relations with the same strength. With two questions in one drawing, no line can be left out.
**Objective test.** Read the title, then ask a stranger for the answer after one look. A title that only names the system ("Architecture") = fail. A box or a line that can go without a change of the answer goes. The count of nodes follows CRAFT-6. A list with no relation between its items is a list, never a diagram.
**✗ WRONG.** "System overview": thirty boxes and all that they ever send each other.
**✓ RIGHT.** "What happens when a payment fails": six boxes, one path, two ways back.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the drawing holds all that is known and answers nothing `[derived]`.
- **5 — THRESHOLD:** one question in the title, and every part serves its answer `[derived]`.
- **10 — ✓** the next question has its own view, one press away, with the same boxes in the same places `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): on every page that explains how something works.

### DIAG-2 — A line is followed without a guess
**Rule.** No line passes through a box that it does not join, and no two lines run on top of each other. Where a crossing cannot be avoided, the upper line has a border in the colour of the ground.
**Grounding.** Outside sources, no book:
- tt-a1i/archify (Apache License): lines never cross a strange box, ends on one side are spread evenly, and short jogs are removed.
- Mechanism: the eye follows a smooth line by itself. At a box in the way, or at a shared piece, it must guess.
**Objective test.** Follow each line with a finger from end to end. One that touches a strange box, or shares its path with another, = fail. Several lines that end on one side of a box are spread evenly over it. What belongs to one box stands right beside it, joined by one straight piece. The middle piece of a bent line is at least 16px long.
**✗ WRONG.** Three lines that enter a box at one point and leave it as one.
**✓ RIGHT.** Each line has its own place on the edge; the store stands right under the service that owns it.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a line cannot be followed from end to end `[derived]`.
- **5 — THRESHOLD:** every line is followed at the first try `[derived]`.
- **10 — ✓** no line crosses another, since the boxes stand in the order of the story `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): the first thing that makes a diagram hard.

### DIAG-3 — The usual path runs one way
**Rule.** The usual course runs in one direction, on one line of boxes. Waits, refusals, second tries and ways back stand beside it. A decision is drawn as a decision, and each line that leaves it carries its answer.
**Grounding.** Outside sources, no book:
- tt-a1i/archify (Apache License): the good path keeps one lane; waits and failures have their own; a step that asks a question is a decision.
- Mechanism: a person reads the usual case first. Exceptions mixed into it hide both.
**Objective test.** Cover all but the usual course: it reads as one straight line of steps. Each way back runs outside of that line. Each box whose words end in a question mark has two named lines out of it or more. A second try that only a note mentions = fail: it is drawn.
**✗ WRONG.** Success, refusal and second try in one zigzag.
**✓ RIGHT.** Order, pay, ship on one line; "card refused" below it, with a line back to "pay".
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the usual case cannot be told from the exceptions `[derived]`.
- **5 — THRESHOLD:** the usual course is one line, the exceptions stand beside it, and each decision names its answers `[derived]`.
- **10 — ✓** a person tells the usual case after one look, and each exception from its own place `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): for a process, a state or an exchange.

### DIAG-4 — Each mark has one meaning, and the key holds what is drawn
**Rule.** The style of a line and the sign at its end tell the kind of relation; the words on it name what moves. The key holds the kinds that are drawn and no other. At most 2 parts carry emphasis.
**Grounding.** Outside sources, no book:
- tt-a1i/archify (Apache License): a key lists only what is drawn, a label names the thing that moves, and colour means change where the drawing shows a change.
- Mechanism: a person learns each mark once. A mark with two meanings, or a key with absent kinds, makes them learn in vain.
**Objective test.** List each line style, end sign and colour with its meaning: one meaning each. Compare the key with the drawing: the same set. Read the words on each line: a thing ("invoice", "stock level"), never only "sends" or "uses". In a view that shows a change, colour means change alone, and what was removed stays in its place as a pale outline.
**✗ WRONG.** Dashed lines for "later" on the left side and for "optional" on the right.
**✓ RIGHT.** Dashed for what nobody waits for; the key says so; the words on the line read "receipt".
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a mark has two meanings, or the key names what is not drawn `[derived]`.
- **5 — THRESHOLD:** each mark has one meaning, each line names what moves, and the key matches the drawing `[derived]`.
- **10 — ✓** the drawing is understood with no key at all `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** low (1): the finish of a diagram that already answers its question.
