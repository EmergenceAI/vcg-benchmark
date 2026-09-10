

@[reducible, simp]
def BubbleSort_precond (a : Array Int) : Prop :=
  True



@[reducible, simp]
def BubbleSort_postcond (a : Array Int) (result: Array Int) (h_precond : BubbleSort_precond (a)) :=
  List.Pairwise (· ≤ ·) result.toList ∧ List.isPerm result.toList a.toList
