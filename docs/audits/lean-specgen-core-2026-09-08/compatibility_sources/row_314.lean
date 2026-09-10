import Mathlib

def problem_spec (nums : List Int) (target : Int) (result : Option (Nat × Nat)) : Prop :=
  match result with
      | none => List.Pairwise (· + · ≠ target) nums
      | some (i, j) =>
          i < j ∧
          j < nums.length ∧
          nums[i]! + nums[j]! = target ∧
          -- Lexicographically first: no valid pair (i', j') with i' < i exists
          (nums.take i).zipIdx.all (fun ⟨a, i'⟩ =>
            (nums.drop (i' + 1)).all (fun b => a + b ≠ target)) ∧
          -- For this i, j is the smallest valid partner
          ((nums.drop (i + 1)).take (j - i - 1)).all (fun b => nums[i]! + b ≠ target)
