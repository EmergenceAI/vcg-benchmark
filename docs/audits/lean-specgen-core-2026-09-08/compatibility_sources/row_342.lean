import Mathlib

def problem_spec (a : Int) (b : Int) (result : Bool) : Prop :=
  (a = b → result = true) ∧ (a ≠ b → result = false)
