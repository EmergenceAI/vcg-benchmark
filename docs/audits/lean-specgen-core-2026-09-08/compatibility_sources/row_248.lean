import Mathlib

def problem_spec (n : Nat) (result : Int × Float) : Prop :=
  (n = 0 → result == (0, 0.0)) ∧
    (n > 0 →
      result.1 == n * (n + 1) / 2 ∧
      result.2 == ((n * (n + 1) / 2).toFloat) / (n.toFloat))
