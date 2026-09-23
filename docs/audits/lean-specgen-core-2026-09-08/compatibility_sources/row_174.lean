import Mathlib

def problem_spec (x : Int) (result : (Int × Int)) : Prop :=
  result.fst = 2 * x ∧ result.snd = 2 * result.fst
