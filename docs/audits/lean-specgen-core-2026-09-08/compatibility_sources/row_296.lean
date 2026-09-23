import Mathlib

def problem_spec (a : Array Int) (key : Int) (result : Nat) : Prop :=
  result ≤ a.size ∧
    ((a.take result).all (fun x => x < key)) ∧
    ((a.drop result).all (fun x => x ≥ key))
