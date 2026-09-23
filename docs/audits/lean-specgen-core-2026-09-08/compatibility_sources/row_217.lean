import Mathlib

def problem_spec (l : List Nat) (result : Nat) : Prop :=
  result ∉ l ∧ ∀ candidate : Nat, candidate < result → candidate ∈ l
