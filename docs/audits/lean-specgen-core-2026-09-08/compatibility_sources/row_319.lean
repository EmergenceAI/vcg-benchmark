import Mathlib

def problem_spec (x : List Char) (result : Bool) : Prop :=
  result ↔ ∀ i : Nat, i < x.length → (x[i]! = x[x.length - i - 1]!)
