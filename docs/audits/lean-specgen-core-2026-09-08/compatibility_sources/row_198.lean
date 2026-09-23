import Mathlib

def problem_spec (nums : List Int) (result : Int) : Prop :=
  nums.length > 0 ∧ nums.any (fun x => nums.count x > nums.length / 2)

  let n := nums.length
    (nums.count result) > n / 2
    ∧ ∀ x ∈ nums, x ≠ result → nums.count x ≤ n / 2
