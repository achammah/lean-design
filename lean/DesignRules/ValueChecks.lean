import DesignRules.Values
import DesignRules.Facts

/-!
# DesignRules.ValueChecks: the values do not contradict each other

The theorems that depend only on the values (`Values.lean`) and the pairs declared in `Facts.lean`. They are in their own file so that a change of the
words of a rule does not run them again: the build of this file starts again only when a value or a fact changes. The statements are those of the old `Checks.lean`, unchanged. -/

namespace DesignRules

def overlap (a b : Scope) : Bool := a == b || a == .any || b == .any

/-- The value at the top of the chain of `refines` that starts at `v`. The chain is followed for
    at most `fuel` links. -/
def rootIn : Nat → ValueId → ValueId
  | 0, v => v
  | n + 1, v => match v.get.refines with
    | some p => rootIn n p
    | none => v

def root (v : ValueId) : ValueId := rootIn 8 v

/-- No chain of `refines` is longer than the 8 links that `root` follows: every root refines nothing. -/
theorem chains_end : (ValueId.all.filter fun v => (root v).get.refines.isSome) = [] := by decide +kernel

/-- A pair that one family joins only through a third value, while the text states no relation
    between the two: `Facts.apartToday` names each such pair. -/
def apart (a b : ValueId) : Bool :=
  Facts.apartToday.contains (a, b) || Facts.apartToday.contains (b, a)

/-- Two values are linked when they belong to one family: the same root. A family is one value
    with what narrows it, states its exception, or gives its tolerance at the pass line.
    A pair named in `Facts.apartToday` is not linked. -/
def linked (a b : ValueId) : Bool := root a == root b && !apart a b

def isSet (r : Rel) : Bool := r == .oneOf || r == .never

/-- Two values on the same thing, in scopes that overlap, that do not say the same,
    and that no chain of `refines` joins in one family. Two norms always count.
    A target counts against another value only when both name the members of a set. -/
def clash (a b : ValueId) : Bool :=
  a.get.q == b.get.q && overlap a.get.scope b.get.scope && !linked a b &&
  (a.get.forms != b.get.forms || a.get.rel != b.get.rel) &&
  ((a.get.role == .norm && b.get.role == .norm) || (isSet a.get.rel && isSet b.get.rel))

def clashesWith (a : ValueId) : List ValueId → List (ValueId × ValueId)
  | [] => []
  | b :: bs => if clash a b then (a, b) :: clashesWith a bs else clashesWith a bs

def conflicts : List ValueId → List (ValueId × ValueId)
  | [] => []
  | a :: rest => clashesWith a rest ++ conflicts rest

/-- The exact list of the values that conflict today is the list that `Facts.conflictsToday` states. -/
theorem value_conflicts : conflicts ValueId.all = Facts.conflictsToday := by decide +kernel

end DesignRules
