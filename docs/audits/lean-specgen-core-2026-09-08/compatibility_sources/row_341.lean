import Mathlib

def problem_spec (a : Array Int) (key : Int) (result : Int) : Prop :=
  (result = -1 ∨ (result ≥ 0 ∧ result < Int.ofNat a.size))
    ∧ ((result ≠ -1) → (a[(Int.toNat result)]! = key ∧ ∀ (i : Nat), i < Int.toNat result → a[i]! ≠ key))
    ∧ ((result = -1) → ∀ (i : Nat), i < a.size → a[i]! ≠ key)
