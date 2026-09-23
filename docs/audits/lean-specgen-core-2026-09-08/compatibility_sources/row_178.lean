import Mathlib

def problem_spec (a : Array Int) (e : Int) (result : Nat) : Prop :=
  result ≤ a.size ∧ (result = a.size ∨ a[result]! = e) ∧ (∀ i, i < result → a[i]! ≠ e)
