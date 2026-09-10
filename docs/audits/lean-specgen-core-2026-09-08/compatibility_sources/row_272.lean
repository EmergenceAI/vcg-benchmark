import Mathlib

def problem_spec (xs : List Nat) (result : Nat) : Prop :=
  let count := xs.count result
    count > xs.length / 2
