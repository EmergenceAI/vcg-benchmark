import Mathlib

def problem_spec (arr : Array Int) (target : Int) (result : Int) : Prop :=
  (result ≥ 0 →
      arr[result.toNat]! = target ∧
      (∀ i : Nat, i < result.toNat → arr[i]! ≠ target)) ∧
    (result = -1 →
      (∀ i : Nat, i < arr.size → arr[i]! ≠ target))
