import Mathlib

def problem_spec (a : Array Int) (result : Array Int) : Prop :=
  a.size > 0 ∧ result.size = a.size - 1 ∧ (∀ i : Nat, i < result.size → result[i]! = a[i + 1]!)
