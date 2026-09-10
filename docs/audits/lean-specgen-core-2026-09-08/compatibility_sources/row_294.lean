import Mathlib

def problem_spec (a : Array Int) (x : Nat) (result : Int × Nat) : Prop :=
  let (m, p) := result;
    (x ≤ p ∧ p < a.size) ∧
    (∀ i, i < x → a[i]! ≤ m) ∧
    (∃ i, i < x ∧ a[i]! = m) ∧
    ((p < a.size - 1) → (∀ i, i < p → a[i]! < a[p]!)) ∧
    ((∀ i, x ≤ i → i < a.size → a[i]! ≤ m) → p = a.size - 1)
