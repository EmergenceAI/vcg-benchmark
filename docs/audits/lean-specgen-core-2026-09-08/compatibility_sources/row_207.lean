import Mathlib

def problem_spec (digits : List Nat) (result : Nat) : Prop :=
  result - List.foldl (λ acc bit => acc * 2 + bit) 0 digits = 0 ∧
    List.foldl (λ acc bit => acc * 2 + bit) 0 digits - result = 0
