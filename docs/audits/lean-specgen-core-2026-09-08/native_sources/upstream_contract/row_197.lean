

@[reducible, simp]
def SquareRoot_precond (N : Nat) : Prop :=
  True



@[reducible, simp]
def SquareRoot_postcond (N : Nat) (result: Nat) (h_precond : SquareRoot_precond (N)) :=
  result * result ≤ N ∧ N < (result + 1) * (result + 1)
