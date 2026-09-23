import Mathlib

def generatedSpec (a b : Float) : Float :=
  if a - b < 0.0 then b - a else a - b

threshold ≥ 0.0 ∧
  ¬threshold.isNaN ∧
  numbers.all (fun x => ¬x.isNaN ∧ ¬x.isInf)  -- no NaN or Inf values

¬ result ↔ (List.Pairwise (fun a b => absDiff a b ≥ threshold) numbers)

def problem_spec (numbers : List Float) (threshold : Float) (result : Bool) : Prop :=
  generatedSpec (fun (_ : List Float) (_ : Float) => result) numbers threshold
