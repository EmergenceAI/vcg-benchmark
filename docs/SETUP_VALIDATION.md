# Setup and synchronization validation — 2026-09-10

The implementation and audit-byte fix were validated through commit `b041c30`.
Both development checkouts track `origin/codex/reproducible-setup-and-sync` with
`pull.ff=only`. Kevserv's Git author identity and authenticated push dry-run were
verified. Its editable package imports from the Git checkout; local runtime
reuse is documented in [GIT_WORKFLOW.md](GIT_WORKFLOW.md).

## Fresh Linux setup

An isolated directory on kevserv started with no `.venv`, `.external-tools`, or
private elan installation. With Python 3.13.15 and Git already installed, this
command completed successfully without source edits or manual repairs:

```sh
python3.13 scripts/bootstrap_external_tools.py --dev --verify
```

It created the venv, cloned pinned external tools, installed elan 4.2.4 and Lean
4.20, fetched pinned Mathlib and its cache, and passed five real Lean checks.
One worker handled valid code, rejected a leaked declaration from a prior check,
accepted a tactic proof, and returned `#eval` output. Cold initialization took
94.9 seconds; warm checks took about 0.20–0.26 seconds. End-to-end provisioning
took 15 minutes 35 seconds, including dependency installation on NFS.

All 194 installed distributions covered by `constraints-tested.txt` matched
their pinned versions. Eight constraints named packages absent from this core
installation. The three bootstrap unit tests also passed. No API credentials
or model calls were used for setup validation.

## Platform tests

- **Windows:** 190 tests ran, with 183 passing and seven runtime skips. Two of
  those skipped Lean tests subsequently passed with the existing native Lean
  4.20 binary explicitly available. The standalone Lean-through-Python smoke
  check and GTED's native Lake wrapper also passed; the latter used a temporary
  project with spaces in its path. Native process cleanup tests ran outside
  the execution sandbox, which otherwise prevents terminating descendants.
- **Linux:** 190 tests ran, with 183 passing, six skips, and one archived-byte
  hash failure. After preserving the original audit source bytes in Git, all
  four corpus-audit tests passed on a targeted rerun. No failures remain. The
  full run exercised real Lean, Mathlib precondition checking, VERINA and CLEVER.
  Skips were four Dafny tests, the Windows-only job-object test, and optional
  LeanFlow. No model API calls were made.

The archive fix preserves the original CRLF byte hash rather than changing the
recorded evidence to match Git's normalized copy. Other source files use LF.

A complete fresh Windows dependency/Mathlib installation and a Windows LeanAide
build were not rerun on the memory-constrained laptop. Linux fresh provisioning
and the Windows adapter/compiler checks above are separate evidence. Dafny,
optional LeanFlow and macOS provisioning are outside this validation.

## Logs

Local test logs are in `.eval-runs/setup-validation/`. Server installation and
test logs are in
`/home/nair.203/research/vcg-setup-validation-20260910/.validation/`; the warm Lean
report is `.runtime/lean-session-check.json` in the same validation directory.
These generated artifacts are intentionally not committed.
