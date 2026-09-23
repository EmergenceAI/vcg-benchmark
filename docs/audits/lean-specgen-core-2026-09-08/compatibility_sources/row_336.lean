import Mathlib

def problem_spec (sub : List Int) (main : List Int) (result : Bool) : Prop :=
  (∃ i, i + sub.length ≤ main.length ∧ sub = (main.drop i).take sub.length) ↔ result
