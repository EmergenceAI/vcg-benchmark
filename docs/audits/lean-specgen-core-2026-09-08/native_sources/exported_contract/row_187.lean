import Mathlib

@[reducible, simp]
def containsConsecutiveNumbers_precond (a : Array Int) : Prop :=
  True



@[reducible, simp]
def containsConsecutiveNumbers_postcond (a : Array Int) (result: Bool) (h_precond : containsConsecutiveNumbers_precond (a)) :=
  (∃ i, i < a.size - 1 ∧ a[i]! + 1 = a[i + 1]!) ↔ result
