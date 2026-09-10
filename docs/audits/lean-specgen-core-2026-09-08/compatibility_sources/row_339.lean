import Mathlib

def problem_spec (size : Nat) (result : Nat) : Prop :=
  result - 6 * size * size = 0 ∧ 6 * size * size - result = 0
