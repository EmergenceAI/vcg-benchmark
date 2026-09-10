import Mathlib

def problem_spec (s : String) (result : Bool) : Prop :=
  let cs := s.toList
    (result → List.Pairwise (· = ·) cs) ∧
    (¬ result → (cs ≠ [] ∧ cs.any (fun x => x ≠ cs[0]!)))
