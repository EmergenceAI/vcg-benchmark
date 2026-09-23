import Mathlib

def problem_spec (lst : List Int) (result : Option Int) : Prop :=
  match result with
    | none => List.Nodup lst
    | some x =>
      lst.count x > 1 ∧
      (lst.filter (fun y => lst.count y > 1)).head? = some x
