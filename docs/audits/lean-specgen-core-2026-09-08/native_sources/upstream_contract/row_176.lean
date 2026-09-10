

def isEven (n : Int) : Bool :=
  n % 2 = 0



@[reducible, simp]
def FindEvenNumbers_precond (arr : Array Int) : Prop :=
  True



@[reducible, simp]
def FindEvenNumbers_postcond (arr : Array Int) (result: Array Int) (h_precond : FindEvenNumbers_precond (arr)) :=
  result.all (fun x => isEven x) ∧
  result.toList.Sublist arr.toList ∧
  result.size = arr.toList.countP isEven
