import Mathlib

def problem_spec (s : String) (oldChar : Char) (newChar : Char) (result : String) : Prop :=
  let cs := s.toList
    let cs' := result.toList
    result.length = s.length ∧
    (∀ i, i < cs.length →
      (cs[i]! = oldChar → cs'[i]! = newChar) ∧
      (cs[i]! ≠ oldChar → cs'[i]! = cs[i]!))
