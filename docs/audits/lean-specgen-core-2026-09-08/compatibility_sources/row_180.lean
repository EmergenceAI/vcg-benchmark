import Mathlib

def problem_spec (s : String) (result : Bool) : Prop :=
  let cleaned := s.data.filter (fun c => c.isAlpha || c.isDigit) |>.map Char.toLower
  let forward := cleaned
  let backward := cleaned.reverse

  if result then
    forward = backward
  else
    forward ≠ backward
