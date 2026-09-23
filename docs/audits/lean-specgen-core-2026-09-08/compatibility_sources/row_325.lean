import Mathlib

def problem_spec (a : Array Int) (offset : Int) (result : Array Int) : Prop :=
  result.size = a.size ∧
    (∀ i : Nat, i < a.size →
      result[i]! = a[Int.toNat ((Int.ofNat i + offset) % (Int.ofNat a.size))]!)
