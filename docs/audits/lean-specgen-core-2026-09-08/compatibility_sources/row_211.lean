import Mathlib

def problem_spec (a : Array Int) (e : Int) (result : Nat) : Prop :=
  (result < a.size) ∧ (a[result]! = e) ∧ (∀ k : Nat, k < result → a[k]! ≠ e)
