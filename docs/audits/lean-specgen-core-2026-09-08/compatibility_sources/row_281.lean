import Mathlib

def problem_spec (nums1 : List Int) (nums2 : List Int) (result : List Int) : Prop :=
  result.length = nums1.length ∧

    (List.range nums1.length |>.all (fun i =>
      let val := nums1[i]!
      let resultVal := result[i]!

      let j := nums2.findIdx? (fun x => x == val)
      match j with
      | none => false
      | some idx =>
        let nextGreater := (List.range (nums2.length - idx - 1)).find? (fun k =>
          let pos := idx + k + 1
          nums2[pos]! > val
        )

        match nextGreater with
        | none => resultVal = -1
        | some offset => resultVal = nums2[idx + offset + 1]!
    )) ∧
    (result.all (fun val =>
      val = -1 ∨ val ∈ nums2
    ))
