import Mathlib

def problem_spec (N : Nat) (result : Nat) : Prop :=
  2 * result = N * (N + 1)
