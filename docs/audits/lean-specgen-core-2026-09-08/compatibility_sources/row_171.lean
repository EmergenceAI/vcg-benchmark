import Mathlib

def generatedSpec (x : Int) : Bool :=
  x % 2 ≠ 0

a.size > 0

match result with
  | some idx => idx < a.size ∧ isOdd (a[idx]!) ∧
    (∀ j, j < idx → ¬ isOdd (a[j]!))
  | none => ∀ i, i < a.size → ¬ isOdd (a[i]!)

def problem_spec (a : Array Int) (result : Option Nat) : Prop :=
  generatedSpec (fun (_ : Array Int) => result) a
