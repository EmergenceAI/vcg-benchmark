import Mathlib

def problem_spec (arr : Array (Array Nat)) (index1 : Nat) (index2 : Nat) (val : Nat) (result : Array (Array Nat)) : Prop :=
  (∀ i, i < arr.size → i ≠ index1 → result[i]! = arr[i]!) ∧
    (∀ j, j < (arr[index1]!).size → j ≠ index2 → (result[index1]!)[j]! = (arr[index1]!)[j]!) ∧
    ((result[index1]!)[index2]! = val)
