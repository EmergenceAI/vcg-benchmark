import Mathlib

def problem_spec (n : Nat) (primes : List Nat) (result : List (Nat × Nat)) : Prop :=
  (n = result.foldl (fun acc (p, e) => acc * p ^ e) 1) ∧
    result.all (fun (p, _) => p ∈ primes) ∧
    primes.all (fun p => result.any (fun pair => pair.1 = p))
