import Mathlib

def problem_spec (arr : Array Int) (result : Array Int) : Prop :=
  let firstResZeroIdx := result.toList.idxOf 0
    List.isPerm result.toList arr.toList ∧
    result.toList.take firstResZeroIdx = arr.toList.filter (· ≠ 0) ∧
    result.toList.drop firstResZeroIdx = arr.toList.filter (· = 0)
