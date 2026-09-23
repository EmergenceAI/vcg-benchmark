import Mathlib

def problem_spec (prices : List Nat) (result : Nat) : Prop :=
  -- All valid transactions have profit ≤ result
    List.Pairwise (fun ⟨pi, i⟩ ⟨pj, j⟩ => i < j → pj - pi ≤ result) prices.zipIdx ∧
    -- result = 0 when no profitable transaction exists (empty, single element, or decreasing prices)
    (result = 0 ↔
      (prices.length ≤ 1 ∨
       prices.zipIdx.all (fun ⟨pi, i⟩ =>
         prices.zipIdx.all (fun ⟨pj, j⟩ => i ≥ j ∨ pj ≤ pi)))) ∧
    -- If result > 0, there exists a transaction achieving it
    (result > 0 → prices.zipIdx.any (fun ⟨pi, i⟩ =>
      prices.zipIdx.any (fun ⟨pj, j⟩ => i < j ∧ pj - pi = result)))
