import Mathlib

def problem_spec (l : List Int) (n : Nat) (result : List Int) : Prop :=
  result.length = l.length ∧
    (∀ i : Nat, i < l.length →
      let len := l.length
      let rotated_index := Int.toNat ((Int.ofNat i - Int.ofNat n + Int.ofNat len) % Int.ofNat len)
      result[i]? = l[rotated_index]?)
