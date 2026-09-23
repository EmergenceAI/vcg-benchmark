

@[reducible, simp]
def uniqueSorted_precond (arr : List Int) : Prop :=
  True



@[reducible, simp]
def uniqueSorted_postcond (arr : List Int) (result: List Int) (h_precond : uniqueSorted_precond (arr)) : Prop :=
  List.isPerm arr.eraseDups result ∧ List.Pairwise (· ≤ ·) result
