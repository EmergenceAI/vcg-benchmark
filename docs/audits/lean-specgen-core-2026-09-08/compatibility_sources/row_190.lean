import Mathlib

def problem_spec (a : Array Int) (b : Array Int) (result : Array Int) : Prop :=
  result.size = a.size ∧
    (∀ i, i < result.size → result[i]! = a[i]! % b[i]!)
