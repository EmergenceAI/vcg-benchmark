import Mathlib

def problem_spec (N : Nat) (result : Nat) : Prop :=
  result * result ≤ N ∧ N < (result + 1) * (result + 1)
