import Mathlib

def generatedSpec (c : Char) : Bool :=
  '0' ≤ c ∧ c ≤ '9'

True

result - List.length (List.filter isDigit s.toList) = 0 ∧
  List.length (List.filter isDigit s.toList) - result = 0

def problem_spec (s : String) (result : Nat) : Prop :=
  generatedSpec (fun (_ : String) => result) s
