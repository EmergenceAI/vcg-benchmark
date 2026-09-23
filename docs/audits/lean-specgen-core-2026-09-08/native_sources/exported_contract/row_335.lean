

@[reducible]
def removeDuplicates_precond (nums : List Int) : Prop :=
  -- nums are sorted in non-decreasing order
  List.Pairwise (· ≤ ·) nums



@[reducible]
def removeDuplicates_postcond (nums : List Int) (result: Nat) (h_precond : removeDuplicates_precond (nums)) : Prop :=
  result - nums.eraseDups.length = 0 ∧
  nums.eraseDups.length ≤ result
