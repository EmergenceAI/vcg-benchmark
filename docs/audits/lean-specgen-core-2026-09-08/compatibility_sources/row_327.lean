import Mathlib

def problem_spec (a : Int) (b : Int) (result : Int) : Prop :=
  2 * result = a + b - ((a + b) % 2)
