import DesignRules.Ids
import DesignRules.Values

/-!
# DesignRules.Basic: the form of a design rule

Written by hand. The rules themselves live in `DesignRules/Lib`: they are the source.
The rule files that a session reads are GENERATED from this source by `Main.lean`.
Nobody edits a generated rule file by hand.

A rule is plain data: its id, its title and its sections (the rule itself, its grounding,
its objective test, a wrong and a right example, its crop, its score ladder, its weight).
A sentence is a list of pieces. A piece is plain words, a reference to another rule, the
citation of a named value (its numbers are drawn from the value), or a number that is no value of the library (an example, the
place in a source, a marker). A reference names a constructor of `RuleId` and a citation a
constructor of `ValueId`, so neither can point at something that does not exist.
-/

namespace DesignRules

/-- A number in a sentence that is no value of the library. -/
inductive NumKind where
  | example   -- an illustration: `14px body` in a right example
  | source    -- a place in a source: a page, a chapter, a figure
  | marker    -- a mark of the text itself: `(1)`, `n+1`
  | rung      -- a number in a rung of a score ladder that describes a screen, and sets no value
  deriving DecidableEq

/-- One part of the words of a citation: a sign or a small word, or the slot of a number. -/
inductive Part where
  | sep (s : String)
  /-- The slot of the i-th number of the cited form. -/
  | num (i : Nat)

/-- One piece of a sentence. -/
inductive Piece where
  /-- Plain words. -/
  | text (words : String)
  /-- A reference to another rule. It prints as the id of that rule. -/
  | ref (rule : RuleId)
  /-- The citation of a named value. Its numbers are not written here: they are DRAWN from the
      value when the rule file is generated. `form` picks one way of writing the value, and
      `parts` are the signs and words around the numbers, with one slot per number. -/
  | val (v : ValueId) (form : Nat) (parts : List Part)
  /-- A number that is no value of the library. -/
  | num (k : NumKind) (shown : String)
  /-- A note that names where a sentence comes from: `*(source: a book, p.71)*`. -/
  | source (note : String)

/-- A sentence, or a run of sentences on one line. -/
abbrev Text := List Piece

/-- What a section of a rule is. -/
inductive Kind where
  | rule | grounding | test | wrong | right | crop | score | weight | other
  deriving DecidableEq

/-- One line under the label of a section. -/
inductive Line where
  /-- A list item: `- words`. -/
  | bullet (body : Text)
  /-- One rung of a score ladder: `- **mark** words`. `level` is the number the mark starts with.
      `quoted` rungs are written inside a quote block: `> - **mark** words`. -/
  | rung (quoted : Bool) (level : Nat) (mark : String) (body : Text)
  /-- Any other line. -/
  | plain (body : Text)

/-- One labelled section of a rule: `**label** head`, then its lines. -/
structure Section where
  kind : Kind
  label : String
  head : Text := []
  lines : List Line := []

/-- One design rule. -/
structure Rule where
  id : RuleId
  /-- The words after `### ID — `. -/
  title : String
  sections : List Section
  /-- Layout only: the lines between this rule and what follows (blank lines, a `---`). -/
  gap : List String := []

/-- A part of a rule file: lines of prose, or one rule. -/
inductive Block where
  | prose (lines : List Text)
  | rule (r : Rule)

/-- One rule file. -/
structure Doc where
  file : String
  blocks : List Block

/-! ## Rendering: from the source to the text of a rule file -/

def Piece.render : Piece → String
  | .text w => w
  | .ref r => r.name
  | .val v form parts =>
    let nums := (v.get.forms.getD form [])
    String.join (parts.map fun | .sep s => s | .num i => toString (nums.getD i 0))
  | .num _ shown => shown
  | .source note => note

def renderText (t : Text) : String := String.join (t.map Piece.render)

def Line.render : Line → String
  | .bullet b => "- " ++ renderText b
  | .rung q _ mark b => (if q then "> " else "") ++ "- **" ++ mark ++ "**" ++ renderText b
  | .plain b => renderText b

def Section.renderLines (s : Section) : List String :=
  ("**" ++ s.label ++ "**" ++ renderText s.head) :: s.lines.map Line.render

def Rule.renderLines (r : Rule) : List String :=
  ("### " ++ r.id.name ++ " — " ++ r.title) :: (r.sections.map Section.renderLines).flatten ++ r.gap

def Block.renderLines : Block → List String
  | .prose ls => ls.map renderText
  | .rule r => r.renderLines

def Doc.render (d : Doc) : String :=
  String.intercalate "\n" (d.blocks.map Block.renderLines).flatten

/-! ## Reading the structure: what the checks use -/

def Text.refs (t : Text) : List RuleId :=
  t.filterMap fun | .ref r => some r | _ => none

/-- The slots of a citation, in the order written. -/
def slots (parts : List Part) : List Nat :=
  parts.filterMap fun | .num i => some i | .sep _ => none

/-- The citations of a sentence: the value, the form, and the slots of its numbers. -/
def Text.cites (t : Text) : List (ValueId × Nat × List Nat) :=
  t.filterMap fun | .val v form parts => some (v, form, slots parts) | _ => none

/-- The plain words of a sentence. -/
def Text.words (t : Text) : List String :=
  t.filterMap fun | .text w => some w | _ => none

def Line.body : Line → Text
  | .bullet b => b
  | .rung _ _ _ b => b
  | .plain b => b

def Line.refs (l : Line) : List RuleId := Text.refs l.body

/-- Every rule that this rule cites. -/
def Rule.refs (r : Rule) : List RuleId :=
  (r.sections.map fun s => Text.refs s.head ++ (s.lines.map Line.refs).flatten).flatten

/-- Every sentence of the sections of one kind. -/
def Rule.texts (r : Rule) (k : Kind) : List Text :=
  ((r.sections.filter (·.kind == k)).map fun s => s.head :: s.lines.map Line.body).flatten

/-- Every citation of a value in a rule. -/
def Rule.cites (r : Rule) : List (ValueId × Nat × List Nat) :=
  ((r.sections.map fun s => s.head :: s.lines.map Line.body).flatten.map Text.cites).flatten

def Rule.has (r : Rule) (k : Kind) : Bool := r.sections.any (·.kind == k)

def Rule.count (r : Rule) (k : Kind) : Nat := (r.sections.filter (·.kind == k)).length

/-- The levels of the rungs of the score ladder of a rule, in the order written. -/
def Rule.rungs (r : Rule) : List Nat :=
  ((r.sections.filter (·.kind == .score)).map fun s =>
    s.lines.filterMap fun | .rung _ l _ _ => some l | _ => none).flatten

def Doc.rules (d : Doc) : List Rule :=
  d.blocks.filterMap fun | .rule r => some r | .prose _ => none

end DesignRules
