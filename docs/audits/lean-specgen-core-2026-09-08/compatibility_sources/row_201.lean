import Mathlib

def problem_spec (lst : List Int) (result : Int) : Prop :=
  let count := fun x => (lst.filter (fun y => y = x)).length
    let n := lst.length
    let majority := count result > n / 2 ∧ lst.all (fun x => count x ≤ n / 2 ∨ x = result)
    (result = -1 → lst.all (count · ≤ n / 2) ∨ majority) ∧
    (result ≠ -1 → majority)
