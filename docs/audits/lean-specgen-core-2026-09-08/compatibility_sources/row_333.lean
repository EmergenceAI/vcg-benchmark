import Mathlib

def problem_spec (oline : Array Char) (l : Nat) (nl : Array Char) (p : Nat) (atPos : Nat) (result : Array Char) : Prop :=
  result.size = l + p ∧
    (List.range p).all (fun i => result[atPos + i]! = nl[i]!) ∧
    (List.range atPos).all (fun i => result[i]! = oline[i]!) ∧
    (List.range (l - atPos)).all (fun i => result[atPos + p + i]! = oline[atPos + i]!)
