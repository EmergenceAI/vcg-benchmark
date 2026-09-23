import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def same_chars(s0: string, s1: string) -> Bool"
docstring: Check if two words have the same characters.
test_cases:
  - input: ['eabcdzzzz', 'dddzzzzzzzddeddabc']
    expected_output: True
  - input: ['eabcd', 'dddddddabc']
    expected_output: False
-/
-- end_def problem_details

def problem_spec
-- function signature
(impl: String → String → Bool)
-- inputs
(s0 s1: String) :=
-- spec
let spec (res: Bool) :=
  res ↔ (∀ c : Char, c ∈ s0.toList ↔ c ∈ s1.toList)
-- program terminates
∃ result, impl s0 s1 = result ∧
-- return value satisfies spec
spec result
-- if result then spec else ¬spec

