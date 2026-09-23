

@[reducible, simp]
def cubeSurfaceArea_precond (size : Nat) : Prop :=
  True



@[reducible, simp]
def cubeSurfaceArea_postcond (size : Nat) (result: Nat) (h_precond : cubeSurfaceArea_precond (size)) :=
  result - 6 * size * size = 0 ∧ 6 * size * size - result = 0
