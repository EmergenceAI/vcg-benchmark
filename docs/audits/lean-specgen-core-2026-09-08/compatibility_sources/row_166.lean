import Mathlib

def problem_spec (arr : List Int) (result : List Int) : Prop :=
  List.isPerm arr.eraseDups result ∧ List.Pairwise (· ≤ ·) result
