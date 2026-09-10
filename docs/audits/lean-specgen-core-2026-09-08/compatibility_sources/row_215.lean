import Mathlib

def problem_spec (a : Array Int) (result : Int) : Prop :=
  result + (a.foldl (fun acc x => if x < acc then x else acc) (a[0]!)) = (a.foldl (fun acc x => if x > acc then x else acc) (a[0]!))
