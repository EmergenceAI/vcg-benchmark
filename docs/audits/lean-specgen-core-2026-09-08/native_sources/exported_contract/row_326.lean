import Mathlib

@[reducible, simp]
def Triple_precond (x : Int) : Prop :=
  True



@[reducible, simp]
def Triple_postcond (x : Int) (result: Int) (h_precond : Triple_precond (x)) :=
  result / 3 = x ∧ result / 3 * 3 = result
