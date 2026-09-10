import Mathlib

def generatedSpec (n : Int) : Bool :=
  n % 2 = 0

True

(∀ x, x ∈ result → isEven x ∧ x ∈ arr.toList) ∧
  (∀ x, x ∈ arr.toList → isEven x → x ∈ result) ∧
  (∀ x y, x ∈ arr.toList → y ∈ arr.toList →
    isEven x → isEven y →
    arr.toList.idxOf x ≤ arr.toList.idxOf y →
    result.toList.idxOf x ≤ result.toList.idxOf y)

def problem_spec (arr : Array Int) (result : Array Int) : Prop :=
  generatedSpec (fun (_ : Array Int) => result) arr
