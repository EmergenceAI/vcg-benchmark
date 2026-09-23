import Mathlib

def problem_spec (nums : List Int) (result : Int) : Prop :=
  let n := nums.length
    (List.count result nums > n / 2) ∧
    nums.all (fun x => x = result ∨ List.count x nums ≤ n / 2)
