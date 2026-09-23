import Mathlib

def problem_spec (s : String) (result : Bool) : Prop :=
  let cs := s.toList
    (∃ x, x ∈ cs ∧ (x = 'z' ∨ x = 'Z')) ↔ result
