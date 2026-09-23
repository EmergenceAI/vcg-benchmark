import Mathlib

def decodeRLE (lst : List (Char × Nat)) : String :=
  match lst with
  | [] => ""
  | (ch, cnt) :: tail =>
    let repeated := String.mk (List.replicate cnt ch)
    repeated ++ decodeRLE tail

def problem_spec (s : String) (result : List (Char × Nat)) : Prop :=
  (∀ pair ∈ result, pair.snd > 0) ∧
    (∀ i : Nat, i < result.length - 1 → (result[i]!).fst ≠ (result[i+1]!).fst) ∧
    decodeRLE result = s
