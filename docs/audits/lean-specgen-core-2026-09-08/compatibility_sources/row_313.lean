import Mathlib

def problem_spec (a : Array Int) (result : Bool) : Prop :=
  let l := a.toList
    (result → List.Pairwise (· = ·) l) ∧
    (¬ result → (l.any (fun x => x ≠ l[0]!)))
