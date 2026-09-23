import Mathlib

def problem_spec (X : UInt8) (Y : UInt8) (result : UInt8 × UInt8) : Prop :=
  result.fst = Y ∧ result.snd = X ∧
    (X ≠ Y → result.fst ≠ X ∧ result.snd ≠ Y)
