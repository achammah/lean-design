"""Subject: language-and-locale. Only what one picture shows: the marks, digits, punctuation and side of the layout.
The switch of a locale, the root attributes and the input behaviour need the code or the running page."""
import re

from .typography import A, at_most, fact, fmt, limit, not_still, texts

ARABIC = r"؀-ۿ"
HEBREW = r"֐-׿"
CJK = r"぀-ヿ㐀-鿿"
HANGUL = r"가-힣"
DIGIT_SYSTEMS = {"latin": "0-9", "arabic-indic": "٠-٩", "persian": "۰-۹", "devanagari": "०-९"}


def facts_loc_1(s):
    T = texts(s)
    if not T:
        return []
    out = []
    alltext = "\n".join(e.text for e in T)
    systems = [n for n, rng in DIGIT_SYSTEMS.items() if re.search("[%s]" % rng, alltext)]
    most = limit("LOC-1", "digitSystemsMost", 1, "hi")
    if systems:
        out.append(fact("Digit systems on the screen: %d (%s)" % (len(systems), ", ".join(systems)), at_most(most, "systems"),
                        len(systems) <= most, [e.id for e in T if any(re.search("[%s]" % DIGIT_SYSTEMS[n], e.text) for n in systems)],
                        "words", len(systems), (None, most), "systems"))
    comma_dec = [e for e in T if re.search(r"\d\.\d{3}(?:\.\d{3})*,\d|\d,\d{1,2}(?!\d)(?![.,]\d)", e.text) and not re.search(r"\d,\d{3}\b", e.text)]
    dot_dec = [e for e in T if re.search(r"\d,\d{3}(?:,\d{3})*\.\d|\d\.\d{1,2}(?!\d)", e.text)]
    styles = (1 if comma_dec else 0) + (1 if dot_dec else 0)
    if styles:
        out.append(fact("Number styles on the screen: %d (comma decimals in %d texts, point decimals in %d)"
                        % (styles, len(comma_dec), len(dot_dec)), at_most(1, "style"), styles <= 1,
                        [e.id for e in comma_dec + dot_dec], "words", styles, (None, 1), "styles"))
    hand = [e for e in T if re.search(r"\w\(s\)|\b1 [a-z]{3,}s\b", e.text, re.I)]
    out.append(fact("Hand-built plurals such as item(s) or 1 items: %d" % len(hand), "none", not hand, [e.id for e in hand],
                    "words", len(hand), (None, 0), "texts"))
    iso = [e for e in T if re.search(r"\b\d{4}-\d{2}-\d{2}\b", e.text)]
    slash = [e for e in T if re.search(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", e.text)]
    month = [e for e in T if re.search(r"\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2}\b|\b\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)", e.text, re.I)]
    kinds = [x for x in (iso, slash, month) if x]
    if kinds:
        out.append(fact("Date styles on the screen: %d" % len(kinds), at_most(1, "style"), len(kinds) <= 1,
                        [e.id for L in kinds for e in L], "words", len(kinds), (None, 1), "styles"))
    return out


def rtl_share(T):
    letters = sum(len(re.findall(r"[^\W\d_]", e.text)) for e in T)
    rtl = sum(len(re.findall("[%s%s]" % (ARABIC, HEBREW), e.text)) for e in T)
    return rtl / letters if letters else 0.0


def facts_loc_2(s):
    T = texts(s)
    share = rtl_share(T)
    if share < limit("LOC-2", "rtlShareLeast", 0.3, "lo"):
        return []
    out = [fact("Right-to-left text: %d percent of the letters" % round(share * 100), "", None,
                [e.id for e in T if re.search("[%s%s]" % (ARABIC, HEBREW), e.text)], "", round(share * 100), None, "percent")]
    R = [e for e in T if re.search("[%s%s]" % (ARABIC, HEBREW), e.text) and e.ink.align]
    left = [e for e in R if e.ink.align == "left"]
    if R:
        out.append(fact("Right-to-left texts aligned to the left: %d of %d" % (len(left), len(R)), "none", not left,
                        [e.id for e in left], "align", "left", ("right",), ""))
    nav = [e for e in s.of("side-nav", "bottom-nav") if e.h > e.w]
    if nav and s.width:
        onleft = [e for e in nav if (e.box[0] + e.box[2]) / 2 < s.width / 2]
        out.append(fact("Side bar stands on the %s" % ("left" if onleft else "right"), "on the right", not onleft,
                        [e.id for e in nav], "place", "left" if onleft else "right", ("right",), ""))
    logo = [e for e in s.of("logo") if e.box[1] < 0.15 * max(s.height, 1)]
    if logo and s.width:
        l = logo[0]
        onleft = (l.box[0] + l.box[2]) / 2 < s.width / 2
        out.append(fact("Logo stands on the %s" % ("left" if onleft else "right"), "on the right", not onleft, [l.id],
                        "place", "left" if onleft else "right", ("right",), ""))
    return out


def facts_loc_3(s):
    T = texts(s)
    out = []
    jp = [e for e in T if re.search("[%s]" % CJK, e.text)]
    if jp:
        bad = [e for e in jp if re.search("[%s][,.!?;:]" % CJK, e.text)]
        out.append(fact("Japanese or Chinese texts with Latin punctuation: %d of %d" % (len(bad), len(jp)), "none", not bad,
                        [e.id for e in bad], "words", len(bad), (None, 0), "texts"))
    ko = [e for e in T if re.search("[%s]" % HANGUL, e.text)]
    if ko:
        bad = [e for e in ko if re.search("[%s][，。、！？]" % HANGUL, e.text)]
        out.append(fact("Korean texts with full-width punctuation: %d of %d" % (len(bad), len(ko)), "none", not bad,
                        [e.id for e in bad], "words", len(bad), (None, 0), "texts"))
    ar = [e for e in T if re.search("[%s]" % ARABIC, e.text)]
    if ar:
        bad = [e for e in ar if re.search("[%s]\\s?[,;?]" % ARABIC, e.text)]
        out.append(fact("Arabic texts with Latin comma, semicolon or question mark: %d of %d" % (len(bad), len(ar)), "none", not bad,
                        [e.id for e in bad], "words", len(bad), (None, 0), "texts"))
    he = [e for e in T if re.search("[%s]" % HEBREW, e.text)]
    if he:
        bad = [e for e in he if re.search("[%s][\"'][%s]" % (HEBREW, HEBREW), e.text)]
        out.append(fact("Hebrew texts with a straight quote for geresh or gershayim: %d of %d" % (len(bad), len(he)), "none", not bad,
                        [e.id for e in bad], "words", len(bad), (None, 0), "texts"))
    return out


RULES = {
    "LOC-1": {
        "seen": "still", "about": (), "say": "Dates, numbers and plurals follow one language's habits, with one digit system.",
        "ask": [
            A("numbers", "Do the numbers and amounts follow one style, with one digit system?", "All numbers are written in one style.",
              "Two number styles mix, such as 1,234.50 and 1.234,50.", "Write numbers in one style",
              "At {at}, numbers are written in a style that differs from the rest.", "Two number styles mix on the screen.",
              "Write the numbers of {at} in one style, with one set of digits.", "All numbers share one style",
              "Mixed number styles make an amount hard to read and easy to misread.", ("Number styles", "Digit systems")),
            A("plurals", "Are plurals written by the language, never built by hand?", "Plurals follow the rule of the language.",
              "A plural is built by hand, like item(s) or 1 items.", "Use real plural forms", "At {at}, a plural is built by hand.",
              "A plural is built by hand.", "Write the plural of {at} as the language does: 1 item, 2 items.", "Plurals are written correctly",
              "A hand-built plural looks careless and is wrong in many languages.", ("Hand-built plurals",)),
            A("dates", "Are all dates written in one style?", "Every date follows one style.", "Dates are written in more than one style.",
              "Write dates in one style", "At {at}, dates are written in a different style from the rest.", "Dates are written in more than one style.",
              "Write the dates of {at} in the style of the screen language.", "All dates share one style",
              "Mixed date styles make 03/04 mean two different days.", ("Date styles",)),
            A("abbr", "Are weekday and month abbreviations in the language of the screen?", "Abbreviations match the language of the text.",
              "An abbreviation is in another language than the text.", "Translate day and month abbreviations",
              "An abbreviation is in another language than the text.", "An abbreviation is in another language than the text.",
              "Write the day or month abbreviation in the language of the screen.", "Abbreviations match the screen language",
              "A foreign abbreviation looks like an unfinished translation.")],
        "facts": facts_loc_1, "fix": "Format {at} the way the language does", "kept": "One style for every figure"},
    "LOC-2": {
        "seen": "still", "about": (), "say": "A right-to-left screen is mirrored: side bar and logo on the right, text on the right.",
        "ask": [
            A("mirror", "On a right-to-left screen, is the whole layout mirrored?", "Side bar, logo and text are on the right.",
              "The text runs right to left but the layout is still left to right.", "Mirror the layout",
              "On this right-to-left screen, the layout at {at} is not mirrored.", "The text runs right to left but the layout is not mirrored.",
              "Move {at} to the right side, as a mirror image of the left-to-right layout.", "The layout is a mirror image",
              "A half-mirrored screen feels broken to people who read right to left.", ("Right-to-left texts aligned", "Side bar stands", "Logo stands")),
            A("signed", "Do signed numbers and Latin names inside right-to-left text read in the right order?", "A sign stays on the correct side of its number.",
              "A sign or a Latin name is jumbled, like 12%+.", "Fix signed numbers in right-to-left text",
              "A sign or a Latin name is jumbled inside right-to-left text.", "A sign or a Latin name is jumbled inside right-to-left text.",
              "Wrap the number or name in an isolating tag, so its sign stays in place.", "Signs stay with their numbers",
              "A plus sign on the wrong side changes the meaning of a figure.")],
        "facts": facts_loc_2, "fix": "Mirror the layout of {at}", "kept": "The layout mirrors with the text"},
    "LOC-3": {
        "seen": "still", "about": (), "say": "Each script uses its own punctuation and breaks lines by its own rules.",
        "ask": [
            A("marks", "Does each script use its own punctuation, with no Latin marks mixed in?", "Each script keeps its own punctuation.",
              "A script uses the punctuation of another script.", "Use each script's own punctuation",
              "At {at}, the punctuation belongs to another script.", "A script uses the punctuation of another script.",
              "Replace the commas and full stops in {at} with the marks of its own script.", "Each script uses its own marks",
              "Foreign marks look wrong to a native reader.", ("Japanese or Chinese", "Korean texts", "Arabic texts", "Hebrew texts")),
            A("breaks", "Do lines of non-Latin text break cleanly, with no lone character on a line?", "No stray single character ends a line.",
              "A line ends on a lone character or splits a word.", "Fix line breaks in non-Latin text",
              "A line of non-Latin text ends on a lone character.", "A line of non-Latin text ends on a lone character.",
              "Set the line breaking to the script, so no line ends on one character.", "Lines break cleanly",
              "A lone character on a line looks like a mistake.")],
        "facts": facts_loc_3, "fix": "Use the own punctuation of {at}", "kept": "Each script keeps its own marks"},
}

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('LOC-1', 'abbr'), ('LOC-2', 'signed'), ('LOC-3', 'breaks')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
