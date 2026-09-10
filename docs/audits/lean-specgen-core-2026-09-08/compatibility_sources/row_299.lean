import Mathlib

def problem_spec (a : Array Int) (b : Array Int) (result : Array Int) : Prop :=
  result.size = a.size + b.size
      ∧ (∀ k, k < a.size → result[k]! = a[k]!)
      ∧ (∀ k, k < b.size → result[k + a.size]! = b[k]!)
