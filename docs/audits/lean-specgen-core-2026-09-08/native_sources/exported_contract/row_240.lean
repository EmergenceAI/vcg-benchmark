import Mathlib

@[reducible, simp]
def Abs_precond (x : Int) : Prop :=
  True



@[reducible, simp]
def Abs_postcond (x : Int) (result: Int) (h_precond : Abs_precond (x)) :=
  (x ≥ 0 → x = result) ∧ (x < 0 → x + result = 0)
