

@[reducible, simp]
def DoubleQuadruple_precond (x : Int) : Prop :=
  True



@[reducible, simp]
def DoubleQuadruple_postcond (x : Int) (result: (Int × Int)) (h_precond : DoubleQuadruple_precond (x)) :=
  result.fst = 2 * x ∧ result.snd = 2 * result.fst
