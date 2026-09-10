import Mathlib

def problem_spec (a : Array Int) (result : Int) : Prop :=
  (∀ i : Nat, i < a.size → result <= a[i]!) ∧ (∃ i : Nat, i < a.size ∧ result = a[i]!)
