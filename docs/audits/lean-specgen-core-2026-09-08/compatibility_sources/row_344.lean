import Mathlib

def problem_spec (s1 : String) (s2 : String) (result : String) : Prop :=
  let allSubseq (arr : List Char) := (arr.foldl fun acc x => acc ++ acc.map (fun sub => x :: sub)) [[]] |>.map List.reverse
    let subseqA := allSubseq s1.toList
    let subseqB := allSubseq s2.toList
    let commonSubseq := subseqA.filter (fun l => subseqB.contains l)
    commonSubseq.contains result.toList ∧ commonSubseq.all (fun l => l.length ≤ result.length)
