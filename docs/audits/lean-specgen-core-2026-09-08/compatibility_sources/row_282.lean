import Mathlib

def sumTo (a : Array Int) (n : Nat) : Int :=
  if n = 0 then 0
  else sumTo a (n - 1) + a[n - 1]!

def problem_spec (a : Array Int) (result : Int) : Prop :=
  result - sumTo a a.size = 0 ∧
    result ≥ sumTo a a.size
