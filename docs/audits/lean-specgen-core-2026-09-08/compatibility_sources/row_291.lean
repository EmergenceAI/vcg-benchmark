import Mathlib

def problem_spec (arr1 : List Int) (arr2 : List Int) (result : List Int) : Prop :=
  List.Pairwise (· ≤ ·) result ∧ List.isPerm (arr1 ++ arr2) result
