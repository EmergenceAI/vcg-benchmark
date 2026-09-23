import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def separate_paren_groups(paren_string: str) -> List[str]"
docstring: |
    Input to this function is a string containing multiple groups of nested parentheses. Your goal is to
    separate those group into separate strings and return the list of those.
    Separate groups are balanced (each open brace is properly closed) and not nested within each other
    Ignore any spaces in the input string.
test_cases:
  - input: "( ) (( )) (( )( ))"
    expected_output:
      - "()"
      - "(())"
      - "(()())"
-/
-- end_def problem_details

def problem_spec
-- function signature
(impl: String → List String)
-- inputs
(paren_string: String) :=
-- spec
let paren_string_filtered := (paren_string.toList.filter (fun c => c == '(' ∨  c == ')')).asString;
let forward_spec (result_list: List String) :=
-- every substring of the input string
-- that is a balanced paren group is in
-- the result list
∀ i j, j < paren_string_filtered.length → i ≤ j →
let substr_ij := (paren_string_filtered.take (j + 1)).drop i;
balanced_paren_non_computable substr_ij '(' ')' →
count_paren_groups substr_ij = 1 →
substr_ij ∈ result_list;
let backward_spec (result_list: List String) :=
-- every string in the result list is a
-- balanced paren group and is a substring
-- of the input string i.e. there is no
-- extra substring in the result list
-- that is not from the input string
∀ str, str ∈ result_list →
paren_string_filtered.containsSubstr str = true ∧
balanced_paren_non_computable str '(' ')' ∧
count_paren_groups str = 1;
let spec (result_list: List String) :=
forward_spec result_list ∧ backward_spec result_list;
-- program terminates
∃ result, impl paren_string = result ∧
-- return value satisfies spec
spec result
