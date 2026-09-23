import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def greatest_common_divisor(a: int, b: int) -> int"
docstring: |
    Return a greatest common divisor of two integers a and b
test_cases:
  - input:
      - 25
      - 15
    expected_output: 5
  - input:
      - 3
      - 5
    expected_output: 1
-/
-- end_def problem_details

def problem_spec
-- function signature
(implementation: Int → Int → Int)
-- inputs
(a b: Int) :=
-- spec
let spec (result: Int) :=
(result ∣ a) ∧
(result ∣ b) ∧
(result ≥ 0) ∧
(∀ (d': Int),
(d' ∣ a) → (d' ∣ b) →
d' ∣ result);
-- program termination
∃ result, implementation a b = result ∧
spec result

