import Mathlib

def problem_spec (s : Array Nat) (result : Option Nat) : Prop :=
  let xs := s.toList
    match result with
    | none => xs = []
    | some r => r ∈ xs ∧ (∀ x, x ∈ xs → r ≤ x)
