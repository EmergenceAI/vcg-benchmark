import Mathlib

def problem_spec (nums : List Int) (result : Int) : Prop :=
  let n := nums.length
    let pos1 := nums.idxOf 1
    let posn := nums.idxOf (Int.ofNat n)
    if pos1 > posn then
      pos1 + n = result + 2 + posn
    else
      pos1 + n = result + 1 + posn
