import Mathlib

def problem_spec (s : String) (p : String) (result : Bool) : Prop :=
  (result = true ↔ ∀ n : Nat, n < s.toList.length → ((s.toList[n]! = p.toList[n]!) ∨ (p.toList[n]! = '?')))
