import Mathlib

def problem_spec (nums : List Int) (result : Nat) : Prop :=
  result - nums.eraseDups.length = 0 ∧
    nums.eraseDups.length ≤ result
