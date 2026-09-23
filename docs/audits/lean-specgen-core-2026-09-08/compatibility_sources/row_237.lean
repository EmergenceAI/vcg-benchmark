import Mathlib

def problem_spec (nums : List Int) (result : List Int) : Prop :=
  -- Specification Helper: Product of a list of Ints
  -- Defined locally if not available/imported
  def List.myprod : List Int → Int
    | [] => 1
    | x :: xs => x * xs.myprod

  nums.length = result.length ∧
    (List.range nums.length |>.all (fun i =>
      result[i]! = some (((List.take i nums).myprod) * ((List.drop (i+1) nums).myprod))))
