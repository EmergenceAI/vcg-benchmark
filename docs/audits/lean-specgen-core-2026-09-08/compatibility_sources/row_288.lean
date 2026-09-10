import Mathlib

def problem_spec (numbers : Array Int) (threshold : Int) (result : Nat) : Prop :=
  result - numbers.foldl (fun count n => if n < threshold then count + 1 else count) 0 = 0 ∧
    numbers.foldl (fun count n => if n < threshold then count + 1 else count) 0 - result = 0
