import Mathlib

def problem_spec (a1 : Array Nat) (a2 : Array Nat) (result : Array Nat) : Prop :=
  List.Pairwise (· ≤ ·) result.toList ∧
    result.toList.isPerm (a1.toList ++ a2.toList)
