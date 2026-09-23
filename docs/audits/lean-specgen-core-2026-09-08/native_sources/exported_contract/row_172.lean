

@[reducible, simp]
def myMin_precond (a : Int) (b : Int) : Prop :=
  True



@[reducible, simp]
def myMin_postcond (a : Int) (b : Int) (result: Int) (h_precond : myMin_precond (a) (b)) :=
  (result ≤ a ∧ result ≤ b) ∧
  (result = a ∨ result = b)
