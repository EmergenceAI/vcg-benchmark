

@[reducible, simp]
def mergeSort_precond (list : List Int) : Prop :=
  True



@[reducible, simp]
def mergeSort_postcond (list : List Int) (result: List Int) (h_precond : mergeSort_precond (list)) : Prop :=
  List.Pairwise (· ≤ ·) result ∧ List.isPerm list result
