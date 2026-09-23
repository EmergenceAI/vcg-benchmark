import Mathlib

def problem_spec (n : Int) (a : Array Int) (result : Bool) : Prop :=
  (∀ i, (hi : i < a.size) → n > a[i]) ↔ result
