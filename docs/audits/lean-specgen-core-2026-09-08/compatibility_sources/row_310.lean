import Mathlib

def problem_spec (n : Int) (result : Bool) : Prop :=
  (result → n % 2 = 0) ∧ (¬ result → n % 2 ≠ 0)
