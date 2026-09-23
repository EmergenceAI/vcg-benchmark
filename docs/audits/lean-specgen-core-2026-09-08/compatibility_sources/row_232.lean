import Mathlib

def problem_spec (a : Array Int) (j : Nat) (result : Array Int) : Prop :=
  (result[j]! = 60) ∧ (∀ k, k < a.size → k ≠ j → result[k]! = a[k]!)
