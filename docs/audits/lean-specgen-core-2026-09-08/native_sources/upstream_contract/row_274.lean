

def isDigit (c : Char) : Bool :=
  (c ≥ '0') && (c ≤ '9')



@[reducible, simp]
def allDigits_precond (s : String) : Prop :=
  True



@[reducible, simp]
def allDigits_postcond (s : String) (result: Bool) (h_precond : allDigits_precond (s)) :=
  (result = true ↔ ∀ c ∈ s.toList, isDigit c)
