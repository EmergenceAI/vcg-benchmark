import Mathlib

def problem_spec (x : Int) (result : Int) : Prop :=
  (x ≥ 0 → x = result) ∧ (x < 0 → x + result = 0)
