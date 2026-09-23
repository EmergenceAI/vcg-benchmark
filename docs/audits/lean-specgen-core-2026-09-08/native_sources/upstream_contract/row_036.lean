import Imports.AllImports
set_option autoImplicit false

-- start_def problem_details
/--
function_signature: "def sort_even(l: list)"
docstring: |
    This function takes a list l and returns a list l' such that
    l' is identical to l in the odd indicies, while its values at the even indicies are equal
    to the values of the even indicies of l, but sorted.
test_cases:
  - input: [1, 2, 3]
    output: [1, 2, 3]
  - input: [5, 6, 3, 4]
    output: [3, 6, 5, 4]
-/
-- end_def problem_details

def problem_spec
-- function signature
(implementation: List Int → List Int)
-- inputs
(l: List Int) :=
-- spec
let spec (result: List Int) :=
  l.length = result.length ∧
  let even_idx := (List.range l.length).filter (λ i => i % 2 = 0);
  let even_val_in_result := even_idx.map (λ i => result.get! i);
  let even_val := even_idx.map (λ i => l.get! i);
  (∀ i, i < l.length → (i % 2 ≠ 0 → l.get! i = result.get! i)) ∧
  List.Sorted Int.le even_val_in_result ∧
  even_val.all (λ x => even_val_in_result.count x = even_val.count x);
-- program termination
∃ result, implementation l = result ∧
spec result

