import Mathlib

def problem_spec (s : Array Int) (result : Array Int) : Prop :=
  (s.size = result.size) ∧ (∀ i : Nat, i < s.size → s[i]! = result[i]!)
