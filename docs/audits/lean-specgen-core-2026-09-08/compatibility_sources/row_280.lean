import Mathlib

def problem_spec (s : Array Int) (result : Array Int) : Prop :=
  result.size = s.size ∧ ∀ i, i < s.size → result[i]! = 2 * s[i]!
