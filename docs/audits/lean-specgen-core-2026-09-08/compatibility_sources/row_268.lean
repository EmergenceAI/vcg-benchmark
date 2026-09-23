import Mathlib

def problem_spec (lst : List Nat) (result : Nat) : Prop :=
  result ∈ lst ∧ ∀ x ∈ lst, x ≤ result
