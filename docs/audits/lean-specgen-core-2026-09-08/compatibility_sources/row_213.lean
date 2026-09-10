import Mathlib

def problem_spec (a : Array Int) (b : Array Int) (result : Array Int) : Prop :=
  (result.size = a.size) ∧ (∀ i : Nat, i < a.size → a[i]! + b[i]! = result[i]!)
