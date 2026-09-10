import Mathlib

def problem_spec (s : String) (result : String) : Prop :=
  result.length = s.length ∧ result.toList = s.toList.reverse
