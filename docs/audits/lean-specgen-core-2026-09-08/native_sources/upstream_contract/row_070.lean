import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def triangle_area(a: float, b: float, c: float) -> float"
docstring: |
    Given the lengths of the three sides of a triangle. Return the area of the triangle rounded to 2 decimal points
    if the three sides form a valid triangle. Otherwise return -1. Three sides make a valid triangle when the sum of
    any two sides is greater than the third side.
test_cases:
  - input: (3, 4, 5)
    expected_output: 6
  - input: (1, 2, 10)
    expected_output: -1
-/
-- end_def problem_details

def problem_spec
-- function signature
(implementation: Rat → Rat → Rat → Rat)
-- inputs
(a: Rat) (b: Rat) (c: Rat) :=
-- spec
let spec (result : Rat) :=
  let is_valid_triangle :=
    (a + b > c) ∧  (a + c > b) ∧ (b + c > a);
  let s :=
    (a + b + c) / 2;
  if is_valid_triangle then
    |result^2 - (s * (s-a) * (s-b) * (s-c))| ≤ ((1: Rat)/10000)
  else
    result = -1
-- program termination
∃ result, implementation a b c = result ∧
spec result

