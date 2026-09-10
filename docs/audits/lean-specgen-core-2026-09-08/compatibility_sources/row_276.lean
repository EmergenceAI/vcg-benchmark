import Mathlib

def problem_spec (arr : Array Int) (k : Nat) (result : Int) : Prop :=
  arr.any (fun x => x = result ∧ x = arr[k - 1]!)
