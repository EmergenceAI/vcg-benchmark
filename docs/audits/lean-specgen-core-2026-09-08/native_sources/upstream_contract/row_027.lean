import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def concatenate(strings: List[str]) -> str"
docstring: |
    Concatenate list of strings into a single string
test_cases:
  - input: []
    expected_output: ""
  - input: ["a", "b", "c"]
    expected_output: "abc"
-/
-- end_def problem_details

def problem_spec
-- function signature
(implementation: List String → String)
-- inputs
(strings: List String) :=
-- spec
let spec (result: String) :=
let result_chars := result.toList;
result_chars.length = (strings.map (λ s => s.length)).sum ∧
∀ i, i < strings.length →
(let string_in_result := strings.get! i;
let end_idx := ((strings.take (i + 1)).map (λ s => s.length)).sum;
let start_idx := end_idx - string_in_result.length;
let corresponding_string_in_result := ((result_chars.take end_idx).drop start_idx).asString;
corresponding_string_in_result = string_in_result);
-- program termination
∃ result, implementation strings = result ∧
spec result

