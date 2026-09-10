import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def incr_list(numbers: List[Int]) -> List[Int]"
docstring: |
    incr_list takes a list of integers as input and returns a new list
    where each element is incremented by 1.
test_cases:
  - input: []
    expected_output: []
  - input: [1, 3, -2, 1]
    expected_output: [2, 4, -1, 2]
-/
-- end_def problem_details

def problem_spec
-- function signature
(implementation: List Int → List Int)
-- inputs
(numbers: List Int) :=
-- spec
let spec (result: List Int) :=
  (result.length = numbers.length) ∧
  ∀ i, i < numbers.length →
  result[i]! = numbers[i]! + 1
-- -- program termination
∃ result, implementation numbers = result ∧
spec result
--
