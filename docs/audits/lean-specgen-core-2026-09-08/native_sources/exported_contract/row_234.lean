

@[reducible]
def reverseString_precond (s : String) : Prop :=
  True



@[reducible]
def reverseString_postcond (s : String) (result: String) (h_precond : reverseString_precond (s)) : Prop :=
  result.length = s.length ∧ result.toList = s.toList.reverse
