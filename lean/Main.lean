import DesignRules.All
import DesignRules.Facts
open DesignRules

/-- In the rules that are done: the plain words of the rule sentence, the objective test and the
    score ladder that still hold a number. Read by this program, never by the kernel. -/
def looseNumbers : List (String × String) :=
  ((allRules.filter fun r => Facts.valuesDone.contains r.id).map fun r =>
    (((r.texts .rule ++ r.texts .test ++ r.texts .score).map Text.words).flatten.filter
      (fun w => w.any Char.isDigit)).map fun w => (r.id.name, w)).flatten

/-- Writes every rule file from the source. Usage: `lake env lean --run Main.lean <folder>`.
    It refuses to write when a number of a finished rule is left as loose words. -/
def main (args : List String) : IO UInt32 := do
  let loose := looseNumbers
  if !loose.isEmpty then
    IO.eprintln s!"REFUSED: {loose.length} numbers are left as loose words in rules that are marked done:"
    for (r, w) in loose.take 12 do IO.eprintln s!"  {r}: {w.take 110}"
    return 1
  let dir := args.headD "generated"
  IO.FS.createDirAll dir
  for d in docs do
    IO.FS.writeFile (dir ++ "/" ++ d.file) d.render
  IO.println s!"{docs.length} rule files written from the source, {allRules.length} rules, {Facts.valuesDone.length} rules with every number typed, 0 loose numbers"
  return 0
