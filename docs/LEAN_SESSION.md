# Persistent Lean checks

`src/vcg_benchmark/lean_session.py` owns Lean's LSP transport and process lifecycle.

```python
from pathlib import Path
from vcg_benchmark.lean_session import LeanSession

session = LeanSession(workspace=Path("/path/to/prepared/mathlib-project"))
try:
    session.init()  # Warm Mathlib once, separately from the per-check timeout.
    result = session.check("import Mathlib\nexample : 1 + 1 = 2 := by norm_num\n")
    print(result.ok, result.diagnostics)
finally:
    session.exit()
```

`with LeanSession(...) as session:` performs the same initialization and cleanup.
`init()` and `exit()` are idempotent. `check()` lazily initializes if necessary.
Each check accepts a **complete source file**, including its imports. The optional
`header` constructor argument is warm-up source, not an implicitly inherited prefix.
For projects without Mathlib use `header=""` or an appropriate import header.

With a workspace, the default command is `lake env lean --server` in that workspace;
without one it is `lean --server`. Lean/Lake must be on PATH and dependencies must
already be prepared. Explicit `command=[...]` and `env={...}` support portable or
custom installations. These settings belong to a session: do not switch projects
or toolchains within it. The module does not download toolchains or Mathlib caches.

## Evaluation integration

`analyze_lean(..., session=session)` borrows a caller-owned session. Normal benchmark
runs and dataset audits use a lazy run-scoped pool automatically. Batched typecheck
and VERINA metric phases each own a pool and close it when their executor finishes,
including on exceptions. A session is reused per worker thread and resolved
workspace. The default is one typecheck worker; `--typecheck-workers N` opts into
more independent, memory-intensive workers.

Built-in SpecGen/ProofGen typechecking, VERINA positive/negative tests and required-input
tests use this path. The core corpus audit's `--compile-compat` also uses persistent
workers. Third-party BEq+/LeanInteract and other external scoring engines retain
their specialized execution protocols; this module does not replace their APIs.
One-shot callers outside a run scope automatically close their temporary session;
use a session or `@with_lean_sessions` around a repeated custom evaluation loop.

The default initialization budget is 600 seconds and the default check budget is
30 seconds. Constructor arguments `init_timeout_sec` and `timeout_sec`, and the
per-call `check(..., timeout_sec=...)`, override them. Evaluation pools also read
`VCG_LEAN_INIT_TIMEOUT_SEC`. Cold startup is not charged to the shorter row deadline.
A check timeout or server crash discards the entire process tree; the next check
starts a fresh session. Such infrastructure failures are reported as unavailable
by `analyze_lean`, not as a false typechecking score.

## Isolation and completion

The session updates one virtual document, replacing the changed suffix. Lean can
reuse unchanged import snapshots. The resulting document contains only the new
source; previous candidate declarations are not appended. The reader uses framed
UTF-8 JSON-RPC and UTF-16 edit positions, ignores stale document versions, retains
the latest diagnostics, and waits for Lean's `textDocument/waitForDiagnostics`
barrier before returning. Receiving an empty intermediate diagnostic notification
does not mean the check passed.

The `didOpen` message sets Lean's `dependencyBuildMode` to `never`, so the tested
4.20 server uses prepared dependencies rather than triggering dependency builds.
Cached `.olean` files avoid recompilation, but importing them and loading IDE
information still has a substantial cold cost. This change amortizes that cost;
it does not fix a missing or mismatched compiled dependency cache.

Windows sessions assign the server to a kill-on-close Job Object before sending
work, so its workers are terminated even if the parent crashes. POSIX sessions
use isolated process groups. Cleanup also drains output and joins reader threads.
The Job Object behavior follows [Microsoft's process-job documentation](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects).

## Validation on this machine

The Lean/Mathlib 4.20 smoke run in [lean-session-smoke.json](lean-session-smoke.json)
used one server start. Initialization took **246.10 seconds**; the five following
checks took **0.23–0.51 seconds** each. They included successful and failing proofs,
a rejected reference to a preceding document's private declaration, and `#eval`
output delivered as an informational diagnostic. These are small smoke cases,
not corpus-wide throughput measurements. Native 4.18/4.24 validation remains pending.

Reproduce with the existing portable runtime:

```powershell
.venv/Scripts/python.exe -X utf8 scripts/check_lean_session.py --workspace .external-tools/mathlib-v4.20.0 --lean-bin .external-tools/lean-runtime/lean-4.20.0-windows/bin
.venv/Scripts/python.exe -X utf8 -m unittest discover -s tests -p test_lean_session.py -v
```

The subprocess tests exercise delayed/stale diagnostics, Unicode edits, reuse,
timeout and crash recovery, run cleanup after a callback exception, and Windows
descendant termination while a child holds an inherited output pipe open.
