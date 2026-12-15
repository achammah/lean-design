import DesignRules.All
open DesignRules

def names (rs : List Rule) : String := "[" ++ String.intercalate ", " (rs.map fun r => "." ++ (r.id.name.replace "-" "_")) ++ "]"

def rising : List Nat → Bool
  | a :: b :: rest => a < b && rising (b :: rest)
  | _ => true

def ladderOk (r : Rule) : Bool :=
  let l := r.rungs
  !r.has .score || (rising l && l.head? == some 0 && l.getLast? == some 10 && l.contains 5)

def coreOk (r : Rule) : Bool :=
  r.count .rule == 1 && r.count .grounding == 1 && r.count .test == 1 && r.count .wrong == 1 && r.count .right == 1

def main : IO Unit := do
  IO.println s!"rules {allRules.length}"
  IO.println s!"order {decide (allRules.map (·.id) = RuleId.all)}"
  IO.println s!"core {names (allRules.filter (!coreOk ·))}"
  IO.println s!"nocrop {names (allRules.filter (!·.has .crop))}"
  IO.println s!"noscore {names (allRules.filter (!·.has .score))}"
  IO.println s!"noweight {names (allRules.filter (!·.has .weight))}"
  IO.println s!"other {names (allRules.filter (·.has .other))}"
  IO.println s!"ladder {names (allRules.filter (!ladderOk ·))}"
  IO.println s!"refs {(allRules.map (·.refs.length)).foldl (· + ·) 0}"
  IO.println s!"selfrefs {names (allRules.filter fun r => r.refs.contains r.id)}"
  for r in allRules.filter (!ladderOk ·) do
    IO.println s!"  {r.id.name} rungs {r.rungs}"
