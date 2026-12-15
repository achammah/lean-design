#!/usr/bin/env python3
"""Turn each long verbatim quote (9 or more words between quote marks) in the Lean source into a
citation (book and page kept) with our own words kept around it.
Usage: python3 -I tools/public_citations.py [--log FILE]   (run from the lean folder)
Rewrites DesignRules/Lib/*.lean and DesignRules/Origins.lean in place; a second run changes nothing.
The log (default: none) lists every change as TSV: file, line, before, after (before is cut to 8 words per quote)."""
import re, sys, pathlib

MIN = 9
HERE = pathlib.Path(__file__).resolve().parent.parent
LEAN_STR = re.compile(r'"((?:[^"\\]|\\.)*)"')
DQ = re.compile(r'\\"(.*?)\\"')
SQ = re.compile(r"(?<![\w'])'([^']*)'(?![\w])")
CITE_AFTER = re.compile(r'^ \(((?:pp?\.|Ch\.?|Ch)[^)]*)\)')
SEP = re.compile(r'^(?:; | / |, | and | — )$')


# Quotes with no citation next to them. Each entry: first characters of the quote -> what replaces it.
# OWN = our own example text or ruling words (marks dropped, words kept); DROP = removed with its lead-in;
# anything else = one plain sentence of our own that states the point.
OWN, DROP = 'OWN', 'DROP'
D_TABLE = {
    "I'M A HEADING / I'M A BUTTON": "three-label",
    "It technically works, ship i": OWN,
    "Every design has some sort o": "A product's personality comes from a few concrete choices",
    "PD ≈ Pd / Ps where PD is pro": "propositional density is the ratio of deep propositions to surface ones",
    "Displaying user-uploaded ima": "user-uploaded images shown at their own aspect ratio can break a layout",
    "what did this designer do th": "which move here would I not have thought of",
    "They separate panels with ba": OWN,
    "ask what did this designer d": DROP,
    "The shape of the scatter mar": "A fourth variable can ride on marker shape, which here repeats the colour hue and helps tell the three groups apart",
    "Welcome to your account sett": OWN,
    "Your business at a glance, a": OWN,
    "eliminate instructions entir": DROP,
    "It's not just a list, it's y": OWN,
    "Whatever you choose, it's im": "pick one corner style for the whole interface; square mixed with rounded looks worse than either alone.",
    "Using a grid is a good way t": "a grid also keeps the composition harmonious and lowers the viewer's load.",
    "doesn't gain much... It also": "gains little and loses ease of use, because the structure is alien to what users expect",
    "A foolish consistency is the": "line on foolish consistency",
    "Abnormally proportioned or p": "odd facial proportions, asymmetry, unusual eye movement and unnatural skin each trigger the uncanny valley.",
    "the persistent navigation ca": "the persistent navigation fits only four or five utilities, the ones needed most; more get lost in the crowd.",
    "the reality is that users us": "users spend as much time on lower-level pages as at the top.",
    "The more important somethin": "importance sets prominence, and logical relations are shown as visual relations",
    "see that Barclays Bank (BCS)": "see that two bank stocks move together and only loosely follow the index",
    "Last login: 3:14 PM (as of l": OWN,
    "No sales yet. The first orde": OWN,
    "Information presented to a p": "information shown to someone not ready for it is just noise.",
    "Minimizing noise means remov": "removing needless elements and toning down the needed ones stops them taking attention from what matters.",
    "the water level in the prima": "the true water level in the primary loop was falling",
    "create a new list called 'Ch": "create a list with three items, and no one managed it; without that they could not reach Help, a Catch-22.",
    "actually makes the relevant ": "makes the relevant information and controls harder to reach, through overload",
    "a customer doesn't see the c": "the customisation options appear only once the user enters the editable part of the card",
    "go down the hallway and into": "walk through the rooms of a virtual house to reach a card game",
    "If a user is the chef, and t": "the application is the kitchen and a dialog is the pantry, a supporting role rather than the lead.",
    "It is very difficult to crea": "a maze of pop-up dialogs makes fluid interaction hard",
    "When you request the Propert": "Example: the Properties dialog of a folder named Backup is titled Backup Properties.",
    "Do not use terminating butto": "Modeless dialogs take no terminating buttons.",
    "just because we've been cond": "a familiar component can be designed another way.",
    "Five or six tabs is fine, fi": "five or six tabs work; fifty do not.",
    "Maintain context during tran": "keep the user's context across views and object states.",
    "global navigation alone isn'": "global navigation alone does not show a 'You are here' sign",
    "When the user clicks or pres": "Cancel works at once; a cancel that lags makes the user doubt it worked.",
    "a ton of time crafting the p": "long on realistic sample data, an excited user opens the new item in the nav",
    "Invisibility—The awareness o": "Invisibility: the audience forgets the medium when absorbed in the story",
    "Step 3 of 8: now that we kno": OWN,
    "Couldn't save over the netwo": "A message names the real cause, the consequence and a concrete way out: the save failed over the network, a copy is kept and syncs back when the connection returns",
    "Users are seldom able to mak": "users seldom make good use of more than a dozen undo levels",
    "relates to 'user control and": "ties to user control and freedom, one of the ten top usability heuristics",
    "the Cancel button's label or": "its label or tool tip states what is being canceled,",
    "Maintain context during tran": "keep context between views and object states",
    "Research shows that 300 mill": "about 300 milliseconds suits smooth scrolling,",
    "If a million users each wast": "if many users each lose a minute a day to complexity an engineer could have removed, the engineer's convenience is paid for by the users",
    "reduce[s] complexity by popu": "fills the 'from' line and suggests the 'to' line from past emails",
    "the complexity isn't entirel": "the complexity is not gone, only moved out of the user's way.",
    "My shipping information is t": OWN,
    "That format is familiar and ": "the format is familiar and well defined and users will not need to deviate from it; avoid it for data whose preferred format varies by user or country",
    "easier for someone to double": "easier to check several short strings than one long one.",
    "be conservative in what you ": "the robustness rule: send strictly, accept liberally",
    "consider using a font two po": "make the hint font about two points smaller than the label's, since one point looks like a mistake",
    "leaves the control blank — t": "leaves the control blank, so the user must consider the question and cannot skip a field that looks filled in.",
    "can still refer to it, and n": "can still refer to it without having to remember it.",
    "will look more like a mistak": "it reads as a mistake rather than a deliberate change,",
    "when the default option is t": "with automatic enrolment as the default, savings rates rise sharply while employees stay free to join, change plans or opt out",
    "display a text and/or graphi": "show a weak, medium or strong label, with colour help (red, yellow, green or blue)",
    "Mailchimp avoids this potent": "Mailchimp checks passwords live so the rules are easy to follow",
    "count how many required fiel": "count required against optional fields and label only the smaller group",
    "if a column doesn't need to ": "a column that need not be sortable can merge with a related one to gain hierarchy",
    "emphasizes access to the bas": "starts from access to basic content and function for all users, then adds style and interaction layers",
    "focuses first on the more ad": "starts with the advanced platform and supplies a fallback",
    "will be usable by everyone, ": "works for everyone, assistive technology included; voice support adds a layer when detected.",
    "reduce the possibility of fi": "cut the chance of slips and oversights",
    "the user can quickly and aut": "the user processes very many files automatically, saving manual effort.",
    "There's a big 'gotcha' in th": "it becomes hard to localise, since comprehension depends on natural word order, a non-starter for some international products",
    "Ensure that labels and suppo": "keep labels and supporting information next to what they describe, and label graphs directly instead of with legends.",
    "reduces the complexity of de": "makes related elements read as related, and lack of proximity breaks them into separate chunks",
    "Use similarity to indicate r": "use similarity to show relatedness, with the fewest colours and simplest shapes for the strongest grouping.",
    "This makes uniform connected": "connectedness helps repair poor layouts that are hard to change: controls can be grouped by a shared region drawn with paint or overlay.",
    "will overpower... elements u": DROP,
    "every unnecessary data item,": "every needless item steals attention from what matters",
    "chunking in this case would ": "chunking would raise scan time and effort with no benefit.",
    "design patterns such as navi": "navigation menus need not be memorised because their choices stay visible, so a cap on link count gains nothing.",
    "is reduced to the much slowe": "falls back on slowly scanning the page for telling words",
    "Name: … / Job Title: … / Ema": OWN,
    "placing a visual emphasis on": "emphasising the destructive action guides users who mean to delete and protects those who do not",
    "when visually differentiatin": "emphasised content may be mistaken for an ad",
    "found that its customers too": "found its customers needed an average of 18 minutes to find something to watch",
    "employees are free to join, ": "employees stay free to join, change plans or not join.",
    "imbalance / left-heavy / one": OWN,
    "because global navigation al": "because global navigation alone cannot show where you are",
    "Route /list: 320ms warm / 1.": OWN,
    "Cold 1.9s (projection warms": OWN,
    "Bundle 412KB → 388KB after ": OWN,
    "Route /board 6.1s → 4.1s (ro": OWN,
    "8 page-loads per article tra": OWN,
    "Removable with zero loss: th": OWN,
    "'a little too much'… closer ": DROP,
    "end[s] up with lots of sizes": "ends up with many sizes that fall between pixels",
    "always make sure there's mor": DROP,
    "reduces the complexity of de": "makes related elements read as related.",
    "make sure no two values in y": "keep any two scale values at least about 25% apart.",
    "foundational system decision": "a foundational system decision for consistency",
    "can create a lot of awkward ": "creates awkward gaps between words, so hyphenation should be on whenever text is justified.",
    "of 3 to 5 inches (8 cm to 13": "of about 3 to 5 inches, roughly 10 to 12 words or 35 to 55 characters,",
    "Performance is optimal when ": "contrast above 70 percent gives the best reading performance.",
    "but when you're designing an": "but where nearly everything is a link, the standard link style overwhelms the paragraph.",
    "primitive guides and should ": "only rough guides and should not outweigh other considerations.",
    "Request failed: missing requ": OWN,
}

MANUAL = []


# The text said a sentence was given word for word; it no longer is.
WORDING = [
    ('identity needs a label; (p.495): the vanishing', 'identity needs a label; floating labels stay on screen after focus (p.495): the vanishing'),
    ('(p.505): and stop offering completions the user has repeatedly rejected. [flagged in the extract as needing verbatim re-verification at p.505]',
     '(p.505): default to no completion unless the user opts in, and stop offering completions the user has repeatedly rejected. [flagged in the extract as needing re-verification at p.505]'),
    ('verbatim opaque/transparent rule', 'opaque/transparent rule'),
    ('Concrete cue, verbatim, p.96', 'Concrete cue, p.96'),
    ('Grounding (verbatim quote + page + the book\'s mechanism)', 'Grounding (book citation + page + the book\'s mechanism)'),
    ('Google\'s guidance is quoted verbatim, p.', 'Google\'s guidance, p.'),
    ('Google\'s guidance quoted verbatim, p.', 'Google\'s guidance, p.'),
    ('The stated remedy, verbatim, p.', 'The stated remedy, p.'),
    ('The 3D distinction, verbatim, p.', 'The 3D distinction, p.'),
    ('Formula verbatim:', 'Formula:'),
    ('Two elements defined verbatim, p.', 'Two elements defined, p.'),
    ('filter-quality criteria verbatim, pp.', 'filter-quality criteria, pp.'),
    ('Guideline verbatim:', 'Guideline:'),
    ('guideline, verbatim, p.', 'guideline, p.'),
    ('Repair use stated directly:', 'Repair use:'),
    ('verbatim rebuttal:', 'rebuttal:'),
]


# Quotes that stood in the middle of one of our sentences, followed by their page. The sentence needs a
# few words of our own where the quote was; the page citation stays after them.
A_TABLE = {
    "caused ad views and revenue": "cost it ad views, revenue and users",
    "preview the new design, gain": "preview the new design, give feedback and revert to the old one",
    "antilock brakes have not": "antilock brakes did not cut real-world accidents",
    "doesn't work on touch screens": "does not exist on touch screens, which have no cursor",
    "the perceived and actual prop": "what a thing visibly offers for use",
    "threaten ease of use by remov": "remove the virtual cues and cost ease of use",
    "fail to fulfill the second du": "must also show their current state",
    "in close proximity to the las": "close to the last form input",
    "people prefer to view and tou": "the centre of the phone screen is where touch is most accurate",
    "absolutely critical to usabil": "critical here, since they say what will happen",
    "at the end of the eye's trave": "where the eye's path ends",
    "uses the same button design f": "gives two buttons the same design, so attention splits",
    "presents commands in menus, a": "shows commands in menus the user can browse",
    "apparent usability is less co": "apparent usability tracks apparent beauty more than real ease of use",
    "had a positive effect on perf": "made the attractive model faster to use",
    "an unkempt or disorganized ae": "an untidy look",
    "try using a subtle inner box": "use a subtle inner shadow instead of a border, which clashes with the image colours",
    "the strongest grouping effect": "the strongest grouping effect when colours are few",
    "restricted color palette comp": "restricted palette of mostly neutral colours with a few high-contrast accents",
    "primitive guides and should n": "only rough guides that should not outweigh other considerations",
    "reflect the internal mechanis": "mirror how the machine stores data rather than how users think",
    "abolish[es] all user interfac": "removes any user-facing sign of the two copies",
    "the application's way of repo": "the application's report that it failed at its job",
    "XYZCorp offers world-class so": "empty claims about world-class solutions",
    "doesn't lead you to ask inter": "prompts no interesting questions",
    "the graph becomes much more i": "the graph raises real questions, such as why one city ranks first",
    "you should not abandon the di": "the numbers themselves must stay on display",
    "Sorting and rearranging puts": "sorting puts different points side by side and allows new comparisons",
    "make sure the users understan": "users must see which data dimension varies across the panels",
    "without needing to dig throug": "without digging through a mountain of content",
    "simplifies the initial task o": "keeps the first search simple and offers filters only after it starts",
    "himself only used the express": "used the 'magical number seven' only as a figure of speech",
    "number[s] well beyond seven, ": "lists far more than seven items yet stays easy to scan through clear categories and dividers",
    "reduce[s] complexity by popul": "reduces complexity by filling the 'from' line and suggesting the 'to' line",
    "typically indicate the abilit": "usually mean favourite, like, bookmark or rate, but sometimes just mark a featured item",
    "*Excise tasks*... don't contr": "excise tasks do not contribute directly to the goal",
    "an 'invisible border' ": "an invisible border in the background colour so a gap remains between images",
    "it is better to make the user": "it is better to make users ask for configuration now and then than to make them reject the configuration interface nearly every time",
    "stacked two deep... when she ": "stacked tabs: clicking a back-row tab moves the row forward and the tab shifts from under the mouse",
    "create a new list called 'Chi": "create a list with three items, and none managed it",
    "can be enough friction to act": "can add enough friction to trigger careful thinking and fewer mistakes",
    "allows the user to selective": "lets the user switch actions on or off or reorder them",
    "organiz[es] the quick links b": "orders the quick links under the search bar by importance and drops the least important as the font grows",
    "three concepts related to wai": "three wait-time ideas, idleness aversion, operational transparency and the goal gradient, each met by a design choice",
    "Maintain context during trans": "keep context between views and states and give a virtual space that guides the user from state to state",
    "combine them into one animate": "merge repeats into one animation so the user is not left waiting through seconds of motion",
    "a warning icon... in the head": "a warning icon in the modal's header",
    "to provide more weight to spe": "to give weight to some options through the social proof that others enjoyed them",
    "we're reduced to the much slo": "users fall back on slowly scanning the page for telling words",
    "accounts for the possibility ": "allows for a minimum font size by ordering the quick links by importance and removing the least important as the font grows",
    "could look at your Home page ": "could look at your Home page and say what kind of site it is",
    "quickly scan and find relevan": "scan and find what matters without digging through a mountain of content",
    "the reality is that users usu": "users spend as much time on lower-level pages as at the top",
    "go back to a previously compl": "return to a completed step by clicking it in the map of steps",
    "simple page count... The user": "bare page count, which cannot be used to move through the sequence",
    "steps are disabled when the u": "steps stay disabled until the earlier required step is done",
    "into the realm of what works ": "into the question of what works and what does not",
    "can mask usability issues": "can hide usability problems, which matters most in usability tests",
    "when the consequences of a su": "when a poor solution would have serious consequences",
    "are poor at discriminating be": "are poor at telling features they like from features that improve their performance",
    "is one of the most powerful m": "is among the strongest ways to show relatedness and generally beats competing cues such as similarity.",
    "when an interface has been si": "once an interface is abstracted this far, it no longer shows which actions are available",
    "Do not rely on reports of wha": "do not rely on what people report they have done or will do",
    "Floating labels move and chan": "floating labels shrink and move but stay on screen after focus",
    "What chunking does not do is ": "chunking sets no specific limit on the number of items shown at once",
    "If your app is meant to be se": "a loud attention-grabber in a serene app breaks the promise the app made",
    "Text should only be scrolled ": "scroll text horizontally only in large tables such as spreadsheets, with locked headers for context",
    "there's really only one way t": "testing is the only way to answer that kind of question",
    "so close together that users ": "so close together that picking one without hitting the other takes real effort",
}
STANDALONE_TAIL = re.compile(r'(?:: |:\* |— |; |\. |\) |\\" |\*\)? )$')

def nwords(s):
    return len([w for w in s.split() if re.search(r'\w', w)])

def short(q):
    w = q.split()
    return ' '.join(w[:8]) + ' …' if len(w) > 8 else q


def line_pairs(line):
    """Pair the \\" marks of one source line from left to right, across its string pieces.
    Returns (literals, pairs): literals = [(start, end, body)], pairs = [(lit_a, lit_b, words)]."""
    lits = [(m.start(1), m.end(1), m.group(1)) for m in LEAN_STR.finditer(line)]
    marks = []   # (literal index, position in virtual text)
    virt = ''
    for i, (_, _, body) in enumerate(lits):
        base = len(virt)
        for m in re.finditer(r'\\"', body):
            marks.append((i, base + m.start()))
        virt += body + ' # '
    pairs = []
    for k in range(0, len(marks) - 1, 2):
        (ia, pa), (ib, pb) = marks[k], marks[k + 1]
        pairs.append((ia, ib, nwords(virt[pa + 2:pb])))
    return lits, pairs, len(marks) % 2

def self_contained(line):
    """Set of literal indices whose quote marks all pair inside the same literal."""
    lits, pairs, odd = line_pairs(line)
    bad = set()
    for ia, ib, w in pairs:
        if ia != ib:
            bad.update((ia, ib))
            if w >= MIN:
                MANUAL.append('long quote over two string pieces: ' + line.strip()[:200])
    if odd:
        MANUAL.append('odd number of quote marks: ' + line.strip()[:200])
    return {i for i in range(len(lits)) if i not in bad}

def fix_literal(s, log):
    ms = [m for m in DQ.finditer(s) if nwords(m.group(1)) >= MIN]
    if not ms:
        return s
    # group quotes that sit next to each other
    groups = []
    for m in ms:
        if groups and SEP.match(s[groups[-1][1]:m.start()]):
            groups[-1] = (groups[-1][0], m.end(), groups[-1][2] + [m.group(1)])
        else:
            groups.append((m.start(), m.end(), [m.group(1)]))
    for a, b, qs in reversed(groups):
        p, f = s[:a], s[b:]
        kind = 'D'
        mc = CITE_AFTER.match(f)
        if mc:                                   # Book: "quote" (p.N)  ->  Book, p.N
            kind = 'A'
            cite = mc.group(1)
            f = f[mc.end():]
            if p.endswith(': '):
                p = p[:-2] + ', '
                new = p + cite + f
            elif p.endswith(':* '):
                p = p[:-3] + '*, '
                new = p + cite + f
            elif (p == '' or STANDALONE_TAIL.search(p)) and not any(qs[0].startswith(k) for k in A_TABLE):
                base = p[:-2].rstrip() + ' ' if p.endswith('— ') else p
                last = re.search(r'\((pp?\.[^)]*)\)[;.,]? *$', base)
                if last and last.group(1) == cite:        # the same page was already named just before
                    new = base[:last.end(1) + 1] + f
                elif last:                                 # two pages in a row: one parenthesis
                    new = base[:last.end(1)] + ', ' + cite + ')' + f
                else:
                    new = base + '(' + cite + ')' + f
            else:                                          # mid-sentence: our own few words where the quote was
                act = next((v for k, v in A_TABLE.items() if qs[0].startswith(k)), None)
                if act is None:
                    raise SystemExit('no wording for this mid-sentence quote: ' + qs[0][:80])
                new = p + act + ' (' + cite + ')' + f
        elif f.startswith(')') or f.startswith(' )'):   # (source: Book p.N — "quote")
            kind = 'C'
            p = re.sub(r'(?: — |, |; |: | )$', '', p)
            if p.endswith('(') and f.startswith(')'):      # the whole parenthesis was the quote: drop it
                p, f = p[:-1].rstrip(), f[1:]
            new = p + f
        elif re.search(r'\)\*?: $|\)\*?:\*? $', p) or (re.search(r'\([^()]*\)\*?:\*? $', p)):
            kind = 'B'                           # Book (p.N): "quote" Mechanism ...
            p = re.sub(r':\*? $', '', p) if not p.endswith(':* ') else p[:-3] + '*'
            if f.startswith(' — '):                # the sentence goes on after the quote
                new = p + ':' + f[2:]
            else:
                if f.startswith('.'):
                    f = f[1:]
                new = p + '.' + f
        else:                                    # no citation next to it: our own words, marks dropped
            q = ' / '.join(qs)
            act = next((v for k, v in D_TABLE.items() if qs[0].startswith(k)), None)
            if act is None:
                raise SystemExit('no decision for this quote: ' + q[:80])
            if act == OWN:
                new = p + ' '.join(qs) + f
            elif act == DROP:
                p = re.sub(r'(?: — |, |; |: | )$', '', p)
                new = p + f
            else:
                new = p + act + f
        log.append((kind, short(' / '.join(qs)), new[max(0, len(p) - 40):len(p) + 40]))
        s = new
    return s

def fix_single(s):
    """Single-quote runs (our own ruling words in Origins.lean): keep the words, drop the marks."""
    return SQ.sub(lambda m: m.group(1) if nwords(m.group(1)) >= MIN else m.group(0), s)

def process(path, log_rows):
    src = path.read_text(encoding='utf-8')
    out = []
    for n, line in enumerate(src.split('\n'), 1):
        if path.name == 'ReviewMethodAndCalibration.lean':   # our own sample review comments: keep the words, drop the marks
            lits0, pairs0, odd0 = line_pairs(line)
            if not odd0 and any(ia != ib and w >= MIN for ia, ib, w in pairs0):
                line = line.replace('\\"', '')
                log_rows.append((path.name, n, 'O', 'sample review comment', line.strip()[:80]))
        ok = self_contained(line)
        counter = [-1]
        def rep(sm):
            counter[0] += 1
            if counter[0] not in ok:
                return sm.group(0)
            log = []
            body = fix_literal(sm.group(1), log)
            body = fix_single(body)
            body = re.sub(r',? verbatim(?=,? pp?\.)', '', body)
            for a, b in WORDING:
                body = body.replace(a, b)
            for kind, before, after in log:
                log_rows.append((path.name, n, kind, before, after))
            return '"' + body + '"'
        out.append(LEAN_STR.sub(rep, line))
    new = '\n'.join(out)
    if new != src:
        path.write_text(new, encoding='utf-8')
    return new != src

def main():
    log_file = None
    if '--log' in sys.argv:
        log_file = sys.argv[sys.argv.index('--log') + 1]
    rows = []
    changed = 0
    files = sorted((HERE / 'DesignRules' / 'Lib').glob('*.lean')) + [HERE / 'DesignRules' / 'Origins.lean']
    for p in files:
        changed += process(p, rows)
    if log_file:
        with open(log_file, 'w', encoding='utf-8') as fh:
            for r in rows:
                fh.write('\t'.join(str(x).replace('\t', ' ') for x in r) + '\n')
    kinds = {}
    for r in rows:
        kinds[r[2]] = kinds.get(r[2], 0) + 1
    for m in MANUAL:
        print('MANUAL', m)
    print(f'{changed} files changed, {len(rows)} changes by kind {kinds}')

if __name__ == '__main__':
    main()
