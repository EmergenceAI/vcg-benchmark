import Mathlib

def generatedSpec (n : Int) : Bool :=
  n % 2 = 0

True

result.all (fun x => isEven x) ∧
  result.toList.Sublist arr.toList ∧
  result.size = arr.toList.countP isEven

def problem_spec (arr : Array Int) (result : Array Int) : Prop :=
  generatedSpec (fun (_ : Array Int) => result) arr
