"""Subject: copy-and-language. Code counts the words and marks on one screen; the decision model judges them."""
import re
from collections import Counter

from .typography import A, ancestors, at_most, between, fact, fmt, limit, sentences, texts, words, worst_first

LABEL_KINDS = ("label", "column-head", "tab", "title", "section-header", "tag", "crumb", "subtitle", "eyebrow", "segment")
HEADING_KINDS = ("title", "section-header")
INSTRUCTION_KINDS = ("help", "hint", "body", "subtitle")


def plain_words(text):
    """Words of a label with the figures, amounts and durations left out."""
    return [w for w in re.findall(r"\S+", text or "") if not re.search(r"\d", w) and re.search(r"\w", w)]


def sentence_like(e, most):
    t = e.text.strip()
    return len(plain_words(t)) > most or (t.endswith(".") and len(words(t)) >= 2 and "..." not in t)


def clip(t, n=40):
    return t if len(t) <= n else t[:n - 1] + "…"


# ---------------------------------------------------------------- COPY-1
def facts_copy_1(s):
    out = []
    most = limit("COPY-8", "copyLabelWordsMax", 3, "hi")
    L = [e for e in texts(s, *LABEL_KINDS) if not e.ink.lines > 1]
    if L:
        bad = [e for e in L if sentence_like(e, most)]
        out.append(fact("Labels and headings written as sentences: %d of %d" % (len(bad), len(L)), "none", not bad,
                        [e.id for e in bad], "words", len(bad), (None, 0), "labels"))
    rep_most = limit("COPY-1", "copyRepeatedStringFail", 3, "lo") - 1
    T = [e for e in texts(s) if not re.fullmatch(r"[\d\s.,%$€£+\-−]*", e.text)]
    def box_of(e):
        return next((a.id for a in ancestors(s, e) if a.level != "atom"), "")
    c = Counter((box_of(e), e.text.strip().lower()) for e in T)
    if c:
        (home, top), n = c.most_common(1)[0]
        out.append(fact("Most repeated text in one box: \"%s\" %d times" % (clip(top, 30), n), at_most(rep_most, "times"), n <= rep_most,
                        [e.id for e in T if e.text.strip().lower() == top and box_of(e) == home], "remove", n, (None, rep_most), "times"))
    ins_most = limit("COPY-1", "copyInstructionSentencesMax", 1, "hi")
    I = [e for e in texts(s, "help", "hint") if words(e.text)]
    if I:
        top = max(I, key=lambda e: len(sentences(e.text)))
        out.append(fact("Instruction lines: %d, the longest has %d sentences, %d words"
                        % (len(I), len(sentences(top.text)), len(words(top.text))), at_most(ins_most, "sentence"),
                        len(sentences(top.text)) <= ins_most, worst_first([(-len(sentences(e.text)), e) for e in I]),
                        "words", len(sentences(top.text)), (None, ins_most), "sentences"))
    echo_least = limit("COPY-1", "echoShare", 0.5, "lo")
    echo = []
    for h in texts(s, *HEADING_KINDS):
        below = [e for e in texts(s) if e is not h and 0 <= e.box[1] - h.box[3] <= 2 * h.h and abs(e.box[0] - h.box[0]) <= 8]
        if below:
            a, b = set(w.lower() for w in words(h.text)), set(w.lower() for w in words(below[0].text))
            if a and b and len(a & b) / len(a | b) >= echo_least:
                echo.append(h)
    heads = texts(s, *HEADING_KINDS)
    if heads:
        out.append(fact("Headings repeated by the line under them: %d of %d" % (len(echo), len(heads)), "none", not echo,
                        [e.id for e in echo], "remove", len(echo), (None, 0), "lines"))
    return out


# ---------------------------------------------------------------- COPY-2
def facts_copy_2(s):
    T = texts(s)
    if not T:
        return []
    anchors = [e for e in T if e.kind in ("title", "section-header", "link", "subtitle") or (e.ink.weight >= 600 and e.ink.lines == 1)]
    a, total = sum(len(words(e.text)) for e in anchors), sum(len(words(e.text)) for e in T)
    return [fact("Words in headings, bold and links: %d of %d" % (a, total), "", None, [e.id for e in anchors][:12],
                 "weight", a, None, "words")]


# ---------------------------------------------------------------- COPY-3
LEAK = re.compile(r"\b[a-z]+_[a-z0-9_]+\b|\.(?:tmp|bak|dat|cfg)\b|\b(?:null|undefined|NaN)\b|\b[A-Z][A-Z0-9]*_[A-Z0-9_]+\b|\b[0-9a-f]{8}-[0-9a-f]{4}-")
NUMBER_WORD = re.compile(r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|fifty|hundred)\s+[a-z]{3,}s\b", re.I)


def facts_copy_3(s):
    out = []
    T = texts(s)
    if not T:
        return []
    leaks = [e for e in T if LEAK.search(e.text) and e.kind not in ("code-block",)]
    f0 = fact("Internal words visible: %d" % len(leaks), "none", not leaks, [e.id for e in leaks], "words", len(leaks), (None, 0), "texts")
    f0.now = ", ".join("\u201c%s\u201d" % LEAK.search(e.text).group(0) for e in leaks[:3]) if leaks else 0  # the system words themselves, to be quoted
    out.append(f0)
    dots = [e for e in T if "..." in e.text]
    out.append(fact("Three dots instead of the ellipsis character: %d" % len(dots), "none", not dots, [e.id for e in dots],
                    "words", len(dots), (None, 0), "texts"))
    spelled = [e for e in T if NUMBER_WORD.search(e.text) and e.kind not in ("body", "help") and len(words(e.text)) <= 6]
    out.append(fact("Counts written as words before a noun: %d" % len(spelled), "none", not spelled, [e.id for e in spelled],
                    "words", len(spelled), (None, 0), "texts"))
    most = limit("COPY-3", "copyHeadingWords", 6, "hi")
    H = [e for e in texts(s, *HEADING_KINDS)]
    if H:
        bad = [e for e in H if len(words(e.text)) > most or e.text.strip().endswith(("?", ":"))]
        out.append(fact("Section headings that are long, a question or a colon heading: %d of %d" % (len(bad), len(H)),
                        at_most(most, "words") + ", no question, no colon", not bad, [e.id for e in bad],
                        "words", len(bad), (None, 0), "headings"))
    return out


# ---------------------------------------------------------------- COPY-4
def title_cased(e):
    """A label in Title Case (every word after the first that is longer than 2 letters starts with a capital; an acronym is none) or in capitals
    (a word of 4 letters or more, the whole text upper case: "MRR" is an acronym, "OVERVIEW" shouts)."""
    rest = [x for x in words(e.text)[1:] if len(x) > 2 and not x.isupper()]
    if rest and all(x[0].isupper() for x in rest) and not e.text.isupper():
        return True
    return e.kind != "column-head" and e.text.isupper() and any(len(x) >= 4 and x.isalpha() for x in words(e.text))


def facts_copy_4(s):
    out = []
    T = texts(s)
    if not T:
        return []
    shout = [e for e in T if "!" in e.text]
    risky = [e for e in shout if e.kind == "error" or re.search(r"\d|[$€£]", e.text)]
    out.append(fact("Texts with an exclamation mark: %d, %d on errors or money" % (len(shout), len(risky)),
                    "none on errors, money, forms or done states", not risky, [e.id for e in risky] + [e.id for e in shout],
                    "words", len(shout), (None, 0), "texts"))
    caps = [e for e in texts(s, "label", "title", "section-header", "tab", "button", "button-primary") if title_cased(e)]
    out.append(fact("Labels in Title Case or capitals: %d" % len(caps), "none", not caps, [e.id for e in caps], "words", len(caps), (None, 0), "labels"))
    ended = [e for e in texts(s, "label", "button", "button-primary", "caption", "tab", "tag", "value", "name")
             if e.text.strip().endswith(".") and not e.text.strip().endswith("...") and e.text.count(".") == 1 and len(words(e.text)) <= 8]
    out.append(fact("Short labels ending in a full stop: %d" % len(ended), "none", not ended, [e.id for e in ended], "words", len(ended), (None, 0), "labels"))
    my = [e for e in T if re.search(r"\bmy\b", e.text, re.I)]
    your = [e for e in T if re.search(r"\byour\b", e.text, re.I)]
    mix = bool(my and your)
    out.append(fact("Person: my %d, your %d" % (len(my), len(your)), "one person only", not mix, [e.id for e in my + your],
                    "words", min(len(my), len(your)), (None, 0), "texts"))
    return out


# ---------------------------------------------------------------- COPY-5
def facts_copy_5(s):
    least, most = limit("COPY-5", "copyTaglineWordsOuter", 4, "lo"), limit("COPY-5", "copyTaglineWordsOuter", 12, "hi")
    H = texts(s, "title")
    if not H:
        return []
    top = max(H, key=lambda e: e.ink.size)
    n = len(words(top.text))
    return [fact("Main heading: %d words" % n, between(least, most, "words"), least <= n <= most, [top.id], "words", n, (least, most), "words")]


# ---------------------------------------------------------------- COPY-6
def facts_copy_6(s):
    out = []
    L = texts(s, "label", "tab", "title", "section-header", "crumb", "name", "subtitle", "segment")
    zero = [e for e in L if re.match(r"^\s*0\d\b", e.text)]
    steps = [e for e in L if re.match(r"^\s*(?:step\s*\d|\d{1,2}[.)]\s)", e.text, re.I) and e not in zero]
    if L:
        out.append(fact("Labels with a zero-padded counter: %d" % len(zero), "none", not zero, [e.id for e in zero], "remove", len(zero), (None, 0), "labels"))
        out.append(fact("Labels that start with a step or a number: %d" % len(steps), "", None, [e.id for e in steps], "remove", len(steps), None, "labels"))
    return out


# ---------------------------------------------------------------- COPY-7
SALES = ("delve", "seamless", "robust", "elevate", "empower", "unlock", "leverage", "powerful", "world-class", "cutting-edge",
         "next-generation", "game-changing", "holistic", "streamline", "supercharge", "magic", "revolutioni[sz]e", "ai-powered",
         "underscore", "pivotal", "tapestry", "testament", "realm", "embark", "beacon", "multifaceted", "paradigm", "myriad",
         "plethora", "meticulous", "intricate", "interplay", "garner", "boasts", "load-bearing", "data-driven")
SALES_RE = re.compile(r"\b(?:%s)\w*" % "|".join(SALES), re.I)
STOCK = re.compile(r"fast-paced world|look no further|made simple|at your fingertips|gone are the days|whether you['’]re|let['’]s dive in|"
                   r"in conclusion|the future of \w+ is here|it['’]s not (?:just )?[\w ]{1,24}, it['’]s|not an? [\w ]{1,20}\. an? |\bthe result\?", re.I)
LONG_DASH = re.compile(r"\s[—–]\s|\w[—]\w")


def facts_copy_7(s):
    T = texts(s)
    if not T:
        return []
    most_sales, most_dash, most_set = (limit("COPY-7", "copySalesWords", 0, "hi"), limit("COPY-7", "copyLongDashes", 0, "hi"),
                                       limit("COPY-7", "copySetPhrases", 0, "hi"))
    sales = [e for e in T if SALES_RE.search(e.text)]
    dash = [e for e in T if LONG_DASH.search(e.text)]
    stock = [e for e in T if STOCK.search(e.text)]
    first = SALES_RE.search(sales[0].text).group(0) if sales else ""
    return [
        fact("Sales words found: %d%s" % (len(sales), (" (" + first + ")") if first else ""), at_most(most_sales, "texts"), len(sales) <= most_sales,
             [e.id for e in sales], "words", len(sales), (None, most_sales), "texts"),
        fact("Long dashes between words: %d" % len(dash), at_most(most_dash, "texts"), len(dash) <= most_dash, [e.id for e in dash],
             "words", len(dash), (None, most_dash), "texts"),
        fact("Stock phrases and set contrasts: %d" % len(stock), at_most(most_set, "texts"), len(stock) <= most_set, [e.id for e in stock],
             "words", len(stock), (None, most_set), "texts")]


# ---------------------------------------------------------------- COPY-8
def facts_copy_8(s):
    most = limit("COPY-8", "copyLabelWordsMax", 3, "hi")
    L = [e for e in texts(s, *LABEL_KINDS, "count", "delta") if e.kind not in ("subtitle",) and e.ink.lines == 1]
    if not L:
        return []
    bad = [e for e in L if sentence_like(e, most)]
    return [fact("Labels and headings that read as a sentence: %d of %d" % (len(bad), len(L)),
                 at_most(most, "words") + " beside a figure, no full stop", not bad,
                 worst_first([(-len(plain_words(e.text)), e) for e in bad]), "words", len(bad), (None, 0), "labels")]


RULES = {
    "COPY-1": {
        "seen": "still", "about": (), "say": "Labels are short names, and nothing on the screen is said twice.",
        "ask": [
            A("names", "Does every title, column head and field label name its thing in a few words?", "Labels are short names.",
              "A full sentence stands where a label belongs.", "Cut sentences down to names", "At {at}, the label reads as a full sentence.",
              "A full sentence stands where a label belongs.", "Cut {at} to a name of a few words.", "Every label is a short name",
              "Sentences in labels slow down scanning.", ("Labels and headings written",)),
            A("repeat", "Is each text shown only once inside a box?", "Nothing repeats inside a box.",
              "The same text appears three times in one box.", "Show each text once per box",
              "The same text appears {now} in one box: {at}.", "The same text appears again and again in one box.",
              "On {at}: keep the text once in the box. Delete the other copies.", "Each text appears once per box",
              "Repeated words add noise and hide what is different.", ("Most repeated",)),
            A("echo", "Does each heading say something that the line under it does not repeat?", "The line under a heading adds a fact.",
              "The line under a heading says the same thing again.", "Delete lines that repeat their heading",
              "At {at}, the line under the heading says the same thing.", "A line under a heading repeats the heading.",
              "Delete the line under {at}, or give it a new fact.", "Each line under a heading adds a fact",
              "A line that repeats its heading costs reading time and gives nothing.", ("Headings repeated",)),
            A("blurb", "Does the screen open on its content, with no welcome blurb or how-to paragraph?", "The content starts at once.",
              "A welcome blurb or a how-to paragraph comes first.", "Cut welcome blurbs and how-to text",
              "At {at}, the instruction runs to {now}.", "A welcome blurb or a how-to paragraph comes first.",
              "Cut {at} to one short sentence, or delete it if the screen explains itself.", "The screen starts on its content",
              "People skip long instructions, so the screen must explain itself.", ("Instruction lines",))],
        "facts": facts_copy_1, "fix": "Cut {at} to a short name", "kept": "Short names, nothing said twice"},
    "COPY-2": {
        "seen": "still", "about": (), "say": "Key facts stand out as headings, bold words or links, so a quick scan finds them.",
        "ask": [A("scan", "Could someone finish the main task by reading only the headings, bold words and links?",
                  "The key facts stand out as headings, bold words or links.", "A key fact is buried in plain running text.",
                  "Lift the key fact into a heading", "A key fact is buried in running text.", "A key fact is buried in running text.",
                  "Move the key fact into a heading, a bold phrase or a link.", "The key facts show when scanning",
                  "People scan a screen in seconds and miss facts hidden in text.")],
        "facts": facts_copy_2, "fix": "Lift the key fact of {at} into a heading", "kept": "The task reads from the headings"},
    "COPY-3": {
        "seen": "still", "about": (), "say": "The wording is plain: customer words, digits for counts, short headings, honest statuses.",
        "ask": [
            A("plain", "Is the wording free of internal names, codes and file names?", "Words come from the task, never from the system.",
              "System words, codes or file names show.", "Replace system words with plain ones",
              "At {at}, the text shows an internal name or code.", "System words, codes or file names show.",
              "Replace {now} in {at} with a word for what the person does or sees.", "No system words on the screen",
              "People do not know system terms and cannot act on them.", ("Internal words",)),
            A("dots", "Does every loading label end with the ellipsis character, not three dots?", "Loading labels end with the ellipsis character.",
              "A label ends with three plain dots.", "Use the ellipsis character",
              "At {at}, the label ends with three plain dots.", "A label ends with three plain dots.",
              "Replace the three dots in {at} with the single ellipsis character.", "Working labels end with the ellipsis character",
              "Three dots are three characters and break the line in the wrong place.", ("Three dots",)),
            A("digits", "Is every count next to a noun written as a digit?", "Counts are digits, such as 8 invoices.",
              "A count is spelled out, such as eight invoices.", "Write counts as digits",
              "At {at}, a count is spelled out in words.", "A count is spelled out in words.",
              "Write the count in {at} as a digit.", "Every count is a digit", "Digits are found faster than words when people scan.",
              ("Counts written",)),
            A("heads", "Does each section heading name a thing in a few words, never a question?", "Headings are short names or plain claims.",
              "A heading is long, a question or ends with a colon.", "Shorten section headings",
              "At {at}, the heading is long, a question or a colon heading.", "A heading is long, a question or a colon heading.",
              "Rewrite {at} as a short name of the thing, or a plain claim.", "Headings are short names",
              "Long or question headings are slow to scan.", ("Section headings",)),
            A("status", "Does each status say whether it is in progress, done, failed or partial?", "A partial result gives both counts.",
              "A status says done while some of the work failed.", "Say what happened in each status",
              "A status hides that some of the work failed.", "A status hides that some of the work failed.",
              "Say done, failed or partial in each status. For partial, give both counts, such as 7 of 10 imported.",
              "Each status tells what really happened", "A status that says done too early makes people trust a failed job.")],
        "facts": facts_copy_3, "fix": "Rewrite {at} in the person's words", "kept": "Plain words, no system words"},
    "COPY-4": {
        "seen": "still", "about": (), "say": "The text keeps one calm voice: flat errors, sentence-case labels, no blame, one name each.",
        "ask": [
            A("serious", "Are errors, money and done states free of exclamation marks, jokes and emoji?", "Serious messages are flat and calm.",
              "An error, a payment or a done state carries an exclamation or a joke.", "Keep serious messages flat",
              "At {at}, a serious message has an exclamation mark.", "A serious message carries an exclamation mark, a joke or an emoji.",
              "Remove the exclamation mark from {at}. State the fact flat.", "Serious messages are flat",
              "A joke on a failed payment feels like mockery.", ("Texts with an exclamation",)),
            A("case", "Are labels and headings in sentence case, with no Title Case or capitals?", "Only the first word has a capital.",
              "Labels use Title Case or capitals.", "Set labels in sentence case", "At {at}, the label is in Title Case or capitals.",
              "Labels use Title Case or capitals.", "Set {at} in sentence case: only the first word has a capital.", "Labels use sentence case",
              "Title Case looks like shouting and mixes styles.", ("Labels in Title",)),
            A("stop", "Do short labels and buttons end without a full stop?", "One-clause labels have no full stop.",
              "A short label ends with a full stop.", "Remove full stops after short labels", "At {at}, the label ends with a full stop.",
              "A short label ends with a full stop.", "Remove the full stop at the end of {at}.", "Short labels end without a full stop",
              "A full stop on a button looks like leftover prose.", ("Short labels ending",)),
            A("person", "Does the screen speak of the person in one way, my or your, not both?", "One person throughout.",
              "My and your are mixed.", "Use my or your, not both", "The screen says both my and your: {at}.", "The screen says both my and your.",
              "Use your in {at}, as on the rest of the screen.", "One way of speaking to the person",
              "Mixed my and your make the screen sound like two different products.", ("Person:",)),
            A("blame", "Do errors avoid naming a mistake of the person?", "Errors say what to do next.",
              "An error says the person got it wrong.", "Do not blame the person in errors",
              "An error says the person got it wrong.", "An error says the person got it wrong.",
              "Say what happened and what to do next. Drop words like invalid or you entered.", "Errors say what to do next",
              "Blame makes people feel stupid and leave."),
            A("names", "Does the screen call each thing by one name?", "Search says Search and one thing has one name.",
              "One thing has two names, or a standard action has a clever one.", "Give each thing one name",
              "One thing has two names on the screen.", "One thing has two names on the screen.",
              "Use the same word for the same thing in menus, buttons and messages.", "One thing, one name",
              "Two names for one thing make people look for two things.")],
        "facts": facts_copy_4, "fix": "Set {at} in sentence case without marks", "kept": "One calm voice"},
    "COPY-5": {
        "seen": "still", "about": (), "say": "The main heading says something only this product can claim.",
        "ask": [A("own", "Does the main heading, if there is one, say something only this product can claim?", "There is no main heading, or it names something only this product does.",
                  "A main heading is there and would be equally true on any rival's page.", "Say what only this product does",
                  "At {at}, the heading would be just as true on a rival's page.", "The main heading would be just as true on a rival's page.",
                  "Rewrite {at} to name what this product does that a rival does not.", "The heading names something unique",
                  "A line that fits every rival tells the visitor nothing.")],
        "facts": facts_copy_5, "fix": "Rewrite {at} with what only this product does", "kept": "The heading says something specific"},
    "COPY-6": {
        "seen": "still", "about": (), "say": "A number stands before a label only when the order matters.",
        "ask": [A("order", "Does a number come before a label only where the order matters, like steps or ranks?", "Numbers mark a real sequence.",
                  "Sections, tabs or cards are numbered by habit.", "Remove numbers that mean no order",
                  "At {at}, the label starts with a counter, such as 01.", "Sections, tabs or cards are numbered by habit.",
                  "Remove the number in front of {at}.", "Numbers appear only where order matters",
                  "Numbers in front of labels suggest an order that does not exist.", ("Labels with a zero",))],
        "facts": facts_copy_6, "fix": "Drop the numbers in front of {at}", "kept": "Numbers only where order matters"},
    "COPY-7": {
        "seen": "still", "about": (), "say": "The text is plain and says what a thing does: no sales voice, no long dashes.",
        "ask": [
            A("words", "Is the visible text free of sales words such as seamless, powerful or unlock?", "Text says what the thing is and does.",
              "Sales words appear in the text.", "Remove sales words", "At {at}, the text uses a sales word.", "Sales words appear in the text.",
              "Rewrite {at} to say what the thing does, with a fact.", "No sales words",
              "Sales words promise much and tell nothing, so people stop trusting the text.", ("Sales words",)),
            A("phrases", "Is the text free of stock phrases and set contrasts such as not X but Y?", "No stock phrase appears.",
              "A stock phrase or a set contrast appears.", "Remove stock phrases", "At {at}, the text uses a stock phrase.", "A stock phrase or a set contrast appears.",
              "Rewrite {at} as a plain statement of the fact.", "No stock phrases", "Stock phrases sound like generated text.", ("Stock phrases",)),
            A("dash", "Is the text free of long dashes between words?", "A dot, a colon or a comma does the work.",
              "A long dash joins words.", "Replace long dashes", "At {at}, the text has a long dash.", "A long dash joins words.",
              "Replace the long dash in {at} with a middle dot, a colon or a comma.", "No long dashes in the text",
              "Long dashes are a sign of generated text.", ("Long dashes",))],
        "facts": facts_copy_7, "fix": "Say what {at} does in plain words", "kept": "Plain words, no sales voice"},
    "COPY-8": {
        "seen": "still", "about": (), "say": "A label, a status and a heading are names with the figure beside them, never sentences.",
        "ask": [A("names", "Apart from times, dates and amounts, is every label and heading a short name?", "Each is a short name; times, dates and amounts may stand beside it.",
                  "A label, heading or tab reads as a full sentence.", "Cut labels down to name and figure",
                  "At {at}, the label reads as a sentence.", "A label reads as a sentence.", "Cut {at} to a name of three words at most, with the figure beside it.",
                  "Each label is a name and a figure", "A sentence in a label takes longer to read than a name and a number.",
                  ("Labels and headings that read",))],
        "facts": facts_copy_8, "fix": "Cut {at} to a name and a figure", "kept": "Labels are names with figures"},
}

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('COPY-2', 'scan'), ('COPY-4', 'blame'), ('COPY-4', 'names')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False

for _sid, _skey in [('COPY-4', 'person')]:  # the usual value of the others is not named by the fact: only possible
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
