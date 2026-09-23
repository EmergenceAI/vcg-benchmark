import Mathlib

def problem_spec (a : Int) (b : Int) (result : Int) : Prop :=
  result - a * b = 0 ∧ a * b - result = 0
