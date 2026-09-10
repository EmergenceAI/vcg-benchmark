import Mathlib

def problem_spec (n : Int) (result : Bool) : Prop :=
  (result → (∃ k : Int, n = 11 * k)) ∧ (¬ result → (∀ k : Int, ¬ n = 11 * k))
