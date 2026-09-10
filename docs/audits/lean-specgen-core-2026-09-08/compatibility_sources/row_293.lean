import Mathlib

def generatedSpec (n : Int) : Bool :=
  n % 2 == 1

True

result ↔ (∀ i, (hi : i < a.size) → isOdd i → isOdd (a[i]))

def problem_spec (a : Array Int) (result : Bool) : Prop :=
  generatedSpec (fun (_ : Array Int) => result) a
