import Mathlib

def problem_spec (s : Array Int) (result : Int) : Prop :=
  (∃ i, i < s.size ∧ s[i]! = result) ∧
    (∃ j, j < s.size ∧ s[j]! < result ∧
      ∀ k, k < s.size → s[k]! ≠ s[j]! → s[k]! ≥ result)
