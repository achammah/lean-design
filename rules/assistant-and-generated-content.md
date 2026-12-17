# Assistant and Generated Content

Pillars: 2, 4.

---

### GEN-1 — Each generated claim opens its source
**Rule.** A figure, a name or a claim that a model wrote carries a mark that opens its source: the line of the document, the record or the run. A claim with no source says so in words.
**Grounding.** Outside sources, no book:
- Two published component studies: a small chip after each claim opens the cited line, and a line joins each extracted value to the words it came from.
- nextlevelbuilder/ui-ux-pro-max-skill (MIT): text and pictures made by a model are named as such.
- Mechanism: a fluent sentence reads as true. Only the source lets a person check it, and a check that costs a search is not made.
**Objective test.** Take five claims of the screen. Each opens its source in 1 press, with the exact words marked. A value taken from a document stands beside the words it came from, and a field with no match says "not in the document" and shows no guess. Where a reader could take the text for the work of a person, one quiet line says that a model wrote it.
**✗ WRONG.** A summary of a contract with three dates and no way to see where they stand in it.
**✓ RIGHT.** Each date ends with a small chip; a press shows the page with the sentence marked; the missing date reads "not in the document".
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a claim of a model with no source and no word about it `[derived]`.
- **5 — THRESHOLD:** every figure, name and date opens its source in one press, and what has none says so `[derived]`.
- **10 — ✓** the reader checks a claim without leaving the text, and a correction there changes the record `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3): on every screen that shows the work of a model.

### GEN-2 — A running answer never moves the reader
**Rule.** While an answer is written, the screen follows its end only as long as the reader is at the end. The first scroll up stops it, and one button leads back to the newest line.
**Grounding.** Outside sources, no book:
- shadcn-ui/ui (MIT): a thread follows its newest text, lets go at the first scroll up, and shows the way back only then.
- Mechanism: text that moves under the eyes cannot be read. FEED-8 rules how the words land; this rule rules where the reader stands.
**Objective test.** Ask for a long answer and scroll up in the middle of it: the text stands still under the eyes. A button to the newest line appears, and only then. Open an old thread: it stands at its end in the first frame, with no visible run down. The own message that started the answer stays in view at its start.
**✗ WRONG.** The page jumps to the last line at each new word.
**✓ RIGHT.** The reader scrolls up, the text stays; "Newest" appears at the foot.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the reader is pulled to the end against their scroll `[derived]`.
- **5 — THRESHOLD:** the screen lets go at the first scroll up and offers one way back `[derived]`.
- **10 — ✓** the place of reading is kept too when the answer ends, or when the reader comes back to the thread `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): on every thread or log that grows while it is read.

### GEN-3 — An act of the machine waits as one card
**Rule.** An act that a model proposes waits in one card of its own: what will happen, to whom, how much, and from where. Both answers stand in the card, the button names the act, and the card turns into its own result.
**Grounding.** Outside sources, no book:
- A published component study: a payment card says payee, sum and account in one sentence, and the account is changed in place.
- shadcn-ui/ui (MIT): an approval that waits stands outside the list of finished steps, with both answers.
- Mechanism: the person answers for the act, so the person must see all of it at the moment of the yes. ERR-5 rules the weight of the step, DATA-13 the problem with its act.
**Objective test.** Find an act that waits. Cover the rest of the screen: the card alone tells what will happen, to whom, how much and from where. The button says the act and its object (AFFORD-9). After the yes the same card shows the result; after the no it says what did not happen. A waiting act drawn as one more line among the steps that ran = fail.
**✗ WRONG.** A line "Waiting for approval" in a log, with the details behind a link.
**✓ RIGHT.** "Send the reminder to North Shop at nine?", the text of the reminder, "Not now" and "Send at nine".
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** the person says yes to an act whose object or sum is not in view `[derived]`.
- **5 — THRESHOLD:** one card holds the act, its object, its size and both answers `[derived]`.
- **10 — ✓** what can be changed is changed inside the card, and the result stands where the question stood `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3): a yes given blind is the worst fault of an assistant.
