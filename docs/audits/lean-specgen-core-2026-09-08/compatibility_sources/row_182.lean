import Mathlib

def problem_spec (xs : List Int) (target : Int) (result : Nat) : Prop :=
  let allBeforeLess := (List.range result).all (fun i => xs[i]! < target)
    let inBounds := result ≤ xs.length
    let insertedCorrectly :=
      result < xs.length → target ≤ xs[result]!
    inBounds ∧ allBeforeLess ∧ insertedCorrectly
