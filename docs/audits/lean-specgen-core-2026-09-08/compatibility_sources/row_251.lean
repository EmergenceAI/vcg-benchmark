import Mathlib

def problem_spec (xs : List Int) (result : Array Int) : Prop :=
  result.size = xs.length ∧ ∀ (i : Nat), i < xs.length → result[i]! = xs[i]!
