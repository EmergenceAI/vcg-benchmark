import Mathlib

def problem_spec (arr : Array Int) (result : Int) : Prop :=
  result - (arr.toList.eraseDups.foldl (· * ·) 1) = 0 ∧
    (arr.toList.eraseDups.foldl (· * ·) 1) - result = 0
