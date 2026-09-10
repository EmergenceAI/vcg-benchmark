import Mathlib

def problem_spec (n : Nat) (result : Nat) : Prop :=
  result - (n * (2 * n - 1) * (2 * n + 1)) / 3 = 0 ∧
    (n * (2 * n - 1) * (2 * n + 1)) / 3 - result = 0
