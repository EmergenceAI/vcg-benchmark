import Mathlib

def problem_spec (x : Int) (result : Bool) : Prop :=
  result = true ↔ ∃ k : Int, x = 2 * k
