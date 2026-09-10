import Mathlib

def problem_spec (a : Array Int) (b : Int) (result : Array Int) : Prop :=
  (List.range' 0 a.size |>.all (fun i => result[i]! = a[i]!)) ∧
    result[a.size]! = b ∧
    result.size = a.size + 1
