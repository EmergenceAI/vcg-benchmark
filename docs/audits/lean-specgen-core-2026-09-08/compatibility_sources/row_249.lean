import Mathlib

def problem_spec (l : List Int) (result : List Int) : Prop :=
  List.Pairwise (· ≤ ·) result ∧ List.isPerm l result
