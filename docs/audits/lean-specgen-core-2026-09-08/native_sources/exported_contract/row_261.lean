

@[reducible, simp]
def CalSum_precond (N : Nat) : Prop :=
  True



@[reducible, simp]
def CalSum_postcond (N : Nat) (result: Nat) (h_precond : CalSum_precond (N)) :=
  2 * result = N * (N + 1)
