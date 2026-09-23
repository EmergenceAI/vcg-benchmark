import Mathlib

def problem_spec (nums : List Nat) (result : Nat) : Prop :=
  let n := nums.length
    (result ∈ List.range (n + 1)) ∧
    ¬(result ∈ nums) ∧
    ∀ x, (x ∈ List.range (n + 1)) → x ≠ result → x ∈ nums
