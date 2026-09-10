

@[reducible]
def ifPowerOfFour_precond (n : Nat) : Prop :=
  True



@[reducible]
def ifPowerOfFour_postcond (n : Nat) (result: Bool) (h_precond : ifPowerOfFour_precond (n)) : Prop :=
  result ↔ (∃ m:Nat, n=4^m)
