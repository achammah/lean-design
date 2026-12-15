import DesignRules.Basic

/-! The rule file `language-and-locale.md` as source. -/

namespace DesignRules.Lib.LanguageAndLocale
open DesignRules

def prose1 : Block := .prose [
  [.text "# Language and Locale"],
  [],
  [.text "Pillars: 2, 4."],
  [],
  [.text "---"],
  []
]

def LOC_1 : Rule := {
  id := .LOC_1
  title := "Locale formatting and language"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Dates, numbers, money, plurals and abbreviations come from the locale, and the interface language comes from the browser."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky: locale formats, digits and Arabic-script search."],
      .bullet [.text "vercel-labs/agent-skills (MIT), web-design-guidelines: dates and numbers format through the locale; language follows the browser, never the IP; brand names and code skip translation."],
      .bullet [.text "Leonxlnx/taste-skill (MIT): the page states its language, and headings hyphenate by it."],
      .bullet [.text "pbakaus/impeccable (Apache-2.0) and abdiraimov-otabek/dashboard-design-skill (MIT): messages are whole translatable strings, and numbers follow the locale."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Switch the locale to de-DE: ", .num .example "1,234.50", .text " becomes ", .num .example "1.234,50", .text "; switch to ar-SA: the screen follows that locale's digits and separators. A hand-built \"item(s)\" or a fixed date format = fail. (b) One digit system per screen. (c) Weekday and month abbreviations come from the locale. (d) A message is one translatable string with named variables, never joined fragments. (e) The root sets `lang` to match the text, and headings hyphenate by it. (f) Language follows `Accept-Language`, never the IP address. (g) Brand names and code carry `translate=\"no\"`. (h) Arabic-script search treats Persian and Arabic Yeh and Kaf as equal and keeps the zero-width non-joiner."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Mon\" hard-coded on a French screen; \"1 items\" in a list header."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"lun.\" from the locale; \"1 élément\" from a plural rule."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check by switching the locale)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " hand-built formats (a fixed date pattern, an \"item(s)\" plural, a hard-coded weekday) on a screen that ships in more than one locale ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky; vercel-labs/agent-skills)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every date, number, money amount and plural on the screen follows the switched locale, one digit system per screen, and the root `lang` matches the text ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky; vercel-labs/agent-skills; Leonxlnx/taste-skill)*", .text "."],
      .rung false 10 "10" [.text " — + every message is one translatable string with named variables, language follows `Accept-Language`, brand names carry `translate=\"no\"`, and Arabic-script search folds Yeh and Kaf ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky; vercel-labs/agent-skills; pbakaus/impeccable)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. The locale-switch checks are N/A when the product ships in one locale; check (e) still applies."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): a wrong date or number format misleads a reader in every look, and a joined fragment cannot be translated."] } ]
  gap := [""]
}

def LOC_2 : Rule := {
  id := .LOC_2
  title := "Right to left mirrors the whole layout"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A right-to-left screen sets its direction on the root and mirrors its layout through logical properties."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky, references/rtl.md: direction on the root, logical properties, mirrored layout, isolated Latin runs and numbers, left-to-right inputs for email and code."],
      .bullet [.text "pbakaus/impeccable (Apache-2.0): layout mirrors through logical properties."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) The root has `dir=\"rtl\"` and the matching `lang`. (b) Spacing and alignment use logical properties, so the reflow that ", .ref .LAY_9, .text " asks for holds in both directions; a `margin-left` or `text-align: left` on such a screen = flag. (c) The side bar and the logo move right, back arrows point right, and progress fills from the right; a container is never flipped with ", .num .example "`scaleX(-1)`", .text ". (d) Directional icons mirror; media controls, clocks, checks and search do not. (e) Latin text, user text and signed numbers inside right-to-left text sit in `<bdi>`. (f) Email, URL, phone and code inputs stay `dir=\"ltr\"`, aligned to the end."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " An Arabic screen with the side bar on the left, and \"+12%\" read as \"12%+\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A mirrored layout, with \"+12%\" isolated in `<bdi>`."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check of a right-to-left render)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — a right-to-left screen with the side bar or the back arrows on the left, or a container flipped by a transform ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " the root sets its direction, the layout mirrors through logical properties with no physical left or right property, and signed numbers and Latin runs sit in `<bdi>` ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky)*", .text "."],
      .rung false 10 "10" [.text " — + directional icons mirror while media controls, clocks, checks and search stay, and email, URL, phone and code inputs stay left to right, aligned to the end ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. N/A when the product ships no right-to-left language."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): a screen that is not mirrored reads backwards to a right-to-left reader."] } ]
  gap := [""]
}

def LOC_3 : Rule := {
  id := .LOC_3
  title := "Script copy rules"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Copy in each script follows that script's own line breaking, punctuation and grammar rules."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky, references/cjk.md and references/rtl.md: line breaking and punctuation of Korean, Japanese and Chinese; Arabic and Hebrew punctuation; gender-neutral button wording."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Korean sets `word-break: keep-all`; Japanese and Chinese set `line-break: strict`. (b) Japanese and Chinese use full-width punctuation, and Korean uses Latin punctuation; a script never mixes the two. (c) Arabic uses ، ؛ ؟ and keeps one register. (d) Hebrew uses geresh and gershayim, and a one-letter prefix before Latin or digits takes a hyphen. (e) In a gendered language a button uses the noun or the infinitive, never a slash form."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A Japanese caption with Latin commas and a one-character last line."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Full-width punctuation and strict line breaking."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (a check of copy in each script)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — a Korean, Japanese, Chinese or Arabic screen with Latin punctuation mixed into its text, or a one-character last line in Japanese or Chinese ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every script on the screen uses its own line-breaking setting and its own punctuation, with no mixing ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky)*", .text "."],
      .rung false 10 "10" [.text " — + Hebrew prefixes and abbreviation marks are correct, Arabic keeps one register, and every button in a gendered language uses the noun or the infinitive ", .source "*(source: heydamir/unslop (CC BY 4.0), credit Damir Sokolovsky)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. N/A for each script the product does not ship."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): a wrong break or mark reads as careless to a native reader; it rarely blocks a task."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "language-and-locale.md"
  blocks := [prose1, .rule LOC_1, .rule LOC_2, .rule LOC_3] }

end DesignRules.Lib.LanguageAndLocale
