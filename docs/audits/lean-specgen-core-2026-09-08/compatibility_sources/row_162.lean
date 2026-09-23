import Mathlib

def problem_spec (a : Array Int) (P : Int -> Bool) (result : Nat) : Prop :=
  result < a.size ∧ P (a[result]!) ∧ (∀ k, k < result → ¬ P (a[k]!))
