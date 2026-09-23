import Mathlib

def problem_spec (nums : List Int) (k : Nat) (result : List Int) : Prop :=
  -- Result contains exactly k elements
    result.length = k ∧

    -- All elements in result appear in the original list
    result.all (· ∈ nums) ∧

    -- All elements in result are distinct
    List.Pairwise (· ≠ ·) result ∧

    -- For any element in result and any element not in result, the frequency of the
    -- element in result is greater or equal (simplified: no tie-breaking constraint on ordering)
    (result.all (fun x =>
      nums.all (fun y =>
        y ∈ result ∨ nums.count x ≥ nums.count y
      ))) ∧

    -- Elements in result are ordered by non-increasing frequency
    List.Pairwise (fun (x, i) (y, j) =>
      i < j → nums.count x ≥ nums.count y
    ) result.zipIdx
