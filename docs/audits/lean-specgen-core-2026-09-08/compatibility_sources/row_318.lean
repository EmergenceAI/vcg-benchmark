import Mathlib

def problem_spec (a : Array Int) (result : Array Int) : Prop :=
  result[4]! = (a[4]!) + 3 ∧
    result[7]! = 516 ∧
    (∀ i, i < a.size → i ≠ 4 → i ≠ 7 → result[i]! = a[i]!)
