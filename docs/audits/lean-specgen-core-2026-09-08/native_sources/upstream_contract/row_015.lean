import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def string_sequence(n: int) -> str"
docstring: |
    Return a string containing space-delimited numbers starting from 0 upto n inclusive.
test_cases:
  - input: 0
    expected_output: "0"
  - input: 5
    expected_output: "0 1 2 3 4 5"
-/
-- end_def problem_details

def problem_spec
-- function signature
(implementation: Nat → String)
-- inputs
(n: Nat) :=
-- spec
let spec (result: String) :=
let result_nums := result.splitOn " ";
result_nums.length = n + 1 ∧
∀ i, i < n + 1 → result_nums[i]! = i.repr;
-- program termination
∃ result, implementation n = result ∧
spec result

