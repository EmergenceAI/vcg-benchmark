

@[reducible, simp]
def myMin_precond (x : Int) (y : Int) : Prop :=
  True



@[reducible, simp]
def myMin_postcond (x : Int) (y : Int) (result: Int) (h_precond : myMin_precond (x) (y)) :=
  (x ≤ y → result = x) ∧ (x > y → result = y)
