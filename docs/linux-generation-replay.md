# Linux metrics replay

The original transferred run remains read-only at .eval-runs/random10-openai-20260909.
The evaluated run is .eval-runs/random10-linux-20260910.

Use scripts/run_random_specgen.py --metrics-only --generation-source SOURCE --out NEW_OUTPUT.
The source must differ from the output. Replay validates the dataset sample, dataset fingerprint,
each task fingerprint, agent name/version, and all successful generation identities before metrics.
It preserves the original generation identity (including Windows paths), output, API evidence,
timestamps, and latency. Per-job generation-replay-provenance.json records source hashes and Linux
evaluation identity. Missing or changed source rows abort replay; they never trigger generation.

Lean is installed in the project's .runtime/elan. Lean 4.20.0 and Mathlib v4.20.0 evaluate the
original 25 generations; LeanAide uses its separate pinned Lean 4.22.0 workspace.
LeanSession retains standard project-file semantics with dependencyBuildMode=never.

GTED needs VCG_GTED_LEAN_WORKSPACE pointing to the compiled Mathlib project.
Both lakefile.lean and lakefile.toml are recognized. The private elan default is 4.20.0 because
LeanInteract also invokes lake outside a project. No upstream metric check was weakened.

LeanScorer uses the upstream Mathesis prompts and score calculation through the OpenAI Responses
transport, requested model gpt-5.6, reasoning effort medium. Actual response models and API evidence
are preserved under evaluation_api_provenance. The runtime credential stays outside the repository;
only its presence and environment-variable name are recorded.

Verification: batch runner regression tests, source replay preservation and missing/changed-row tests,
GTED workspace format tests, scorer prompt/provenance test, all 25 real task fingerprints, and
persistent Lean positive/negative/isolation checks.
