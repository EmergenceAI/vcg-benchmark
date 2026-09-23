import Mathlib

def problem_spec (height : List Nat) (result : Nat) : Prop :=
  let waterAt := List.range height.length |>.map (fun i =>
      let lmax := List.take (i+1) height |>.foldl Nat.max 0
      let rmax := List.drop i height |>.foldl Nat.max 0
      Nat.min lmax rmax - height[i]!)

    result - (waterAt.foldl (· + ·) 0) = 0 ∧ (waterAt.foldl (· + ·) 0) ≤ result
