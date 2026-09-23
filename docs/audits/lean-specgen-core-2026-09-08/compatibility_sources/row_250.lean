import Mathlib

def problem_spec (n : Nat) (result : Nat) : Prop :=
  15 * result = n * (2 * n + 1) * (7 + 24 * n^3 - 12 * n^2 - 14 * n)
