

def isEven (n : Int) : Bool :=
  n % 2 = 0



@[reducible, simp]
def findEvenNumbers_precond (arr : Array Int) : Prop :=
  True



@[reducible, simp]
def findEvenNumbers_postcond (arr : Array Int) (result: Array Int) (h_precond : findEvenNumbers_precond (arr)) :=
  result.all (fun x => isEven x ∧ x ∈ arr.toList ∧ result.toList.count x = arr.toList.count x) ∧
  arr.all (fun x => isEven x → x ∈ result.toList) ∧
  arr.all (fun x => arr.all (fun y =>
    isEven x → isEven y →
    arr.toList.idxOf x ≤ arr.toList.idxOf y →
    result.toList.idxOf x ≤ result.toList.idxOf y
  ))
