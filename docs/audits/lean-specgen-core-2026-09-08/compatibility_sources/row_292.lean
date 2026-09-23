import Mathlib

def problem_spec (nums : List Int) (result : Nat) : Prop :=
  List.Nodup nums

  def isConsecutive (seq : List Int) : Bool :=
    seq.length = 0 ∨ seq.zipIdx.all (fun (x, i) => x = i + seq[0]!)

  let sorted_nums := nums.mergeSort
    let consec_sublist_lens := List.range nums.length |>.flatMap (fun start =>
      List.range (nums.length - start + 1) |>.map (fun len => sorted_nums.extract start (start + len))) |>.filter isConsecutive |>.map (·.length)

    (nums = [] → result = 0) ∧
    (nums ≠ [] → consec_sublist_lens.contains result ∧ consec_sublist_lens.all (· ≤ result))
