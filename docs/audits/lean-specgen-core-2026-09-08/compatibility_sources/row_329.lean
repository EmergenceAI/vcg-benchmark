import Mathlib

def problem_spec (x : Int) (result : Int) : Prop :=
  result / 3 = x ∧ result / 3 * 3 = result
