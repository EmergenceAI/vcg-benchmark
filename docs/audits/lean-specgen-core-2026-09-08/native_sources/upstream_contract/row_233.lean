

@[reducible, simp]
def MultipleReturns_precond (x : Int) (y : Int) : Prop :=
  True



@[reducible, simp]
def MultipleReturns_postcond (x : Int) (y : Int) (result: (Int × Int)) (h_precond : MultipleReturns_precond (x) (y)) :=
  result.1 = x + y ∧ result.2 + y = x
