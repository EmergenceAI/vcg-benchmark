import Mathlib

def problem_spec (xs : List Int) (result : Int) : Prop :=
  xs ≠ []

  let count := fun x => xs.countP (fun y => y = x)
    result ∈ xs ∧
    xs.all (fun x => count x ≤ count result) ∧
    ((xs.filter (fun x => count x = count result)).head? = some result)
