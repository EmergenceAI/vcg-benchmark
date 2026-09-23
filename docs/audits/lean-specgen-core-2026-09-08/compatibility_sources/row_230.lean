import Mathlib

def problem_spec (s : List Int) (result : List Int) : Prop :=
  -- Contains exactly the elements of the set
    result.all (fun a => a ∈ s) ∧ s.all (fun a => a ∈ result) ∧
    -- All elements are unique in the result
    result.all (fun a => result.count a = 1) ∧
    -- The order of elements in the result is preserved
    List.Pairwise (fun a b => (result.idxOf a < result.idxOf b) → (s.idxOf a < s.idxOf b)) result
