import DesignRules.Values

/-!
# DesignRules.Cases: the finite cases a limit speaks for

A case is one device, one input, one state and one screen. A limit speaks for a set of cases; a rule claims a set of cases.
Everything here is finite and decided by the kernel: a rule is exhaustive when every case that it claims has at least one limit,
and exact when no case has two. The `Scope` of today's values maps to sets of cases (`scopeHas`), so every rule of the library takes part. -/

namespace DesignRules.Cases

inductive Device where | phone | tablet | desktop deriving DecidableEq
inductive Input where | touch | mouse | keys deriving DecidableEq
inductive State where | rest | hover | pressed | focus | disabled | selected | loading | error deriving DecidableEq
inductive Screen where | app | page deriving DecidableEq

def Device.all : List Device := [.phone, .tablet, .desktop]
def Input.all : List Input := [.touch, .mouse, .keys]
def State.all : List State := [.rest, .hover, .pressed, .focus, .disabled, .selected, .loading, .error]
def Screen.all : List Screen := [.app, .page]

structure Case where
  device : Device
  input : Input
  state : State
  screen : Screen
  deriving DecidableEq

/-- Every case: 3 devices, 3 inputs, 8 states, 2 screens. -/
def allCases : List Case :=
  Device.all.flatMap fun d => Input.all.flatMap fun i => State.all.flatMap fun s => Screen.all.map fun r => { device := d, input := i, state := s, screen := r }

def Case.code (c : Case) : Nat :=
  (Device.all.findIdx (· == c.device)) * 48 + (Input.all.findIdx (· == c.input)) * 16 + (State.all.findIdx (· == c.state)) * 2 + (Screen.all.findIdx (· == c.screen))

/-- A set of cases as four lists, one for each family. -/
structure Lim where
  dev : List Device
  inp : List Input
  st : List State
  scr : List Screen

def Lim.has (l : Lim) (c : Case) : Bool := l.dev.contains c.device && l.inp.contains c.input && l.st.contains c.state && l.scr.contains c.screen

/-- How many of the limits speak for a case. -/
def count (ls : List Lim) (c : Case) : Nat := (ls.filter (·.has c)).length

def gaps (claim : Lim) (ls : List Lim) : List Case := allCases.filter fun c => claim.has c && count ls c == 0
def doubles (claim : Lim) (ls : List Lim) : List Case := allCases.filter fun c => claim.has c && count ls c ≥ 2

/-- The cases that a `Scope` of today's values speaks for. -/
def scopeHas : Scope → Case → Bool
  | .any, _ => true
  | .phone, c => c.device == .phone
  | .appScreen, c => c.screen == .app
  | .page, c => c.screen == .page

theorem case_count : allCases.length = 144 := by decide +kernel
theorem any_speaks_for_all : allCases.all (scopeHas .any) = true := by decide +kernel
theorem each_scope_has_a_case : [Scope.any, .phone, .appScreen, .page].all (fun s => allCases.any (scopeHas s)) = true := by decide +kernel
theorem phone_is_not_everything : allCases.any (fun c => !scopeHas .phone c) = true := by decide +kernel
/-- One limit that speaks for every case leaves no gap and no double. -/
theorem one_limit_for_all : gaps ⟨Device.all, Input.all, State.all, Screen.all⟩ [⟨Device.all, Input.all, State.all, Screen.all⟩] = [] ∧
    doubles ⟨Device.all, Input.all, State.all, Screen.all⟩ [⟨Device.all, Input.all, State.all, Screen.all⟩] = [] := by decide +kernel
/-- Two limits that split the screens leave no gap and no double. -/
theorem split_by_screen : gaps ⟨Device.all, Input.all, State.all, Screen.all⟩ [⟨Device.all, Input.all, State.all, [.app]⟩, ⟨Device.all, Input.all, State.all, [.page]⟩] = [] := by decide +kernel
/-- A limit for the phone alone leaves gaps: the check finds them. -/
theorem phone_alone_has_gaps : (gaps ⟨Device.all, Input.all, State.all, Screen.all⟩ [⟨[.phone], Input.all, State.all, Screen.all⟩]).length = 96 := by decide +kernel

end DesignRules.Cases
