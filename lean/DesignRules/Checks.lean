import DesignRules.All
import DesignRules.Facts

/-!
# DesignRules.Checks: what the kernel proves about the library

Written by hand. Each check is a Boolean function. Each theorem states the EXACT list of the
rules that fail a check, and the kernel proves it. One rule too many or too few in a list
fails the build. So a change of the source that breaks the structure cannot pass unseen.
-/

namespace DesignRules

def ids (rs : List Rule) : List RuleId := rs.map (·.id)

def rising : List Nat → Bool
  | a :: b :: rest => a < b && rising (b :: rest)
  | _ => true

/-- The five sections that every rule owes, each exactly once. -/
def coreOk (r : Rule) : Bool :=
  r.count .rule == 1 && r.count .grounding == 1 && r.count .test == 1 &&
  r.count .wrong == 1 && r.count .right == 1

/-- A score ladder is written as rungs that rise from 0 to 10 and hold the threshold rung 5. -/
def ladderOk (r : Rule) : Bool :=
  let l := r.rungs
  !r.has .score || (rising l && l.head? == some 0 && l.getLast? == some 10 && l.contains 5)

/-- The library holds 198 rules. -/
theorem rule_count : allRules.length = 271 := by decide +kernel

/-- Every id of `RuleId` is the id of exactly one rule, in the order of the files. -/
theorem every_id_once : ids allRules = RuleId.all := by decide +kernel

/-- Every rule holds its rule, its grounding, its test, a wrong and a right example, each once. -/
theorem core_sections : ids (allRules.filter (!coreOk ·)) = [] := by decide +kernel

/-- The rules with no crop. -/
theorem without_crop : ids (allRules.filter (!·.has .crop)) =
    [.FEED_8, .PERF_1, .PERF_2, .PERF_3, .PERF_4, .PERF_5] := by decide +kernel

/-- The rules with no score ladder. -/
theorem without_ladder : ids (allRules.filter (!·.has .score)) =
    [.FEED_8, .METH_1, .METH_2, .METH_3, .METH_4, .METH_5, .METH_6, .METH_7, .METH_8, .METH_9, .METH_10] := by
  decide +kernel

/-- The rules with no weight. -/
theorem without_weight : ids (allRules.filter (!·.has .weight)) =
    [.METH_1, .METH_2, .METH_3, .METH_4, .METH_5, .METH_6, .METH_7, .METH_8, .METH_9, .METH_10] := by
  decide +kernel

/-- The rules whose ladder is written as running text and not as rungs. Every other ladder
    rises from 0 to 10 and holds rung 5. -/
theorem ladder_not_in_rungs : ids (allRules.filter (!ladderOk ·)) =
    [.PERF_1, .PERF_2, .PERF_3, .PERF_4, .PERF_5] := by decide +kernel

/-- The rules that hold a bold line which is none of the eight known labels. -/
theorem unknown_label : ids (allRules.filter (·.has .other)) = [.CRAFT_11, .PERF_2] := by decide +kernel

/-- The count of references from a rule to a rule. Each one names a constructor of `RuleId`,
    so none can point at a rule that does not exist. -/
theorem reference_count : ((allRules.map (·.refs.length)).foldl (· + ·) 0) = 506 := by decide +kernel

/-! ## Values

The kernel never reads a sentence letter by letter here: that costs gigabytes of memory for one
long sentence. It compares numbers and constructors only. A citation holds no number of its own:
its numbers are drawn from the value when the rule file is generated. -/

/-- A citation is well formed when its form exists and its slots are 0, 1, ..., n-1 in order,
    n being the count of numbers of that form. Its sentence then shows every number of the
    value, once and in order, and can show no other number. -/
def citeOk (c : ValueId × Nat × List Nat) : Bool :=
  match c.1.get.forms[c.2.1]? with
  | some f => c.2.2 == List.range f.length
  | none => false

/-- The citations that are not well formed. -/
def badCites (rs : List Rule) : List (RuleId × ValueId) :=
  (rs.map fun r => (r.cites.filter (!citeOk ·)).map fun c => (r.id, c.1)).flatten

/-- Every citation shows exactly the numbers of its value. -/
theorem citations_show_their_value : badCites allRules = [] := by decide +kernel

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

/-- The values that no sentence cites. -/
def cited (rs : List Rule) : List ValueId := (rs.map fun r => r.cites.map (·.1)).flatten

theorem every_value_cited : (ValueId.all.filter fun v => !((cited allRules).contains v)) = [] := by decide +kernel

end DesignRules
