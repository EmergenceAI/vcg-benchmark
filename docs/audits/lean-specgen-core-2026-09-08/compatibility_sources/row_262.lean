import Mathlib

def generatedSpec (x : Nat) : Nat :=
  let rec go (n acc : Nat) : Nat :=
    if n = 0 then acc
    else go (n / 10) (acc + (n % 10))
  go x 0

d > 0

(List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n))) - result = 0 ∧
  result ≤ (List.length (List.filter (fun x => x < n ∧ (sumOfDigits x) % d = 0) (List.range n)))

def problem_spec (n : Nat) (d : Nat) (result : Nat) : Prop :=
  generatedSpec (fun (_ : Nat) (_ : Nat) => result) n d
