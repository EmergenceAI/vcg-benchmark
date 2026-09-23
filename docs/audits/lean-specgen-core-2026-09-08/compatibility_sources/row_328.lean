import Mathlib

def generatedSpec : List Nat → Nat
| []       => 0
| d :: ds  => d + 10 * listToNat ds

l1.length > 0 ∧ l2.length > 0 ∧
  (∀ d ∈ l1, d < 10) ∧ (∀ d ∈ l2, d < 10) ∧
  (l1.getLast! ≠ 0 ∨ l1 = [0]) ∧
  (l2.getLast! ≠ 0 ∨ l2 = [0])

listToNat result = listToNat l1 + listToNat l2 ∧
  (∀ d ∈ result, d < 10) ∧
  -- No leading zeros unless the result is zero
  (result.getLast! ≠ 0 ∨ (l1 = [0] ∧ l2 = [0] ∧ result = [0]))

def problem_spec (l1 : List Nat) (l2 : List Nat) (result : List Nat) : Prop :=
  generatedSpec (fun (_ : List Nat) (_ : List Nat) => result) l1 l2
