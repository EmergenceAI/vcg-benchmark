import Mathlib

def problem_spec (a : Array Int) (result : Int) : Prop :=
  (∀ (k : Nat), k < a.size → result >= a[k]!) ∧ (∃ (k : Nat), k < a.size ∧ result = a[k]!)
