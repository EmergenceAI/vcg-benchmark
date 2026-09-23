import Mathlib

def problem_spec (list : List Int) (result : List Int) : Prop :=
  List.Pairwise (· ≤ ·) result ∧ List.isPerm list result
