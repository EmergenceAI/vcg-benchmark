import Mathlib

def problem_spec (a : Int) (b : Int) (result : Int) : Prop :=
  (result ≤ a ∧ result ≤ b) ∧
    (result = a ∨ result = b)
