import Mathlib

def pow (base : Int) (exp : Nat) : Int :=
  match exp with
  | 0 => 1
  | n+1 => base * pow base n

def problem_spec (n : Int) (result : Bool) : Prop :=
  if result then ∃ (x : Nat), (pow 2 x = n) ∧ (n > 0)
    else ¬ (∃ (x : Nat), (pow 2 x = n) ∧ (n > 0))
