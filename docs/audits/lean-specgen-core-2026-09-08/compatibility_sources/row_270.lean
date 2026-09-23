import Mathlib

def problem_spec (a : Array Int) (result : Array Int) : Prop :=
  (result.size = a.size) ∧ (∀ i : Nat, i < a.size → result[i]! = a[a.size - 1 - i]!)
