import Mathlib

def problem_spec (s : String) (result : Bool) : Prop :=
  -- Check if a character is a lowercase alphabet letter
  def isLowerAlpha (c : Char) : Bool :=
    'a' ≤ c ∧ c ≤ 'z'

  -- Determine if a character is alphabetic
  def isAlpha (c : Char) : Bool :=
    isUpperAlpha c ∨ isLowerAlpha c

  -- Convert a single character to lowercase
  def toLower (c : Char) : Char :=
    if isUpperAlpha c then Char.ofNat (c.toNat + 32) else c

  -- Normalize a character: keep only lowercase letters
  def normalizeChar (c : Char) : Option Char :=
    if isAlpha c then some (toLower c) else none

  -- Normalize a string into a list of lowercase alphabetic characters
  def normalizeString (s : String) : List Char :=
    s.toList.foldr (fun c acc =>
      match normalizeChar c with
      | some c' => c' :: acc
      | none    => acc
    ) []

  True

  let norm := normalizeString s
    (result = true → norm = norm.reverse) ∧
    (result = false → norm ≠ norm.reverse)
