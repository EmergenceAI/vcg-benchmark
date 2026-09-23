import Mathlib

def problem_spec (nums : List Int) (result : Bool) : Prop :=
  let nums' := nums.zipIdx
    (result →
      nums'.any (fun (x, i) =>
        nums'.any (fun (y, j) =>
          nums'.any (fun (z, k) =>
            i < j ∧ j < k ∧ x < y ∧ y < z
          )
        )
      ))
    ∧
    (¬ result → nums'.all (fun (x, i) =>
      nums'.all (fun (y, j) =>
        nums'.all (fun (z, k) =>
          i ≥ j ∨ j ≥ k ∨ x ≥ y ∨ y ≥ z
        )
      )
    ))
