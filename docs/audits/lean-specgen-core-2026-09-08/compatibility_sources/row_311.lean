import Mathlib

def problem_spec (nums : List Nat) (k : Nat) (result : Nat) : Prop :=
  k > 0  -- k must be positive for non-trivial subarrays

  let subArrays :=
      List.range (nums.length + 1) |>.flatMap (fun start =>
        List.range (nums.length - start + 1) |>.map (fun len =>
          nums.drop start |>.take len))
    let subArrayFreqs := subArrays.map (fun arr => arr.map (fun x => arr.count x))
    let validSubArrays := subArrayFreqs.filter (fun arr => arr.all (fun x => x ≤ k))

    (nums = [] ∧ result = 0) ∨
    (nums ≠ [] ∧
      validSubArrays.any (fun arr => arr.length = result) ∧
      validSubArrays.all (fun arr => arr.length ≤ result))
