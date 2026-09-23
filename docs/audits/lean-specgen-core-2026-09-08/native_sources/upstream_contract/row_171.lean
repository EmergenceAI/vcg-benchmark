

def isOdd (x : Int) : Bool :=
  x % 2 ≠ 0



@[reducible, simp]
def findFirstOdd_precond (a : Array Int) : Prop :=
  a.size > 0



@[reducible, simp]
def findFirstOdd_postcond (a : Array Int) (result: Option Nat) (h_precond : findFirstOdd_precond (a)) :=
  match result with
  | some idx => idx < a.size ∧ isOdd (a[idx]!) ∧
    (∀ j, j < idx → ¬ isOdd (a[j]!))
  | none => ∀ i, i < a.size → ¬ isOdd (a[i]!)
