import Mathlib

def problem_spec (intervals : List (Prod Int Int)) (result : List (Prod Int Int)) : Prop :=
  -- Check that all original intervals are covered by some result interval
    let covered := intervals.all (fun (s, e) =>
      result.any (fun (rs, re) => rs ≤ s ∧ e ≤ re))

    -- Check that no intervals in the result overlap
    let rec noOverlap (l : List (Prod Int Int)) : Bool :=
      match l with
      | [] | [_] => true
      | (_, e1) :: (s2, e2) :: rest => e1 < s2 && noOverlap ((s2, e2) :: rest)

    covered ∧ noOverlap result
