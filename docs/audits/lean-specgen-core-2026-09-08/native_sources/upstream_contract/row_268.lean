

@[reducible]
def maxOfList_precond (lst : List Nat) : Prop :=
  lst ≠ []  -- Ensure the list is non-empty



@[reducible]
def maxOfList_postcond (lst : List Nat) (result: Nat) (h_precond : maxOfList_precond (lst)) : Prop :=
  result ∈ lst ∧ ∀ x ∈ lst, x ≤ result
