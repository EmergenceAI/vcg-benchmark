import Mathlib

def problem_spec (xs : List Int) (result : Int) : Prop :=
  -- Find all possible subarrays and their sums
    let subarray_sums := List.range (xs.length + 1) |>.flatMap (fun start =>
      List.range' 1 (xs.length - start) |>.map (fun len =>
        ((xs.drop start).take len).sum
      ))

    -- Check if there exists a subarray with sum equal to result
    let has_result_subarray := subarray_sums.any (fun sum => sum == result)


    -- Check if result is the maximum among all subarray sums
    let is_maximum := subarray_sums.all (· ≤ result)

    match xs with
    | [] => result == 0
    | _ => has_result_subarray ∧ is_maximum
