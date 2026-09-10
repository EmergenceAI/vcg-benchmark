import Mathlib

def problem_spec (str1 : List Char) (str2 : List Char) (result : List Char) : Prop :=
  (result.length ≤ str1.length) ∧ (result = str1.take result.length) ∧
    (result.length ≤ str2.length) ∧ (result = str2.take result.length) ∧
    (result.length = str1.length ∨ result.length = str2.length ∨
      (str1[result.length]? ≠ str2[result.length]?))
