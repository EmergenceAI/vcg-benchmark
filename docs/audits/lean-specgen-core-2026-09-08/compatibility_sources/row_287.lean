import Mathlib

def problem_spec (numbers : List Int) (result : Int) : Prop :=
  let subArraySums :=
      List.range (numbers.length + 1) |>.flatMap (fun start =>
        List.range (numbers.length - start + 1) |>.map (fun len =>
          numbers.drop start |>.take len |>.sum))
    subArraySums.contains result ∧ subArraySums.all (· ≤ result)
