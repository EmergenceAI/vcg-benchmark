import Mathlib

def problem_spec (a : Array Int) (result : Array Int) : Prop :=
  List.Pairwise (· ≤ ·) result.toList ∧ List.isPerm result.toList a.toList
