import Mathlib

def problem_spec (a : Array Int) (result : Array Int) : Prop :=
  (result.size = a.size) ∧
    (∀ i, i < a.size → result[i]! = a[i]! * a[i]! * a[i]!)
