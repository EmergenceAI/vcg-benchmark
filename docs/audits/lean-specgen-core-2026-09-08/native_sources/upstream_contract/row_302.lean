

def isDigit (c : Char) : Bool :=
  '0' ≤ c ∧ c ≤ '9'



@[reducible, simp]
def countDigits_precond (s : String) : Prop :=
  True



@[reducible, simp]
def countDigits_postcond (s : String) (result: Nat) (h_precond : countDigits_precond (s)) :=
  result - List.length (List.filter isDigit s.toList) = 0 ∧
  List.length (List.filter isDigit s.toList) - result = 0
