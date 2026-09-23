import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def solve(n: list[int]) -> int"
docstring: |
    Given a non-empty list of integers lst, add the even elements that are at odd indices.
test_cases:
  - input: [4, 2, 6, 7]
    output: 2
-/
-- end_def problem_details

def problem_spec
-- function signature
(implementation: List Int → Int)
-- inputs
(lst: List Int) :=
-- spec
let spec (result : Int) :=
  lst.length = 0 → result = 0 ∧
  lst.length > 0 →
    if lst.length > 1 then
      result = (if Even lst[1]! then lst[1]! else 0) + implementation (lst.drop 2)
    else
      result = (if Even lst[1]! then lst[1]! else 0)
-- program termination
∃ result,
  implementation lst = result ∧
  spec result

