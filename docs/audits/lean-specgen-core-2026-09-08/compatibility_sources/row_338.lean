import Mathlib

def problem_spec (a : Array Int) (b : Array Int) (result : Nat) : Prop :=
  (a.any (fun ai => b.any (fun bi => result = (ai - bi).natAbs))) ∧
    (a.all (fun ai => b.all (fun bi => result ≤ (ai - bi).natAbs)))
