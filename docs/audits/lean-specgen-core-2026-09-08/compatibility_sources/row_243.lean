import Mathlib

def problem_spec (n : Nat) (result : Nat) : Prop :=
  (0 ≤ result ∧ result < 10) ∧
    (n % 10 - result = 0 ∧ result - n % 10 = 0)
