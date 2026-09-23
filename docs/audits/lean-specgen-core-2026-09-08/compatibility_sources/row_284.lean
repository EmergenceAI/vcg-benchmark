import Mathlib

def problem_spec (operations : List Int) (result : (Array Int × Bool)) : Prop :=
  let s := result.1
    let result := result.2
    s.size = operations.length + 1 ∧
    s[0]? = some 0 ∧
    (List.range (s.size - 1)).all (fun i => s[i + 1]? = some (s[i]! + operations[i]!)) ∧
    ((result = true) → ((List.range (operations.length)).any (fun i => s[i + 1]! < 0))) ∧
    ((result = false) → s.all (· ≥ 0))
