import Mathlib

def problem_spec (a : Array Int) (result : Bool) : Prop :=
  (∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!) ↔ result
