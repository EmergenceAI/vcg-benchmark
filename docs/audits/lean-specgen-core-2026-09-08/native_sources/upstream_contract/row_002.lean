import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def truncate_number(number: float) -> float"
docstring: |
    Given a positive floating point number, it can be decomposed into
    and integer part (largest integer smaller than given number) and decimals
    (leftover part always smaller than 1).

    Return the decimal part of the number.
test_cases:
  - input: 3.5
    expected_output: 0.5
-/
-- end_def problem_details

def problem_spec
-- function signature
(impl: Rat → Rat)
-- inputs
(number: Rat) :=
-- spec
let spec (res) :=
number > 0 →
0 ≤ res ∧
res < 1 ∧
number.floor + res = number;
-- program terminates
∃ result, impl number = result ∧
-- return value satisfies spec
spec result

