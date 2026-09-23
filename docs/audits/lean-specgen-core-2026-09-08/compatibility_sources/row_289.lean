import Mathlib

def problem_spec (n : Int) (result : Bool) : Prop :=
  let absN := Int.natAbs n;
    (n % 8 == 0 ∨ ∃ i, absN / (10^i) % 10 == 8) ↔ result
