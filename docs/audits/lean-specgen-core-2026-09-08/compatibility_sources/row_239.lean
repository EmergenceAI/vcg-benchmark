import Mathlib

def problem_spec (a : Int) (b : Int) (c : Int) (result : Int) : Prop :=
  (result <= a ∧ result <= b ∧ result <= c) ∧
    (result = a ∨ result = b ∨ result = c)
