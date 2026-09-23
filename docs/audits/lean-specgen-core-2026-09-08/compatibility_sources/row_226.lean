import Mathlib

def problem_spec (x : Int) (y : Int) (result : Int) : Prop :=
  (x ≤ y → result = x) ∧ (x > y → result = y)
