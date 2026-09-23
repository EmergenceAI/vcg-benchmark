import Mathlib

def generatedSpec (a : Array Int) (x : Int) : Bool :=
  a.any (fun y => y = x)

True

result.all (fun x => inArray a x ≠ inArray b x)∧
  result.toList.Pairwise (· ≤ ·) ∧
  a.all (fun x => if x ∈ b then x ∉ result else x ∈ result) ∧
  b.all (fun x => if x ∈ a then x ∉ result else x ∈ result)

def problem_spec (a : Array Int) (b : Array Int) (result : Array Int) : Prop :=
  generatedSpec (fun (_ : Array Int) (_ : Array Int) => result) a b
