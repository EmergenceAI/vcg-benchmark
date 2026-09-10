import Mathlib

def problem_spec (xs : List Int) (result : List Int) : Prop :=
  List.Pairwise (· ≤ ·) result ∧ List.isPerm xs result
