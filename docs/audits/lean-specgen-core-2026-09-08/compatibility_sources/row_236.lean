import Mathlib

def problem_spec (nums : List Nat) (result : (List Nat × List Nat)) : Prop :=
  let evens := result.fst
    let odds := result.snd
    -- All elements from nums are in evens ++ odds, no extras
    evens ++ odds = nums.filter (fun n => n % 2 == 0) ++ nums.filter (fun n => n % 2 == 1) ∧
    evens.all (fun n => n % 2 == 0) ∧
    odds.all (fun n => n % 2 == 1)
