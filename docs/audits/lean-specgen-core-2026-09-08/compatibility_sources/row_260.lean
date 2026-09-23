import Mathlib

def problem_spec (a : Array Int) (b : Array Int) (result : Bool) : Prop :=
  (∃ i j, i < a.size ∧ j < b.size ∧ a[i]! = b[j]!) ↔ result
