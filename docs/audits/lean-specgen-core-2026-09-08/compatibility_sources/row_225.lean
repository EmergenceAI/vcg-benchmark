import Mathlib

def problem_spec (a : Array Int) (result : Bool) : Prop :=
  (∀ i, (hi : i < a.size - 1) → a[i] ≤ a[i + 1]) ↔ result
