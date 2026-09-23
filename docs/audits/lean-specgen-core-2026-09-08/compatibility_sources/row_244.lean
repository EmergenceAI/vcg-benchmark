import Mathlib

def problem_spec (s : List Nat) (result : Nat) : Prop :=
  ¬ List.elem result s ∧ (∀ k : Nat, k < result → List.elem k s)
