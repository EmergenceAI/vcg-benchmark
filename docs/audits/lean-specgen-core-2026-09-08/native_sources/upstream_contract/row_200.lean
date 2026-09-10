

@[reducible]
def firstDuplicate_precond (lst : List Int) : Prop :=
  True

def secondOccIdx (lst : List Int) (v : Int) : Nat :=
  let first := lst.idxOf v
  first + 1 + (lst.drop (first + 1)).idxOf v

@[reducible]
def firstDuplicate_postcond (lst : List Int) (result: Option Int) (h_precond : firstDuplicate_precond (lst)) : Prop :=
  match result with
  | none => List.Nodup lst
  | some x =>
      lst.count x > 1 ∧
      lst.all (fun y => (lst.count y = 1) ∨ (secondOccIdx lst x ≤ secondOccIdx lst y))
