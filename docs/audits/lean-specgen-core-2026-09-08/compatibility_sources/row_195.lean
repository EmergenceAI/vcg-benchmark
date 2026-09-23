import Mathlib

def problem_spec (src : Array Int) (sStart : Nat) (dest : Array Int) (dStart : Nat) (len : Nat) (result : Array Int) : Prop :=
  result.size = dest.size ∧
    (∀ i, i < dStart → result[i]! = dest[i]!) ∧
    (∀ i, dStart + len ≤ i → i < result.size → result[i]! = dest[i]!) ∧
    (∀ i, i < len → result[dStart + i]! = src[sStart + i]!)
