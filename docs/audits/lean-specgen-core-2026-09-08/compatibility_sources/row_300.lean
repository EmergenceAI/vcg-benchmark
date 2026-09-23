import Mathlib

def problem_spec (nums : List Int) (result : Int) : Prop :=
  let sublists := nums.sublists.filter (· ≠ [])
    let products := sublists.map (List.foldl (· * ·) 1)
    products.contains result ∧ products.all (· ≤ result)
