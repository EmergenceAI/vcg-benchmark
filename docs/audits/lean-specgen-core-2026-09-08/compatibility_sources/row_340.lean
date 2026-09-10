import Mathlib

def problem_spec (s : Array Int) (k : Nat) (result : Array Int) : Prop :=
  result.size = s.size - 1 ∧
    (∀ i, i < k → result[i]! = s[i]!) ∧
    (∀ i, i < result.size → i ≥ k → result[i]! = s[i + 1]!)
