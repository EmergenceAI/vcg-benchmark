import Mathlib

def problem_spec (X : Int) (Y : Int) (result : (Int × Int)) : Prop :=
  result.1 = Y ∧ result.2 = X ∧
    (X ≠ Y → result.fst ≠ X ∧ result.snd ≠ Y)
