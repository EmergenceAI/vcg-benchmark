import Mathlib

def problem_spec (n : Nat) (result : Bool) : Prop :=
  result ↔ (∃ m:Nat, n=4^m)
