import Mathlib

def problem_spec (s : String) (result : Bool) : Prop :=
  (result → (s.toList == s.toList.reverse)) ∧
    (¬ result → (s.toList ≠ [] ∧ s.toList != s.toList.reverse))
