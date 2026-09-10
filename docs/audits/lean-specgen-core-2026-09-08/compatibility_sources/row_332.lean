import Mathlib

def problem_spec (n : Nat) (result : Bool) : Prop :=
  (result → (List.range' 2 (n - 2)).all (fun k => n % k ≠ 0)) ∧
    (¬ result → (List.range' 2 (n - 2)).any (fun k => n % k = 0))
