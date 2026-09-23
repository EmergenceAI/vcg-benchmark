import Mathlib

@[reducible, simp]
def ComputeIsEven_precond (x : Int) : Prop :=
  True



@[reducible, simp]
def ComputeIsEven_postcond (x : Int) (result: Bool) (h_precond : ComputeIsEven_precond (x)) :=
  result = true ↔ ∃ k : Int, x = 2 * k
