import Mathlib

def problem_spec (a : List Int) (b : List Int) (result : List Int) : Prop :=
  List.Pairwise (· ≤ ·) result ∧
    List.isPerm result (a ++ b)
