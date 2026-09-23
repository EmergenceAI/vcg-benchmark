import Mathlib

def problem_spec (x : Nat) (y : Nat) (result : Int × Int) : Prop :=
  let (r, q) := result;
    (y = 0 → r = Int.ofNat x ∧ q = 0) ∧
    (y ≠ 0 → (q * Int.ofNat y + r = Int.ofNat x) ∧ (0 ≤ r ∧ r < Int.ofNat y) ∧ (0 ≤ q))
