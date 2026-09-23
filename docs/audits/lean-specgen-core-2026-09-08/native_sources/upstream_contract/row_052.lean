import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def add(x: Int, y: Int) -> Int"
docstring: Add two numbers x and y
test_cases:
  - input: [2, 3]
    expected_output: 5
  - input: [5, 7]
    expected_output: 12
-/
-- end_def problem_details

def problem_spec
-- function signature
(impl: Int → Int → Int)
-- inputs
(x y: Int) :=
-- spec
let spec (res: Int) :=
  res - x - y = 0
-- program terminates
∃ result, impl x y = result ∧
-- return value satisfies spec
spec result
-- if result then spec else ¬spec

