

@[reducible, simp]
def Compare_precond (a : Int) (b : Int) : Prop :=
  True



@[reducible, simp]
def Compare_postcond (a : Int) (b : Int) (result: Bool) (h_precond : Compare_precond (a) (b)) :=
  (a = b → result = true) ∧ (a ≠ b → result = false)
