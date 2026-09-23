import Mathlib

@[reducible, simp]
def isPerfectSquare_precond (n : Nat) : Prop :=
  True



@[reducible, simp]
def isPerfectSquare_postcond (n : Nat) (result : Bool) : Prop :=
  result ↔ ∃ i : Nat, i * i = n
