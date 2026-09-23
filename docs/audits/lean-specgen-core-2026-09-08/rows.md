# Review of all 350 core rows

Zero-based audit indices refer to this frozen snapshot, not upstream numbering. All findings are a single-assistant static screen. A clean screen is not certification. The JSONL contains the complete public payload, private reference, hashes and source paths. Do not pass these evaluator audit artifacts to an agent.

Every row is on hold pending independent adjudication and resolution of failed or missing compilation checks. Compatibility compilation is only of the harness projection in Lean 4.20.0; it does not certify the native reference or the full VERINA pre/post pair.

## Row 000: def has_close_elements(numbers: List[float], threshold: float) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def has_close_elements(numbers: List[float], threshold: float) -> bool:0`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `True` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: close_pair.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_0.lean`; exported text matches: `True`.

Reference leaves outputs unconstrained for lists of length at most one. Empty-list true is contrary to the natural-language existence question.

## Row 001: def separate_paren_groups(paren_string: str) -> List[str]

- Task ID: `specgen:lean:amitayusht/clever:def separate_paren_groups(paren_string: str) -> List[str]:1`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: balanced_paren_non_computable, count_paren_groups.
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_1.lean`; exported text matches: `False`.

Reference uses source-only parenthesis helpers; membership-based forward/backward clauses do not enforce output order or multiplicity.

## Row 002: def truncate_number(number: float) -> float

- Task ID: `specgen:lean:amitayusht/clever:def truncate_number(number: float) -> float:2`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_2.lean`; exported text matches: `False`.

Description explains integer/fractional decomposition but never explicitly requests the fractional part as the returned value.

## Row 003: def below_zero(operations: List[int]) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def below_zero(operations: List[int]) -> bool:3`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: prefix_accumulation_demo.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_3.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 004: def mean_absolute_deviation(numbers: List[float]) -> float

- Task ID: `specgen:lean:amitayusht/clever:def mean_absolute_deviation(numbers: List[float]) -> float:4`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_4.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 005: def intersperse(numbers: List[int], delimeter: int) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def intersperse(numbers: List[int], delimeter: int) -> List[int]:5`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_5.lean`; exported text matches: `True`.

Reference explicitly allows a two-element [number, delimiter] result on singleton input, although delimiter insertion is only between elements.

## Row 006: def parse_nested_parens(paren_string: str) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def parse_nested_parens(paren_string: str) -> List[int]:6`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: balanced_paren_non_computable, count_max_paren_depth.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_6.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 007: def filter_by_substring(strings: List[str], substring: str) -> List[str]

- Task ID: `specgen:lean:amitayusht/clever:def filter_by_substring(strings: List[str], substring: str) -> List[str]:7`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `True` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_7.lean`; exported text matches: `True`.

Reference is a chain of implications under a quantifier over result positions; an empty result vacuously passes even when matches exist.

## Row 008: def sum_product(numbers: List[int]) -> Tuple[int, int]

- Task ID: `specgen:lean:amitayusht/clever:def sum_product(numbers: List[int]) -> Tuple[int, int]:8`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: [{"kind": "exact_source_id", "rows": [8, 9]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_8.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 009: def sum_product(numbers: List[int]) -> Tuple[int, int]

- Task ID: `specgen:lean:amitayusht/clever:def sum_product(numbers: List[int]) -> Tuple[int, int]:9`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: [{"kind": "exact_source_id", "rows": [8, 9]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_9.lean`; exported text matches: `True`.

Public signature says sum_product -> Tuple[int,int], while the description and reference ask for rolling maxima -> List Int. It also shares source_id with row 8.

## Row 010: def make_palindrome(string: str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def make_palindrome(string: str) -> str:10`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: is_palindrome.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_10.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 011: def string_xor(a: str, b: str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def string_xor(a: str, b: str) -> str:11`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_11.lean`; exported text matches: `True`.

Equal input lengths are required only by the reference; unequal-length behavior is not specified in the public description.

## Row 012: def longest(strings: List[str]) -> Optional[str]

- Task ID: `specgen:lean:amitayusht/clever:def longest(strings: List[str]) -> Optional[str]:12`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `True` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_12.lean`; exported text matches: `True`.

The disjunct (result = none iff strings.length = 0) alone accepts any some value on nonempty input, without longest/tie checks.

## Row 013: def greatest_common_divisor(a: int, b: int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def greatest_common_divisor(a: int, b: int) -> int:13`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_13.lean`; exported text matches: `False`.

At a=b=0 every positive integer divides both; reference requires result above all positive integers and is unsatisfiable there. Public input does not exclude (0,0).

## Row 014: def all_prefixes(string: str) -> List[str]

- Task ID: `specgen:lean:amitayusht/clever:def all_prefixes(string: str) -> List[str]:14`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_14.lean`; exported text matches: `True`.

All prefixes may or may not include the empty prefix; the reference excludes it. Clarify the convention.

## Row 015: def string_sequence(n: int) -> str

- Task ID: `specgen:lean:amitayusht/clever:def string_sequence(n: int) -> str:15`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_15.lean`; exported text matches: `True`.

Public int domain becomes Nat in the reference without an explicit nonnegative precondition.

## Row 016: def count_distinct_characters(string: str) -> int

- Task ID: `specgen:lean:amitayusht/clever:def count_distinct_characters(string: str) -> int:16`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_16.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 017: def parse_music(music_string: str) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def parse_music(music_string: str) -> List[int]:17`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_17.lean`; exported text matches: `True`.

Delimiter and invalid-note behavior are not explicit; reference splits on a single space and maps invalid tokens to zero.

## Row 018: def how_many_times(string: str, substring: str) -> int

- Task ID: `specgen:lean:amitayusht/clever:def how_many_times(string: str, substring: str) -> int:18`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_18.lean`; exported text matches: `False`.

Empty-substring counting convention is not stated. It matters for full-domain equivalence.

## Row 019: def sort_numbers(numbers: str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def sort_numbers(numbers: str) -> str:19`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_19.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 020: def find_closest_elements(numbers: List[float]) -> Tuple[float, float]

- Task ID: `specgen:lean:amitayusht/clever:def find_closest_elements(numbers: List[float]) -> Tuple[float, float]:20`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_20.lean`; exported text matches: `False`.

Reference compares against x=y as well as distinct elements, allows the same value twice with only one occurrence, and forces zero distance. For [1,4], (1,1) satisfies the intended closest-distance comparison in the reference.

## Row 021: def rescale_to_unit(numbers: List[float]) -> List[float]

- Task ID: `specgen:lean:amitayusht/clever:def rescale_to_unit(numbers: List[float]) -> List[float]:21`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_21.lean`; exported text matches: `True`.

All-equal inputs cannot simultaneously map minimum to 0 and maximum to 1; reference chooses all zeros without public explanation.

## Row 022: def strlen(string: str) -> int

- Task ID: `specgen:lean:amitayusht/clever:def strlen(string: str) -> int:22`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_23.lean`; exported text matches: `True`.

Reference uses result=0 iff a conjunction containing string.isEmpty; positive outputs on nonempty strings bypass the intended length recurrence.

## Row 023: def largest_divisor(n: int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def largest_divisor(n: int) -> int:23`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_24.lean`; exported text matches: `True`.

Positive-result and divisibility conditions occur as antecedents, so result=0 vacuously satisfies the reference.

## Row 024: def factorize(n: int) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def factorize(n: int) -> List[int]:24`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_25.lean`; exported text matches: `True`.

Reference constrains only n>=2; public integer input does not specify negative/zero/one conventions.

## Row 025: def remove_duplicates(numbers: List[int]) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def remove_duplicates(numbers: List[int]) -> List[int]:25`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_26.lean`; exported text matches: `True`.

Reference does not explicitly require output uniqueness, and order witnesses use unchecked indices. Repeated zero outputs can exploit default list reads.

## Row 026: def flip_case(string: str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def flip_case(string: str) -> str:26`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: character_case_transform.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_27.lean`; exported text matches: `True`.

Case-category checks do not require the corresponding letter: e.g. output Z may stand for input a. Character identity is underconstrained.

## Row 027: def concatenate(strings: List[str]) -> str

- Task ID: `specgen:lean:amitayusht/clever:def concatenate(strings: List[str]) -> str:27`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_28.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 028: def filter_by_prefix(strings: List[str], prefix: str) -> List[str]

- Task ID: `specgen:lean:amitayusht/clever:def filter_by_prefix(strings: List[str], prefix: str) -> List[str]:28`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_29.lean`; exported text matches: `True`.

Reference preserves membership/counts but does not preserve relative order of the filtered strings.

## Row 029: def get_positive(l: list)

- Task ID: `specgen:lean:amitayusht/clever:def get_positive(l: list):29`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_30.lean`; exported text matches: `True`.

Public signature has untyped list and no return annotation; reference fixes List Int -> List Int. Order is not constrained in the reference.

## Row 030: def is_prime(n)

- Task ID: `specgen:lean:amitayusht/clever:def is_prime(n):30`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: prime_predicate.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_31.lean`; exported text matches: `False`.

Reference says no proper divisor exists but omits n>=2, accepting 0 and 1 as prime.

## Row 031: def find_zero(xs: list)

- Task ID: `specgen:lean:amitayusht/clever:def find_zero(xs: list):31`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_32.lean`; exported text matches: `False`.

Public text asks for an exact polynomial zero but reference accepts residual <= 1/1000000 over Rat. The tolerance is not supplied to the agent.

## Row 032: def sort_third(l: list)

- Task ID: `specgen:lean:amitayusht/clever:def sort_third(l: list):32`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_33.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 033: def unique(l: list)

- Task ID: `specgen:lean:amitayusht/clever:def unique(l: list):33`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: distinct_sorted_list.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_34.lean`; exported text matches: `True`.

Membership biconditional includes result.count x=1 on the right; empty output makes both sides false for every x, even when input is nonempty.

## Row 034: def max_element(l: list)

- Task ID: `specgen:lean:amitayusht/clever:def max_element(l: list):34`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: maximum_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_35.lean`; exported text matches: `True`.

Empty-list behavior is not stated; reference constrains only nonempty lists.

## Row 035: def fizz_buzz(n: int)

- Task ID: `specgen:lean:amitayusht/clever:def fizz_buzz(n: int):35`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_36.lean`; exported text matches: `False`.

Recurrence counts digits in n while the public description counts integers strictly less than n; boundary cases need correction.

## Row 036: def sort_even(l: list)

- Task ID: `specgen:lean:amitayusht/clever:def sort_even(l: list):36`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_37.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 037: def encode_cyclic(s: str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def encode_cyclic(s: str) -> str:37`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_38.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 038: def prime_fib(n: int)

- Task ID: `specgen:lean:amitayusht/clever:def prime_fib(n: int):38`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_39.lean`; exported text matches: `True`.

Public text itself notes an open existence conjecture. Reference uniqueness of an (n-1)-element subset below result needs checking against the intended nth definition; retain as a separate totality-sensitive diagnostic.

## Row 039: def triples_sum_to_zero(numbers: List[int]) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def triples_sum_to_zero(numbers: List[int]) -> Bool:39`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_40.lean`; exported text matches: `True`.

Distinct elements should explicitly mean distinct indices, allowing equal values; the reference uses indices.

## Row 040: def car_race_collision(x: Nat) -> Nat

- Task ID: `specgen:lean:amitayusht/clever:def car_race_collision(x: Nat) -> Nat:40`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_41.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 041: def incr_list(numbers: List[Int]) -> List[Int]

- Task ID: `specgen:lean:amitayusht/clever:def incr_list(numbers: List[Int]) -> List[Int]:41`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_42.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 042: def pairs_sum_to_zero(numbers: List[int]) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def pairs_sum_to_zero(numbers: List[int]) -> Bool:42`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_43.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 043: def change_base(x: Nat, base: Nat) -> String

- Task ID: `specgen:lean:amitayusht/clever:def change_base(x: Nat, base: Nat) -> String:43`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_44.lean`; exported text matches: `True`.

The reference allows empty encodings through a vacuous index quantifier, admits base=10 although text says less than 10, and does not state canonical digit/leading-zero policy.

## Row 044: def triangle_area(a: float, h: float) -> float

- Task ID: `specgen:lean:amitayusht/clever:def triangle_area(a: float, h: float) -> float:44`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `True` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_45.lean`; exported text matches: `True`.

a=0 is an outer implication; at any nonzero a the reference is vacuous, allowing arbitrary area.

## Row 045: def fib4(n: int)

- Task ID: `specgen:lean:amitayusht/clever:def fib4(n: int):45`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: fibonacci_non_computable_4.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_46.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 046: def median(numbers: List[float]) -> float

- Task ID: `specgen:lean:amitayusht/clever:def median(numbers: List[float]) -> float:46`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_47.lean`; exported text matches: `True`.

Even-length median compares maximum of values >= result with minimum of values <= result (extremes), rather than the two central values. Empty behavior is also unspecified.

## Row 047: def is_palindrome(string: str) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def is_palindrome(string: str) -> Bool:47`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: is_palindrome.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: palindrome_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_48.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 048: def modp(n: Nat, p: Nat) -> Nat

- Task ID: `specgen:lean:amitayusht/clever:def modp(n: Nat, p: Nat) -> Nat:48`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_49.lean`; exported text matches: `True`.

Reference requires p>0 as a conjunct; public Nat divisor includes zero without a precondition.

## Row 049: def encode_shift(s: String) -> String

- Task ID: `specgen:lean:amitayusht/clever:def encode_shift(s: String) -> String:49`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_50.lean`; exported text matches: `True`.

Reference uses an implication from character congruence to k=5, rather than requiring the congruence; encoding direction/wrap and domain need review.

## Row 050: def remove_vowels(string: str) -> string

- Task ID: `specgen:lean:amitayusht/clever:def remove_vowels(string: str) -> string:50`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_51.lean`; exported text matches: `True`.

Empty output vacuously satisfies the nested character quantifiers for nonempty consonant input; multiplicity/order are not enforced.

## Row 051: def below_threshold(numbers: List[Int], threshold: Int) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def below_threshold(numbers: List[Int], threshold: Int) -> bool:51`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_52.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 052: def add(x: Int, y: Int) -> Int

- Task ID: `specgen:lean:amitayusht/clever:def add(x: Int, y: Int) -> Int:52`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_53.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 053: def same_chars(s0: string, s1: string) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def same_chars(s0: string, s1: string) -> Bool:53`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_54.lean`; exported text matches: `True`.

Same characters can mean a set or a multiset; reference chooses set membership without spelling this out publicly.

## Row 054: def fib(n: int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def fib(n: int) -> int:54`.
- Recoverability: `needs_clarification`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: fibonacci_non_computable.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_55.lean`; exported text matches: `True`.

Public nth-Fibonacci convention is not explicit; exact source helper is not supplied to agents.

## Row 055: def correct_bracketing(brackets: str) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def correct_bracketing(brackets: str) -> Bool:55`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: balanced_paren_non_computable.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: balanced_parentheses.
- Exact-text groups: [{"kind": "exact_source_id", "rows": [55, 60]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_56.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 056: def monotonic(numbers: List[int]) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def monotonic(numbers: List[int]) -> Bool:56`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_57.lean`; exported text matches: `False`.

Strict versus non-strict monotonicity is not explicit, and reference leaves length<=1 unconstrained.

## Row 057: def common(l1: List[Int], l2: List[Int]) -> List[Int]

- Task ID: `specgen:lean:amitayusht/clever:def common(l1: List[Int], l2: List[Int]) -> List[Int]:57`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_58.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 058: def largest_prime_factor(n: Nat) -> Nat

- Task ID: `specgen:lean:amitayusht/clever:def largest_prime_factor(n: Nat) -> Nat:58`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_59.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 059: def sum_to_n(n: Nat) -> Nat

- Task ID: `specgen:lean:amitayusht/clever:def sum_to_n(n: Nat) -> Nat:59`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: sum_to_n.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_60.lean`; exported text matches: `True`.

Reference constrains impl on all inputs even in one row; n=0 result is locally unconstrained. Pointwise versus universally closed evaluation must be declared.

## Row 060: def correct_bracketing(brackets: str) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def correct_bracketing(brackets: str) -> Bool:60`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: balanced_paren_non_computable.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: balanced_parentheses.
- Exact-text groups: [{"kind": "exact_source_id", "rows": [55, 60]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_61.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 061: def derivative(xs: List Int) -> List Int

- Task ID: `specgen:lean:amitayusht/clever:def derivative(xs: List Int) -> List Int:61`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: check_derivative.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_62.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.
Compiler follow-up: check_derivative is defined before problem_spec in the native task file, but absent from the public context and the bare-Mathlib projection. Full native checks must supply that source-local helper.

## Row 062: def fibfib(n: int)

- Task ID: `specgen:lean:amitayusht/clever:def fibfib(n: int):62`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: fibonacci_non_computable_3.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_63.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 063: def remove_vowels(string: str) -> Nat

- Task ID: `specgen:lean:amitayusht/clever:def remove_vowels(string: str) -> Nat:63`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_64.lean`; exported text matches: `True`.

Function is named remove_vowels but prose asks vowels_count. Empty-word base case is unconstrained in recursive reference; case/domain conventions also differ.

## Row 064: def circular_shift(x: Int, shift: Int) -> String

- Task ID: `specgen:lean:amitayusht/clever:def circular_shift(x: Int, shift: Int) -> String:64`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_65.lean`; exported text matches: `True`.

For shift>digit count, reference tests whether input itself is a palindrome rather than requiring reversed output; the remaining branch describes a different shift direction.

## Row 065: def digitSum(string: str) -> Nat

- Task ID: `specgen:lean:amitayusht/clever:def digitSum(string: str) -> Nat:65`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_66.lean`; exported text matches: `True`.

Empty-string recursive equation is self-referential and does not force zero.

## Row 066: def fruit_distribution(string: str, Nat n) -> Nat

- Task ID: `specgen:lean:amitayusht/clever:def fruit_distribution(string: str, Nat n) -> Nat:66`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_67.lean`; exported text matches: `True`.

Public input does not prescribe exact string grammar; reference accepts only "x apples and y oranges". Nat subtraction can also admit too-large results when counts are zero.

## Row 067: def pluck(numbers: List[Int]) -> List[Int]

- Task ID: `specgen:lean:amitayusht/clever:def pluck(numbers: List[Int]) -> List[Int]:67`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_68.lean`; exported text matches: `True`.

Length biconditionals do not force output length to be 0 or 2 when an even value exists: an unrelated one-element output can make both sides false.

## Row 068: def search(numbers: List[int]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def search(numbers: List[int]) -> int:68`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_69.lean`; exported text matches: `True`.

result=-1 satisfies the biconditional even if eligible values exist; existence is nested with equality to result.

## Row 069: def strange_sort_list(lst: List[int]) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def strange_sort_list(lst: List[int]) -> List[int]:69`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_70.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 070: def triangle_area(a: float, b: float, c: float) -> float

- Task ID: `specgen:lean:amitayusht/clever:def triangle_area(a: float, b: float, c: float) -> float:70`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_71.lean`; exported text matches: `True`.

Rounded area to two decimal places is replaced by squared-area tolerance 1/10000 and no positivity check. These are different contracts.

## Row 071: def will_it_fly(q: List[int], w: int) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def will_it_fly(q: List[int], w: int) -> bool:71`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `True` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_72.lean`; exported text matches: `True`.

Only result -> balanced and weight conditions are imposed; false is always accepted, including balanced light objects.

## Row 072: def smallest_change(arr: List[int]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def smallest_change(arr: List[int]) -> int:72`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_73.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 073: def total_match(lst1: List[str], lst2: List[str]) -> List[str]

- Task ID: `specgen:lean:amitayusht/clever:def total_match(lst1: List[str], lst2: List[str]) -> List[str]:73`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_74.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 074: def is_multiply_prime(a: int) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def is_multiply_prime(a: int) -> bool:74`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_75.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 075: def is_simple_power(x: int, n: int) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def is_simple_power(x: int, n: int) -> bool:75`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_76.lean`; exported text matches: `True`.

Integer exponent in prose is represented by Nat exponent; specify nonnegative exponent and zero/base conventions.

## Row 076: def iscube(a: int) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def iscube(a: int) -> bool:76`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_77.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 077: def hex_key(num: string) -> int

- Task ID: `specgen:lean:amitayusht/clever:def hex_key(num: string) -> int:77`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_78.lean`; exported text matches: `False`.

Reference adds the prime digit value (e.g. B=11), rather than counting it as one; empty-string result is unconstrained.

## Row 078: def decimal_to_binary(decimal: nat) -> string

- Task ID: `specgen:lean:amitayusht/clever:def decimal_to_binary(decimal: nat) -> string:78`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_79.lean`; exported text matches: `True`.

Reference decodes arbitrary character offsets but does not require internal characters to be only 0 or 1.

## Row 079: def is_happy(s: str) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def is_happy(s: str) -> bool:79`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_80.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 080: def numerical_letter_grade(grades: list[float]) -> list[str]

- Task ID: `specgen:lean:amitayusht/clever:def numerical_letter_grade(grades: list[float]) -> list[str]:80`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_81.lean`; exported text matches: `True`.

Reference uses <= at grade thresholds where prose uses >, and shadows student index with grade-table index when indexing the result. Public input also contains reviewer notes.

## Row 081: def prime_length(s: str) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def prime_length(s: str) -> bool:81`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: prime_predicate.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_82.lean`; exported text matches: `False`.

Reference primality test omits length>=2, accepting lengths zero and one.

## Row 082: def starts_one_ends(n: int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def starts_one_ends(n: int) -> int:82`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_83.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 083: def solve(n: int) -> str

- Task ID: `specgen:lean:amitayusht/clever:def solve(n: int) -> str:83`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_84.lean`; exported text matches: `True`.

Binary-character validity is an antecedent, allowing nonbinary output to vacuously satisfy the reference.

## Row 084: def solve(n: list[int]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def solve(n: list[int]) -> int:84`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_85.lean`; exported text matches: `True`.

Empty-list guard is an outer implication, leaving all nonempty inputs unconstrained; inspect intended index convention.

## Row 085: def anti_shuffle(s : str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def anti_shuffle(s : str) -> str:85`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_86.lean`; exported text matches: `True`.

Multiplicity comparison pairs characters at corresponding input/output positions, which can reject correctly sorted words with unequal character multiplicities.

## Row 086: def get_coords_sorted(lst : list(list(int)), x : int) -> list((int, int))

- Task ID: `specgen:lean:amitayusht/clever:def get_coords_sorted(lst : list(list(int)), x : int) -> list((int, int)):86`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_87.lean`; exported text matches: `True`.

Reference does not prevent duplicate coordinates in output.

## Row 087: def sort_array(lst : list(int)) -> list(int)

- Task ID: `specgen:lean:amitayusht/clever:def sort_array(lst : list(int)) -> list(int):87`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_88.lean`; exported text matches: `True`.

Sortedness and permutation are placed in antecedent chains; outputs can bypass the requested ordering/permutation.

## Row 088: def encrypt(str : str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def encrypt(str : str) -> str:88`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_89.lean`; exported text matches: `True`.

Lowercase validity is an output antecedent and rotation equation appears reversed; nonlowercase results can pass vacuously.

## Row 089: def next_smallest(lst: List[int]) -> Optional[int]

- Task ID: `specgen:lean:amitayusht/clever:def next_smallest(lst: List[int]) -> Optional[int]:89`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: smallest_distinct_second.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_90.lean`; exported text matches: `True`.

some branch does not require result to occur in the list. Input contains unrevised reviewer/specification commentary.

## Row 090: def is_bored(s: str) -> int

- Task ID: `specgen:lean:amitayusht/clever:def is_bored(s: str) -> int:90`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_91.lean`; exported text matches: `True`.

Recursive step evaluates the suffix after a delimiter rather than the preceding sentence; may miss/double-count sentence starts.

## Row 091: def any_int(a: float, b: float, c: float) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def any_int(a: float, b: float, c: float) -> bool:91`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_92.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 092: def encode(s : str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def encode(s : str) -> str:92`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_93.lean`; exported text matches: `True`.

Case branches are implication chains without grouping; verify whether lowercase inputs are constrained at all.

## Row 093: def sum_largest_prime(lst : list[int]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def sum_largest_prime(lst : list[int]) -> int:93`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_94.lean`; exported text matches: `True`.

No-prime-list behavior is not described or constrained by reference.

## Row 094: def check_dict_case(s : dict[str, str]) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def check_dict_case(s : dict[str, str]) -> bool:94`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_95.lean`; exported text matches: `True`.

Case test uses equality to lower/upper transformations; numeric-only and empty keys satisfy both. Clarify intended meaning of lower/upper case.

## Row 095: def count_up_to(n : int) -> list[int]

- Task ID: `specgen:lean:amitayusht/clever:def count_up_to(n : int) -> list[int]:95`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_96.lean`; exported text matches: `True`.

Public text says first n primes and less than n, which conflict; reference selects all primes below n without ordering or duplicate restrictions.

## Row 096: def multiply(a : Int, b : Int) -> Int

- Task ID: `specgen:lean:amitayusht/clever:def multiply(a : Int, b : Int) -> Int:96`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_97.lean`; exported text matches: `True`.

Signed unit-digit convention is unclear; reference uses Lean Int modulo, which differs from absolute last-digit convention for negatives.

## Row 097: def count_upper(s : String) -> Int

- Task ID: `specgen:lean:amitayusht/clever:def count_upper(s : String) -> Int:97`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_98.lean`; exported text matches: `True`.

Reference zero condition examines all positions rather than only even indices.

## Row 098: def closest_integer(s : String) -> Option Int

- Task ID: `specgen:lean:amitayusht/clever:def closest_integer(s : String) -> Option Int:98`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_99.lean`; exported text matches: `True`.

Reference compares against integer part and ignores fractional digits; Option-valued comparisons also require compilation review.

## Row 099: def make_a_pile(n: int) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def make_a_pile(n: int) -> List[int]:99`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_100.lean`; exported text matches: `True`.

Positive-input restriction appears in prose but not as a reference guard; full Int-domain equivalence is not appropriate.

## Row 100: def words_string(s: string) -> List[string]

- Task ID: `specgen:lean:amitayusht/clever:def words_string(s: string) -> List[string]:100`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_101.lean`; exported text matches: `False`.

Leading or repeated separators can generate empty first words; word-token convention needs checking.

## Row 101: def choose_num(x: int, y: int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def choose_num(x: int, y: int) -> int:101`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_102.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 102: def rounded_avg(n: nat, m: nat) -> Option[string]

- Task ID: `specgen:lean:amitayusht/clever:def rounded_avg(n: nat, m: nat) -> Option[string]:102`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_103.lean`; exported text matches: `True`.

Reference uses Nat division (floor) rather than nearest rounding, and silently requires a 0b prefix.

## Row 103: def unique_digits(x: List[nat]) -> List[nat]

- Task ID: `specgen:lean:amitayusht/clever:def unique_digits(x: List[nat]) -> List[nat]:103`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_104.lean`; exported text matches: `True`.

Reference checks membership and ordering but not multiplicity, despite returning all eligible elements.

## Row 104: def by_length(arr: List[int]) -> List[string]

- Task ID: `specgen:lean:amitayusht/clever:def by_length(arr: List[int]) -> List[string]:104`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `failed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_105.lean`; exported text matches: `False`.

Reference omits multiplicity and permits named digits absent from input if other constraints hold.

## Row 105: def f(n: int) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def f(n: int) -> List[int]:105`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_106.lean`; exported text matches: `True`.

Input n domain is not restricted to nonnegative, while length=n cannot hold for negative n.

## Row 106: def even_odd_palindrome(n: nat) -> (nat, nat)

- Task ID: `specgen:lean:amitayusht/clever:def even_odd_palindrome(n: nat) -> (nat, nat):106`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_107.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 107: def count_nums(arr: List[int]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def count_nums(arr: List[int]) -> int:107`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_108.lean`; exported text matches: `False`.

Nat.digits is little-endian; reference negates the least significant digit instead of the first signed digit.

## Row 108: def move_one_ball(arr: List[int]) -> bool

- Task ID: `specgen:lean:amitayusht/clever:def move_one_ball(arr: List[int]) -> bool:108`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_109.lean`; exported text matches: `True`.

Nat subtraction in rotation indexing saturates instead of wrapping. Empty-array behavior also needs precedence review.

## Row 109: def exchange(lst1: list[int], lst2: list[int]) -> str

- Task ID: `specgen:lean:amitayusht/clever:def exchange(lst1: list[int], lst2: list[int]) -> str:109`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_110.lean`; exported text matches: `True`.

The direction result=YES -> possible is absent; YES can pass when exchange is impossible.

## Row 110: def histogram(s : str) -> Dict[str, int]

- Task ID: `specgen:lean:amitayusht/clever:def histogram(s : str) -> Dict[str, int]:110`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_111.lean`; exported text matches: `True`.

All reference conditions lie under forall key in result.keys; empty map passes on nonempty input.

## Row 111: def reverse_delete(s : str, c : str) -> (str, bool)

- Task ID: `specgen:lean:amitayusht/clever:def reverse_delete(s : str, c : str) -> (str, bool):111`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_112.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 112: def odd_count(lst : list[str]) -> list[str]

- Task ID: `specgen:lean:amitayusht/clever:def odd_count(lst : list[str]) -> list[str]:112`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_113.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 113: def minSubArraySum(nums : list[int]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def minSubArraySum(nums : list[int]) -> int:113`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_114.lean`; exported text matches: `True`.

List.sublists enumerates subsequences, not contiguous subarrays; this changes the minimization problem.

## Row 114: def max_fill_count(grid : list[list[int]], capacity : int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def max_fill_count(grid : list[list[int]], capacity : int) -> int:114`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: [{"kind": "exact_source_id", "rows": [114, 115]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_115.lean`; exported text matches: `True`.

Reference forces result!=0 for any nonempty grid, conflicting with a nonempty all-zero well. Public size/capacity constraints are not all represented.

## Row 115: def max_fill_count(grid : list[list[int]], capacity : int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def max_fill_count(grid : list[list[int]], capacity : int) -> int:115`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: [{"kind": "exact_source_id", "rows": [114, 115]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_116.lean`; exported text matches: `True`.

Public signature is copied from max_fill_count but description/reference concern sorting by bit count. Reference compares binary digit lists rather than popcounts and uses strict tie ordering.

## Row 116: def select_words(s : str, n : int) -> list[str]

- Task ID: `specgen:lean:amitayusht/clever:def select_words(s : str, n : int) -> list[str]:116`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `failed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_117.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 117: def get_closest_vowel(s : str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def get_closest_vowel(s : str) -> str:117`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_118.lean`; exported text matches: `True`.

Reference permits nonadjacent consonants around the vowel; public "between two consonants" likely intends immediate neighbors, requiring clarification.

## Row 118: def match_parens(l : list[str]) -> str

- Task ID: `specgen:lean:amitayusht/clever:def match_parens(l : list[str]) -> str:118`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: balanced_paren_non_computable.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: balanced_parentheses.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_119.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 119: def maximum(arr: List[int], k: int) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def maximum(arr: List[int], k: int) -> List[int]:119`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_120.lean`; exported text matches: `True`.

Recursive reference calls impl with k-1; specify whether equivalence is pointwise or universally closed over all inputs.

## Row 120: def solution(lst: List[int]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def solution(lst: List[int]) -> int:120`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_121.lean`; exported text matches: `True`.

Reference inspects i+1 with i even, hence odd indices, although description asks even positions; a singleton is forced to zero.

## Row 121: def add_elements(arr: List[int], k: int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def add_elements(arr: List[int], k: int) -> int:121`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_122.lean`; exported text matches: `True`.

Reference conjoins existence of an eligible element even when none of the first k entries have at most two digits.

## Row 122: def get_odd_collatz (n: int) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def get_odd_collatz (n: int) -> List[int]:122`.
- Recoverability: `needs_clarification`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: collatz_reachable.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_123.lean`; exported text matches: `True`.

Unconditional total finite output over all positive inputs touches Collatz termination; keep totality assumptions explicit.

## Row 123: def valid_date(date: str) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def valid_date(date: str) -> Bool:123`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_124.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 124: def minPath(grid, k)

- Task ID: `specgen:lean:amitayusht/clever:def minPath(grid, k):124`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_125.lean`; exported text matches: `True`.

Reference requires strict lexicographic inequality against every valid path, including itself; path validity uses length as antecedent. Review recursive termination and range condition [1,n^2].

## Row 125: def is_sorted(lst: List[int]) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def is_sorted(lst: List[int]) -> Bool:125`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_126.lean`; exported text matches: `True`.

Implication chains underconstrain result=false; clarify whether "more than 1 duplicate" means count>2.

## Row 126: def intersection(interval1: Tuple[Int, Int], interval2: Tuple[Int, Int]) -> str

- Task ID: `specgen:lean:amitayusht/clever:def intersection(interval1: Tuple[Int, Int], interval2: Tuple[Int, Int]) -> str:126`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_127.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 127: def prod_signs(arr: List[int]) -> Optional[int]

- Task ID: `specgen:lean:amitayusht/clever:def prod_signs(arr: List[int]) -> Optional[int]:127`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_128.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 128: def split_words(txt)

- Task ID: `specgen:lean:amitayusht/clever:def split_words(txt):128`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_129.lean`; exported text matches: `True`.

Output representation Option(List String) x Option Nat is not given publicly, and reference tests character code rather than requested lowercase count.

## Row 129: def tri(n: int) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def tri(n: int) -> List[int]:129`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_130.lean`; exported text matches: `True`.

Reference length=n contradicts public n+1 and constrains recursive prefix inconsistently.

## Row 130: def digits(n: int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def digits(n: int) -> int:130`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_131.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 131: def is_nested(string: str) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def is_nested(string: str) -> Bool:131`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: balanced_paren_non_computable, count_max_paren_depth, is_subsequence.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: balanced_parentheses.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_132.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 132: def sum_squares(lst: List[float]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def sum_squares(lst: List[float]) -> int:132`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_133.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 133: def check_if_last_char_is_a_letter(txt: str) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def check_if_last_char_is_a_letter(txt: str) -> Bool:133`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_134.lean`; exported text matches: `True`.

String.join tail removes separators, and natural subtraction in alphabet check admits characters below a; review false positives.

## Row 134: def can_arrange(arr: List[int]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def can_arrange(arr: List[int]) -> int:134`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_135.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 135: def largest_smallest_integers(lst: List[int]) -> Tuple[ Optional[Int], Optional[Int] ]

- Task ID: `specgen:lean:amitayusht/clever:def largest_smallest_integers(lst: List[int]) -> Tuple[ Optional[Int], Optional[Int] ]:135`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_136.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 136: def is_equal_to_sum_even(n: int) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def is_equal_to_sum_even(n: int) -> Bool:136`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_138.lean`; exported text matches: `True`.

Reference allows zero as an even summand despite public requirement of four positive even numbers.

## Row 137: def special_factorial(n: int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def special_factorial(n: int) -> int:137`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_139.lean`; exported text matches: `True`.

Nat division equality allows remainder slack; e.g. result/factorial does not force exact multiplication.

## Row 138: def fix_spaces(text: str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def fix_spaces(text: str) -> str:138`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_140.lean`; exported text matches: `True`.

Reference may choose a nonmaximal space prefix, permitting long runs to become multiple underscores instead of one hyphen.

## Row 139: def file_name_check(file_name: str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def file_name_check(file_name: str) -> str:139`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_141.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 140: def sum_squares(lst: List[int]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def sum_squares(lst: List[int]) -> int:140`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_142.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 141: def words_in_sentence(sentence: str) -> str

- Task ID: `specgen:lean:amitayusht/clever:def words_in_sentence(sentence: str) -> str:141`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_143.lean`; exported text matches: `True`.

Public input says words separated by spaces but constraints say only letters; reference also guards on every character being alphabetic.

## Row 142: def simplify(x: str, n: str) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def simplify(x: str, n: str) -> Bool:142`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_144.lean`; exported text matches: `True`.

Reference k*p1*p2=q1*q2 reverses divisibility: it tests whether product numerator divides denominator, not whether x*n is integral.

## Row 143: def order_by_points(nums: List[int]) -> List[int]

- Task ID: `specgen:lean:amitayusht/clever:def order_by_points(nums: List[int]) -> List[int]:143`.
- Recoverability: `needs_clarification`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: digit_sum.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `failed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_145.lean`; exported text matches: `False`.

Signed digit-sum convention is not specified publicly, while source-only helper fixes one.

## Row 144: def specialFilter(nums: List[int]) -> int

- Task ID: `specgen:lean:amitayusht/clever:def specialFilter(nums: List[int]) -> int:144`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_146.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 145: def get_max_triples(n: int) -> int

- Task ID: `specgen:lean:amitayusht/clever:def get_max_triples(n: int) -> int:145`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_147.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 146: def bf(planet1: str, planet2: str) -> List[str]

- Task ID: `specgen:lean:amitayusht/clever:def bf(planet1: str, planet2: str) -> List[str]:146`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `failed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_148.lean`; exported text matches: `False`.

Public return annotation says List[str] but prose says tuple; reference uses List String.

## Row 147: def sorted_list_sum(lst: List[str]) -> List[str]

- Task ID: `specgen:lean:amitayusht/clever:def sorted_list_sum(lst: List[str]) -> List[str]:147`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_149.lean`; exported text matches: `True`.

Reference does not require emitted head to belong to input. Text also both discusses different lengths and assumes equal lengths.

## Row 148: def x_or_y(int n, int x, int y) -> int

- Task ID: `specgen:lean:amitayusht/clever:def x_or_y(int n, int x, int y) -> int:148`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_150.lean`; exported text matches: `True`.

When x=y the two biconditionals require the same equality to be both true and false depending on primality.

## Row 149: def double_the_difference(numbers: List[float]) -> Int

- Task ID: `specgen:lean:amitayusht/clever:def double_the_difference(numbers: List[float]) -> Int:149`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_151.lean`; exported text matches: `True`.

When the first value is excluded, multi-element branch returns zero instead of adding the tail contribution.

## Row 150: def compare(scores: List float, guesses: List float) -> List [float]

- Task ID: `specgen:lean:amitayusht/clever:def compare(scores: List float, guesses: List float) -> List [float]:150`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_152.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 151: def Strongest_Extension(class_name: String, extensions: List[String]) -> String

- Task ID: `specgen:lean:amitayusht/clever:def Strongest_Extension(class_name: String, extensions: List[String]) -> String:151`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_153.lean`; exported text matches: `True`.

CAP-SM is Nat subtraction in reference, so negative strengths saturate to zero, contradicting the negative-strength example.

## Row 152: def cycpattern_check(String a, String b) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def cycpattern_check(String a, String b) -> Bool:152`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_154.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 153: def even_odd_count(num: int) -> Tuple[int, int]

- Task ID: `specgen:lean:amitayusht/clever:def even_odd_count(num: int) -> Tuple[int, int]:153`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_155.lean`; exported text matches: `True`.

Recurrence has no zero base case; at num=0 it requires a count equal to itself plus one.

## Row 154: def int_to_mini_roman(num: Nat) -> String

- Task ID: `specgen:lean:amitayusht/clever:def int_to_mini_roman(num: Nat) -> String:154`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: isValidRoman, romanToDecimal.
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_156.lean`; exported text matches: `True`.

Lowercase-result validity is an antecedent, allowing arbitrary nonlowercase strings.

## Row 155: def right_angle_triangle(a: Nat, b: Nat, c: Nat) -> Bool

- Task ID: `specgen:lean:amitayusht/clever:def right_angle_triangle(a: Nat, b: Nat, c: Nat) -> Bool:155`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_157.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 156: def find_max(words: List String) -> String

- Task ID: `specgen:lean:amitayusht/clever:def find_max(words: List String) -> String:156`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_158.lean`; exported text matches: `True`.

Empty-list behavior is absent publicly; reference empty-result iff empty-list conflicts with singleton empty-string input.

## Row 157: def eat(number: Nat, need: Nat, remaining: Nat) -> List Nat

- Task ID: `specgen:lean:amitayusht/clever:def eat(number: Nat, need: Nat, remaining: Nat) -> List Nat:157`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_159.lean`; exported text matches: `True`.

Nat subtraction equations may admit too-small totals or too-large remaining stock when one operand is zero.

## Row 158: def do_algebra(operator: List String, operand: List Nat) -> Int

- Task ID: `specgen:lean:amitayusht/clever:def do_algebra(operator: List String, operand: List Nat) -> Int:158`.
- Recoverability: `needs_clarification`.
- Context: `missing_source_helpers`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: evalArith_precedence, mergeAlternately.
- Target: `implementation_parameterized_predicate`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_160.lean`; exported text matches: `True`.

Exact helper grammar/precedence is not supplied; division-by-zero and exponent associativity need explicit conventions.

## Row 159: def solve(string : String) -> String

- Task ID: `specgen:lean:amitayusht/clever:def solve(string : String) -> String:159`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: character_case_transform.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_161.lean`; exported text matches: `True`.

Disjunction of case implications is vacuous in one branch for either uppercase or lowercase input.

## Row 160: def generate_integers(a : Nat, b : Nat) -> List Nat

- Task ID: `specgen:lean:amitayusht/clever:def generate_integers(a : Nat, b : Nat) -> List Nat:160`.
- Recoverability: `needs_clarification`.
- Context: `lean_signature_convention_not_supplied`. Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `implementation_parameterized_predicate`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.24.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/clever/src/lean4/human_eval/problem_163.lean`; exported text matches: `True`.

Reference requires output length>1 even for intervals with zero or one eligible value, and permits values above digit 9.

## Row 161: verina_advanced_68

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_68:161`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: run_length_encoding.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_68/task.lean`; exported text matches: `True`.

Text says strict character/digit alternation but accepts multi-digit counts; reference also does not require maximal runs (e.g. repeated adjacent same-character groups).

## Row 162: verina_basic_70

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_70:162`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_70/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 163: verina_advanced_42

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_42:163`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_42/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 164: verina_basic_100

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_100:164`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: triple_integer.
- Exact-text groups: [{"kind": "exact_reference", "rows": [164, 326]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_100/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 165: verina_basic_95

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_95:165`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_95/task.lean`; exported text matches: `False`.

Reference omits result.size=arr.size even though public output explicitly preserves array size.

## Row 166: verina_advanced_81

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_81:166`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: distinct_sorted_list.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_81/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 167: verina_basic_46

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_46:167`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_46/task.lean`; exported text matches: `False`.

Reference allows any result<-1 and omits upper bound on nonnegative indices.

## Row 168: verina_basic_14

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_14:168`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_14/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 169: verina_basic_36

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_36:169`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_36/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 170: verina_advanced_64

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_64:170`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_64/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 171: verina_basic_49

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_49:171`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_49/task.lean`; exported text matches: `False`.

Public output Bool x Int with -1 sentinel conflicts with typed Option Nat result; reference adds nonempty-array precondition.

## Row 172: verina_basic_8

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_8:172`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: minimum_two_integers.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_8/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 173: verina_advanced_33

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_33:173`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: longest_increasing_subsequence_length.
- Exact-text groups: [{"kind": "exact_reference", "rows": [173, 259, 263]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_33/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 174: verina_basic_59

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_59:174`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_59/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 175: verina_advanced_56

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_56:175`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: zeroes_to_end.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_56/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 176: verina_basic_60

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_60:176`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: even_array_filter.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_60/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 177: verina_advanced_38

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_38:177`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_38/task.lean`; exported text matches: `True`.

Meaning of span is ambiguous (union length versus outer span), and endpoint ordering/validity conventions are not explicit.

## Row 178: verina_basic_68

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_68:178`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: search_first_index.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_68/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 179: verina_advanced_71

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_71:179`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_71/task.lean`; exported text matches: `False`.

Tie clause r.length>=result.length OR (equal and lex) makes lexicographic condition redundant; k=0/empty-substring convention also differs.

## Row 180: verina_advanced_59

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_59:180`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: palindrome_normalization.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_59/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 181: verina_advanced_24

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_24:181`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: longest_increasing_subsequence_length.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_24/task.lean`; exported text matches: `True`.

Public text calls nums an Array but supplied signature/reference use List; typed metadata resolves representation but prose should be cleaned.

## Row 182: verina_advanced_69

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_69:182`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: insertion_index.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_69/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 183: verina_advanced_2

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_2:183`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: longest_common_subsequence_length.
- Exact-text groups: [{"kind": "exact_input", "rows": [183, 316]}, {"kind": "exact_reference", "rows": [183, 316]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_2/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 184: verina_advanced_52

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_52:184`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_52/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 185: verina_advanced_75

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_75:185`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: maximum_subarray.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_75/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 186: verina_basic_39

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_39:186`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_39/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 187: verina_basic_15

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_15:187`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: VERINA upstream.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_15/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 188: verina_advanced_80

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_80:188`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: two_sum.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_80/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 189: verina_advanced_77

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_77:189`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: water_trapping.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_77/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 190: verina_basic_30

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_30:190`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_30/task.lean`; exported text matches: `True`.

Reference requires nonempty arrays although public preconditions allow equal empty arrays.

## Row 191: verina_advanced_18

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_18:191`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_18/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 192: verina_advanced_21

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_21:192`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: palindrome_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_21/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 193: verina_basic_52

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_52:193`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: sort_integer_array.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_52/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 194: verina_basic_71

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_71:194`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_71/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 195: verina_basic_56

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_56:195`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_56/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 196: verina_basic_34

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_34:196`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: even_array_filter.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_34/task.lean`; exported text matches: `False`.

Reference preserves only element membership and first-index order, not multiplicity; differs from equivalent even-filter task row176.

## Row 197: verina_basic_65

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_65:197`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_65/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 198: verina_advanced_35

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_35:198`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: majority_guaranteed_integer, majority_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_35/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 199: verina_advanced_8

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_8:199`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_8/task.lean`; exported text matches: `False`.

Reference permits result<-1 by vacuous implications. Public array terminology differs from List signature.

## Row 200: verina_advanced_12

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_12:200`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: duplicate_first.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_12/task.lean`; exported text matches: `False`.

Public text conflicts between -1 and none. Export chooses first value that repeats, not value whose second occurrence is earliest: [1,2,2,1] selects 1 rather than 2. Pinned upstream postcondition uses secondOccIdx instead.

## Row 201: verina_advanced_11

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_11:201`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: majority_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_11/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 202: verina_basic_66

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_66:202`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: even_integer.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_66/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 203: verina_advanced_32

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_32:203`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: longest_increasing_subsequence_length.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_32/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 204: verina_basic_84

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_84:204`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_84/task.lean`; exported text matches: `False`.

Reference does not constrain result size, permitting extra output elements.

## Row 205: verina_basic_35

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_35:205`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: zeroes_to_end.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_35/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 206: verina_basic_93

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_93:206`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: [{"kind": "exact_reference", "rows": [206, 322]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_93/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 207: verina_advanced_7

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_7:207`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_7/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 208: verina_advanced_54

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_54:208`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_54/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 209: verina_basic_22

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_22:209`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_22/task.lean`; exported text matches: `False`.

Public text says order does not matter and also requires sorted output. Reference lacks output uniqueness.

## Row 210: verina_advanced_66

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_66:210`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_66/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 211: verina_basic_69

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_69:211`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: search_first_index.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_69/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 212: verina_basic_7

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_7:212`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_7/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 213: verina_basic_106

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_106:213`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_106/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 214: verina_advanced_23

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_23:214`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_23/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 215: verina_basic_23

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_23:215`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_23/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 216: verina_basic_48

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_48:216`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_48/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 217: verina_advanced_73

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_73:217`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: missing_natural.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_73/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 218: verina_advanced_45

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_45:218`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: maximum_subarray.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_45/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 219: verina_basic_74

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_74:219`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: maximum_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_74/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 220: verina_basic_82

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_82:220`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_82/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 221: verina_basic_1

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_1:221`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_1/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 222: verina_advanced_14

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_14:222`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_14/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 223: verina_advanced_4

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_4:223`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: longest_increasing_subsequence_length.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_4/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 224: verina_advanced_22

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_22:224`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_22/task.lean`; exported text matches: `True`.

Output prose calls result integer while task is Boolean; supplied signature resolves type but contradiction should be removed.

## Row 225: verina_basic_19

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_19:225`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_19/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 226: verina_basic_76

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_76:226`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: minimum_two_integers.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_76/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 227: verina_advanced_39

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_39:227`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: maximum_natural_list, maximum_representations.
- Exact-text groups: [{"kind": "exact_input", "rows": [227, 268]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_39/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 228: verina_basic_63

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_63:228`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; task-specific prelude omitted.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: close_pair.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_63/task.lean`; exported text matches: `False`.

Distinct values versus distinct positions is unclear; reference permits equal-valued pairs. Public finite threshold is not fully captured (isInf threshold omitted).

## Row 229: verina_advanced_19

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_19:229`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: palindrome_normalization.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_19/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 230: verina_basic_89

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_89:230`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_89/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 231: verina_basic_40

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_40:231`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: smallest_distinct_second.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_40/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 232: verina_basic_97

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_97:232`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_97/task.lean`; exported text matches: `False`.

Reference omits result.size=a.size.

## Row 233: verina_basic_78

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_78:233`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_78/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 234: verina_advanced_65

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_65:234`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_65/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 235: verina_advanced_67

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_67:235`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: run_length_encoding.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_67/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 236: verina_advanced_60

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_60:236`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_60/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 237: verina_advanced_61

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_61:237`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_61/task.lean`; exported text matches: `True`.

Native Lean 4.18 accepts the exported contract. Inspection with #print and pp.coercions confirms that result[i]! is coerced to some result[i]!, so the earlier suspected Int/Option type error is disproved. The O(n)/no-division requirement is still not checked by this extensional contract.

## Row 238: verina_advanced_31

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_31:238`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: longest_increasing_subsequence_length.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_31/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 239: verina_basic_6

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_6:239`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_6/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 240: verina_basic_50

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_50:240`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: integer_absolute_value_demo.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_50/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 241: verina_advanced_10

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_10:241`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_10/task.lean`; exported text matches: `False`.

Precondition omits requirement that n factors over supplied primes; reference also permits duplicate prime entries splitting the exponent.

## Row 242: verina_advanced_62

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_62:242`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: water_trapping.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_62/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 243: verina_basic_11

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_11:243`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_11/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 244: verina_basic_33

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_33:244`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: missing_natural.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_33/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 245: verina_advanced_72

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_72:245`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_72/task.lean`; exported text matches: `True`.

Zero-input prime-factor convention is unstated; reference returns zero for n=0 even though listed primes divide zero.

## Row 246: verina_basic_38

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_38:246`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_38/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 247: verina_advanced_55

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_55:247`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_55/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 248: verina_basic_25

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_25:248`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; task-specific prelude omitted.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_25/task.lean`; exported text matches: `True`.

Text calls mean of 0 through n an average but divides by n rather than n+1. Formula is explicit but terminology is inconsistent.

## Row 249: verina_advanced_17

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_17:249`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: sort_integer_list.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_17/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 250: verina_basic_43

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_43:250`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_43/task.lean`; exported text matches: `True`.

At n=1 the natural-subtraction formula has RHS 15, so result=1; larger cases require formula validation; no mismatch asserted from syntax alone.

## Row 251: verina_basic_88

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_88:251`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_88/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 252: verina_advanced_53

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_53:252`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_53/task.lean`; exported text matches: `True`.

Public positive-elements domain is not reflected in precondition; broader-domain reference should be evaluated under declared input assumptions.

## Row 253: verina_advanced_6

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_6:253`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_6/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 254: verina_advanced_37

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_37:254`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: majority_guaranteed_integer, majority_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_37/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 255: verina_basic_94

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_94:255`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_94/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 256: verina_advanced_50

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_50:256`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: merge_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_50/task.lean`; exported text matches: `True`.

"Included once and only once" is ambiguous between occurrences and distinct values; reference preserves all occurrences.

## Row 257: verina_basic_16

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_16:257`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_16/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 258: verina_basic_102

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_102:258`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: two_sum.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_102/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 259: verina_advanced_25

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_25:259`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: longest_increasing_subsequence_length.
- Exact-text groups: [{"kind": "exact_reference", "rows": [173, 259, 263]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_25/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 260: verina_basic_9

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_9:260`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_9/task.lean`; exported text matches: `True`.

Reference requires both arrays nonempty, whereas public description permits arbitrary arrays.

## Row 261: verina_basic_53

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_53:261`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: sum_to_n.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_53/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 262: verina_advanced_9

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_9:262`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_9/task.lean`; exported text matches: `False`.

Text says three Nat inputs but lists only n,d; metadata supplies two parameters.

## Row 263: verina_advanced_34

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_34:263`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: longest_increasing_subsequence_length.
- Exact-text groups: [{"kind": "exact_reference", "rows": [173, 259, 263]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_34/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 264: verina_advanced_13

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_13:264`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_13/task.lean`; exported text matches: `False`.

Public chords are pairs but metadata uses lists; reference second intersection branch mixes sorted and original chords and omits chord-count=N and upper N bound.

## Row 265: verina_basic_92

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_92:265`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: swap_two_integers.
- Exact-text groups: [{"kind": "exact_reference", "rows": [265, 320]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_92/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 266: verina_basic_45

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_45:266`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_45/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 267: verina_advanced_51

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_51:267`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: merge_sorted_integer_lists, merge_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_51/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 268: verina_advanced_40

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_40:268`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: maximum_natural_list, maximum_representations.
- Exact-text groups: [{"kind": "exact_input", "rows": [227, 268]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_40/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 269: verina_basic_5

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_5:269`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_5/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 270: verina_basic_85

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_85:270`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_85/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 271: verina_basic_17

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_17:271`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: character_case_transform.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_17/task.lean`; exported text matches: `False`.

Public uppercase wording lacks ASCII restriction; source helper only recognizes A-Z.

## Row 272: verina_advanced_36

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_36:272`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: majority_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_36/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 273: verina_basic_73

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_73:273`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_73/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 274: verina_basic_61

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_61:274`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_61/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 275: verina_basic_20

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_20:275`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_20/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 276: verina_basic_4

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_4:276`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_4/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 277: verina_advanced_48

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_48:277`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: sort_integer_list.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_48/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 278: verina_basic_90

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_90:278`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_90/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 279: verina_basic_104

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_104:279`.
- Recoverability: `needs_clarification`.
- Context: `missing_source_helpers`. Typed signature supplied; task-specific prelude omitted.
- Detected omitted helpers/types: Map, empty, insert.
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_104/task.lean`; exported text matches: `False`.

Public metadata references custom Map type, but its structure definition is not supplied in AgentTask; key uniqueness and duplicate-input semantics require review.

## Row 280: verina_basic_58

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_58:280`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_58/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 281: verina_advanced_57

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_57:281`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_57/task.lean`; exported text matches: `True`.

Sentence "length constraints are" is incomplete, though remaining description defines the extensional task.

## Row 282: verina_basic_47

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_47:282`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_47/task.lean`; exported text matches: `True`.

Reference assumes nonempty array; public description states only non-null.

## Row 283: verina_basic_75

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_75:283`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_75/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 284: verina_basic_108

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_108:284`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: prefix_accumulation_demo.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_108/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 285: verina_basic_37

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_37:285`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: search_first_index.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_37/task.lean`; exported text matches: `False`.

Reference permits result<-1 and does not bound successful index by array size.

## Row 286: verina_basic_98

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_98:286`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: triple_integer.
- Exact-text groups: [{"kind": "exact_reference", "rows": [286, 329]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_98/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 287: verina_advanced_46

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_46:287`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: maximum_subarray.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_46/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 288: verina_basic_57

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_57:288`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_57/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 289: verina_advanced_20

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_20:289`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_20/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 290: verina_basic_77

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_77:290`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_77/task.lean`; exported text matches: `False`.

Reference omits output outer/inner sizes despite explicitly requiring the same structure.

## Row 291: verina_advanced_49

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_49:291`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: merge_sorted_integer_lists, merge_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_49/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 292: verina_advanced_28

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_28:292`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_28/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 293: verina_basic_44

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_44:293`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: VERINA upstream.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_44/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 294: verina_basic_79

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_79:294`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_79/task.lean`; exported text matches: `False`.

Reference does not force the first post-x element exceeding m; p=last index can satisfy even when an earlier qualifying index exists.

## Row 295: verina_basic_81

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_81:295`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_81/task.lean`; exported text matches: `False`.

Opening paragraph reverses quotient/remainder roles at zero divisor; detailed output and reference use (remainder,quotient)=(x,0).

## Row 296: verina_basic_51

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_51:296`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: insertion_index.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_51/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 297: verina_basic_13

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_13:297`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_13/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 298: verina_basic_87

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_87:298`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: sort_integer_array.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_87/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 299: verina_basic_83

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_83:299`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_83/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 300: verina_advanced_43

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_43:300`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_43/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 301: verina_basic_105

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_105:301`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_105/task.lean`; exported text matches: `True`.

Prose describes unequal-length padding and also limits specification to equal lengths; choose and publish one domain.

## Row 302: verina_basic_42

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_42:302`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_42/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 303: verina_advanced_47

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_47:303`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_47/task.lean`; exported text matches: `False`.

Reference requires covering input intervals but not equality of coverage; an arbitrarily oversized enclosing interval can pass.

## Row 304: verina_advanced_70

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_70:304`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_70/task.lean`; exported text matches: `True`.

Public permutation language does not explicitly exclude empty list; reference requires n>0.

## Row 305: verina_basic_18

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_18:305`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_18/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 306: verina_basic_10

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_10:306`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_10/task.lean`; exported text matches: `True`.

Reference excludes empty arrays despite public only non-null assumption.

## Row 307: verina_advanced_16

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_16:307`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: sort_integer_list.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_16/task.lean`; exported text matches: `True`.

Insertion-sort algorithm requirement is not represented by the extensional sorted-permutation reference; separate algorithmic compliance from SpecGen.

## Row 308: verina_advanced_44

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_44:308`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_44/task.lean`; exported text matches: `True`.

Public constraints conflict (positive k versus k>1; positive result versus negative maximum). Reference permits k=1 and negative maxima.

## Row 309: verina_basic_72

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_72:309`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_72/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 310: verina_basic_26

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_26:310`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: even_integer.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_26/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 311: verina_advanced_29

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_29:311`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_29/task.lean`; exported text matches: `False`.

Public longest nonempty-subarray wording omits empty-input behavior; reference explicitly returns zero for empty input.

## Row 312: verina_advanced_1

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_1:312`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_1/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 313: verina_basic_41

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_41:313`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_41/task.lean`; exported text matches: `True`.

Public explicitly requires true for empty input; reference excludes empty arrays.

## Row 314: verina_advanced_79

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_79:314`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: two_sum.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_79/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 315: verina_advanced_58

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_58:315`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_58/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 316: verina_advanced_3

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_3:316`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: longest_common_subsequence_length.
- Exact-text groups: [{"kind": "exact_input", "rows": [183, 316]}, {"kind": "exact_reference", "rows": [183, 316]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_3/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 317: verina_basic_2

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_2:317`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_2/task.lean`; exported text matches: `True`.

Prose specifies integers, while the public signature is Array Nat to Option Nat; clarify whether negative inputs are excluded.

## Row 318: verina_basic_103

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_103:318`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_103/task.lean`; exported text matches: `False`.

Reference omits output size preservation.

## Row 319: verina_basic_67

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_67:319`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: palindrome_representations.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_67/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 320: verina_basic_96

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_96:320`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: swap_two_integers.
- Exact-text groups: [{"kind": "exact_reference", "rows": [265, 320]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_96/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 321: verina_advanced_30

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_30:321`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_30/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 322: verina_basic_91

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_91:322`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: swap_two_integers.
- Exact-text groups: [{"kind": "exact_reference", "rows": [206, 322]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_91/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 323: verina_basic_3

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_3:323`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_3/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 324: verina_basic_32

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_32:324`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_32/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 325: verina_basic_86

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_86:325`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_86/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 326: verina_basic_99

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_99:326`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: triple_integer.
- Exact-text groups: [{"kind": "exact_reference", "rows": [164, 326]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_99/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 327: verina_basic_107

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_107:327`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_107/task.lean`; exported text matches: `True`.

Public rounding interval allows either neighboring integer on odd sums, while reference selects floor division. State the rounding policy explicitly.

## Row 328: verina_advanced_5

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_5:328`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_5/task.lean`; exported text matches: `False`.

Reference adds canonical no-leading-zero inputs not stated in public description.

## Row 329: verina_basic_101

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_101:329`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: triple_integer.
- Exact-text groups: [{"kind": "exact_reference", "rows": [286, 329]}]. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_101/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 330: verina_advanced_41

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_41:330`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_41/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 331: verina_basic_27

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_27:331`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `concern`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: duplicate_first.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_27/task.lean`; exported text matches: `False`.

Public Bool x Char return conflicts with metadata/reference Option Char. Specify what "first repeated" means by second occurrence.

## Row 332: verina_basic_28

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_28:332`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: prime_predicate.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_28/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 333: verina_basic_64

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_64:333`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_64/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 334: verina_advanced_78

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_78:334`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: two_sum.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_78/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 335: verina_advanced_63

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_63:335`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_63/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 336: verina_basic_21

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_21:336`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_21/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 337: verina_basic_31

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_31:337`.
- Recoverability: `needs_clarification`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: character_case_transform.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_31/task.lean`; exported text matches: `False`.

Public lowercase wording lacks ASCII restriction; source helper only recognizes a-z.

## Row 338: verina_basic_54

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_54:338`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_54/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 339: verina_basic_12

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_12:339`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_12/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 340: verina_basic_29

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_29:340`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_29/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 341: verina_basic_62

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_62:341`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: search_first_index.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_62/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 342: verina_basic_55

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_55:342`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_55/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 343: verina_advanced_74

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_74:343`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_74/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 344: verina_advanced_27

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_27:344`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_27/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 345: verina_advanced_15

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_15:345`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_15/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 346: verina_basic_24

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_24:346`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_24/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 347: verina_advanced_76

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_76:347`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_76/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 348: verina_advanced_26

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_advanced_26:348`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `failed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_advanced_26/task.lean`; exported text matches: `False`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.

## Row 349: verina_basic_80

- Task ID: `specgen:lean:sunblaze-ucb/verina:verina_basic_80:349`.
- Recoverability: `no_obvious_conflict_in_screen`.
- Context: `no_missing_task_aux_detected`. Typed signature supplied; no task_aux block in inspected source.
- Detected omitted helpers/types: none detected (not a complete dependency proof).
- Target: `precondition_and_postcondition`; reference alignment: `not_certified`.
- Wrong-output acceptance proved under Lean 4.20: `False` (false means no such proof recorded, not correctness).
- Native exported full contract: `passed`, requires 4.18.0. Upstream full contract: `passed`. Compatibility projection: `passed`.
- Reviewed families: none identified; residual similarity not ruled out.
- Exact-text groups: []. Text equality alone does not establish task equivalence.
- Adapter demonstrations: no exact known overlap identified.
- Native source: `.external-tools/verina/datasets/verina/verina_basic_80/task.lean`; exported text matches: `True`.

No obvious description/reference conflict found in single-assistant static screen; not an equivalence certificate.
