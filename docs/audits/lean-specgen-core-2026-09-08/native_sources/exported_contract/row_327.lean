

@[reducible, simp]
def ComputeAvg_precond (a : Int) (b : Int) : Prop :=
  True



@[reducible, simp]
def ComputeAvg_postcond (a : Int) (b : Int) (result: Int) (h_precond : ComputeAvg_precond (a) (b)) :=
  2 * result = a + b - ((a + b) % 2)
