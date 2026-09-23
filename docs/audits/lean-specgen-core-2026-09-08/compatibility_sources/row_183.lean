import Mathlib

def problem_spec (a : Array Int) (b : Array Int) (result : Int) : Prop :=
  let allSubseq (arr : Array Int) := (arr.foldl fun acc x => acc ++ acc.map (fun sub => x :: sub)) [[]] |>.map List.reverse
    let subseqA := allSubseq a
    let subseqB := allSubseq b
    let commonSubseqLens := subseqA.filter (fun l => subseqB.contains l) |>.map (·.length)
    commonSubseqLens.contains result ∧ commonSubseqLens.all (· ≤ result)
