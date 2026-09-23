import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def fizz_buzz(n: int)"
docstring: |
    Return the number of times the digit 7 appears in integers less than n which are divisible by 11 or 13.
test_cases:
  - input: 50
    output: 0
  - input: 78
    output: 2
  - input: 79
    output: 3
-/
-- end_def problem_details

def problem_spec
-- function signature
(implementation: Nat → Nat)
-- inputs
(n: Nat) :=
-- spec
let spec (result: Nat) :=
  (n = 0 → result = 0) ∧
  (0 < n → result = implementation (n - 1) →
    ((n - 1) % 11 ≠  0 ∧  (n - 1) % 13 ≠  0) ∨ (n - 1).repr.count '7' = 0) ∧
  (0 < n → result ≠ implementation (n - 1) →
    ((n - 1) % 11 = 0 ∨  (n - 1) % 13 = 0) ∧
    result - implementation (n - 1) = (n - 1).repr.count '7')
-- program termination
∃ result, implementation n = result ∧
spec result

