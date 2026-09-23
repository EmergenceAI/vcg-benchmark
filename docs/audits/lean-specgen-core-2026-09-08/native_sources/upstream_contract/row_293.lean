

def isOdd (n : Int) : Bool :=
  n % 2 == 1



@[reducible, simp]
def isOddAtIndexOdd_precond (a : Array Int) : Prop :=
  True



@[reducible, simp]
def isOddAtIndexOdd_postcond (a : Array Int) (result: Bool) (h_precond : isOddAtIndexOdd_precond (a)) :=
  result ↔ (∀ i, (hi : i < a.size) → isOdd i → isOdd (a[i]))
