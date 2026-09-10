import Mathlib

def generatedSpec (c : Char) : Bool :=
  (c ≥ '0') && (c ≤ '9')

True

(result = true ↔ ∀ c ∈ s.toList, isDigit c)

def problem_spec (s : String) (result : Bool) : Prop :=
  generatedSpec (fun (_ : String) => result) s
