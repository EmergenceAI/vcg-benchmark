import Mathlib

def problem_spec (x : Int) (y : Int) (result : (Int × Int)) : Prop :=
  result.1 = x + y ∧ result.2 + y = x
