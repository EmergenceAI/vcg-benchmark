import Mathlib

def problem_spec (nums : List Int) (target : Int) (result : Prod Nat Nat) : Prop :=
  let i := result.fst;
    let j := result.snd;
    (i < j) ∧
    (i < nums.length) ∧ (j < nums.length) ∧
    (nums[i]!) + (nums[j]!) = target
