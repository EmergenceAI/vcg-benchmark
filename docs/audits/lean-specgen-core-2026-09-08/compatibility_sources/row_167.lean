import Mathlib

def problem_spec (arr : Array Int) (elem : Int) (result : Int) : Prop :=
  (result ≥ 0 →
      arr[result.toNat]! = elem ∧ (arr.toList.drop (result.toNat + 1)).all (· ≠ elem)) ∧
    (result = -1 → arr.toList.all (· ≠ elem))
