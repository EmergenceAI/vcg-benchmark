import Mathlib

def problem_spec (arr : Array Int) (i : Int) (j : Int) (result : Array Int) : Prop :=
  (result[Int.toNat i]! = arr[Int.toNat j]!) ∧
    (result[Int.toNat j]! = arr[Int.toNat i]!) ∧
    (∀ (k : Nat), k < arr.size → k ≠ Int.toNat i → k ≠ Int.toNat j → result[k]! = arr[k]!)
