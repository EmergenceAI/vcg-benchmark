import Mathlib

def problem_spec (arr : Array Int) (k : Int) (result : Array Int) : Prop :=
  (∀ i : Nat, i < arr.size → (arr[i]! > k → result[i]! = -1)) ∧
    (∀ i : Nat, i < arr.size → (arr[i]! ≤ k → result[i]! = arr[i]!))
