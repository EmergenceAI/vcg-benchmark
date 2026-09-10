import Mathlib

def problem_spec (X : Int) (Y : Int) (result : Int × Int) : Prop :=
  result.fst = Y ∧ result.snd = X ∧
    (X ≠ Y → result.fst ≠ X ∧ result.snd ≠ Y)
