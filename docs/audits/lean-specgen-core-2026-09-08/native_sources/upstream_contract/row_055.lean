import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def correct_bracketing(brackets: str) -> Bool"
docstring: |
    brackets is a string of "<" and ">".
    return True if every opening bracket has a corresponding closing bracket, i.e., (each open bracket is properly closed)
test_cases:
  - input: "<"
    expected_output: False
  - input: "<>"
    expected_output: True
  - input: "<<><>>"
    expected_output: True
  - input: "><<>"
    expected_output: False
-/
-- end_def problem_details

def problem_spec
-- function signature
(impl: String → Bool)
-- inputs
(brackets: String) :=
-- spec
let spec (result: Bool) :=
  brackets.data.all (fun c => c = '<' ∨ c = '>') →
  (result ↔ balanced_paren_non_computable brackets '<' '>')
-- program terminates
∃ result, impl brackets = result ∧
-- return value satisfies spec
spec result

