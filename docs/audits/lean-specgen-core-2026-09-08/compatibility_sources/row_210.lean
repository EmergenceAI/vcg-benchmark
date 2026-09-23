import Mathlib

def problem_spec (words_str : String) (result : String) : Prop :=
  ∃ words : List String,
      (words = (words_str.splitOn " ").filter (fun w => w ≠ "")) ∧
      result = String.intercalate " " (words.reverse)
