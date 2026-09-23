import Mathlib

def problem_spec (n : Nat) (result : Nat) : Prop :=
  result ∈ [0, 2, 3, 5, 7] ∧
    (result = 0 → (n = 0 ∨ [2, 3, 5, 7].all (n % · ≠ 0))) ∧
    (result ≠ 0 → n ≠ 0 ∧ n % result == 0 ∧ (List.range result).all (fun x => x ∈ [2, 3, 5, 7] → n % x ≠ 0))
