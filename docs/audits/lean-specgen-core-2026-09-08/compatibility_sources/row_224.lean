import Mathlib

def problem_spec (lst : List Int) (result : Bool) : Prop :=
  let len := lst.length
    let validPeaks :=
      List.range len |>.filter (fun p =>
        1 ≤ p ∧ p < len - 1 ∧

        -- check strictly increasing before peak
        (List.range p).all (fun i =>
          lst[i]! < lst[i + 1]!
        ) ∧

        -- check strictly decreasing after peak
        (List.range (len - 1 - p)).all (fun i =>
          lst[p + i]! > lst[p + i + 1]!
        )
      )
    (validPeaks != [] → result) ∧
    (validPeaks.length = 0 → ¬ result)
