import Mathlib

def problem_spec (a : Array Int) (result : Array Int) : Prop :=
  result.size = a.size ∧
    result[0]! = a[a.size - 1]! ∧
    result[result.size - 1]! = a[0]! ∧
    (List.range (result.size - 2)).all (fun i => result[i + 1]! = a[i + 1]!)
