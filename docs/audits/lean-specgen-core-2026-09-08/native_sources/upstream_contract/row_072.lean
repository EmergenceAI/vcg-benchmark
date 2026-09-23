import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def smallest_change(arr: List[int]) -> int"
docstring: |
    Given an array arr of integers, find the minimum number of elements that
    need to be changed to make the array palindromic. A palindromic array is an array that
    is read the same backwards and forwards. In one change, you can change one element to any other element.
test_cases:
  - input: [1,2,3,5,4,7,9,6]
    expected_output: 4
  - input: [1, 2, 3, 4, 3, 2, 2]
    expected_output: 1
  - input: [1, 2, 3, 2, 1]
    expected_output: 0
-/
-- end_def problem_details

def problem_spec
-- function signature
(implementation: List Int → Int)
-- inputs
(arr: List Int) :=
-- spec
let spec (result : Int) :=
  let changes_needed (arr1: List Int) (arr2: List Int) :=
    ((List.finRange (arr1.length)).filter (fun idx => arr1[idx]? ≠ arr2[idx]?)).length
  (∃ palin : List Int,
    palin.length = arr.length ∧
    List.Palindrome palin ∧
    result = changes_needed arr palin) ∧
  (∀ palin : List Int,
    palin.length = arr.length →
    List.Palindrome palin →
    result ≤ changes_needed arr palin)
-- program termination
∃ result, implementation arr = result ∧
spec result

