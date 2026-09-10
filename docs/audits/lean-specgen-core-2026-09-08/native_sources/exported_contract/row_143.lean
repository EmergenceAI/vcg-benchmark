import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def order_by_points(nums: List[int]) -> List[int]"
docstring: |
    Write a function which sorts the given list of integers
    in ascending order according to the sum of their digits.
    Note: if there are several items with similar sum of their digits,
    order them based on their index in original list.
test_cases:
  - input: [1, 11, -1, -11, -12]
    expected_output: [-1, -11, 1, -12, 11]
  - input: []
    expected_output: []
-/
-- end_def problem_details

def problem_spec
-- function signature
(impl: List Int → List Int)
-- inputs
(nums: List Int) :=
-- spec
let spec (result: List Int) :=
List.Perm nums result ∧
match result with
| [] => nums = []
| head::tail =>
  let head_sum := digit_sum head;
  (∀ num ∈ nums,
    let sum := digit_sum num;
    sum > head_sum ∨
   (sum = head_sum ∧ nums.indexOf num ≥ nums.indexOf head))
  ∧ impl (nums.erase head) = tail
-- program termination
∃ result, impl nums = result ∧
-- return value satisfies spec
spec result
