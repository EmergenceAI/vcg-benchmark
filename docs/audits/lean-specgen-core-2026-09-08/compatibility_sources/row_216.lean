import Mathlib

def problem_spec (n : Nat) (result : Bool) : Prop :=
  result ↔ ∃ i : Nat, i * i = n
