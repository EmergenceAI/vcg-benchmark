import Mathlib

def problem_spec (lst : List Nat) (target : Nat) (result : List Nat) : Prop :=
  -- 1. All elements equal to target are removed from the result.
    -- 2. All other elements are preserved in order.
    -- 3. No new elements are added.

    -- Helper predicate: result contains exactly the elements of lst that are not equal to target, in order
    let lst' := lst.filter (fun x => x ≠ target)
    result.zipIdx.all (fun (x, i) =>
      match lst'[i]? with
      | some y => x = y
      | none => false) ∧ result.length = lst'.length
