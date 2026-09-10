import Mathlib

def problem_spec (a : Array (Array Int)) (key : Int) (result : (Int × Int)) : Prop :=
  a.size > 0 ∧
    (a[0]!).size > 0 ∧  -- non-empty inner arrays
    List.Pairwise (·.size = ·.size) a.toList ∧
    a.all (fun x => List.Pairwise (· ≤ ·) x.toList) ∧
    (List.range (a[0]!.size)).all (fun i =>
      List.Pairwise (· ≤ ·) (a.map (fun x => x[i]!)).toList
    )

  let (m, n) := result;
    (m ≥ 0 ∧ m < a.size ∧ n ≥ 0 ∧ n < (a[0]!).size ∧ get2d a m n = key) ∨
    (m = -1 ∧ n = -1 ∧ a.all (fun x => x.all (fun e => e ≠ key)))
