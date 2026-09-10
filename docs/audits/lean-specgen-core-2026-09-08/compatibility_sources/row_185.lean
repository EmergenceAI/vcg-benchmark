import Mathlib

def problem_spec (sequence : List Int) (result : Int) : Prop :=
  let subArrays :=
      List.range (sequence.length + 1) |>.flatMap (fun start =>
        List.range (sequence.length - start + 1) |>.map (fun len =>
          sequence.drop start |>.take len))
    let subArraySums := subArrays.filter (· ≠ []) |>.map (·.sum)
    subArraySums.contains result ∧ subArraySums.all (· ≤ result)
