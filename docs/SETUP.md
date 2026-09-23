# Fresh-machine setup

Use a local disk or server filesystem with ample free space; avoid on-demand
cloud placeholders for runtime files. Install **Python 3.13+ and Git** first.
The setup script does not change system Python or the user's global Lean default.
Compiling optional LeanAide also needs the platform's C/C++ build toolchain.
See [validated platforms and results](SETUP_VALIDATION.md) for the checks run
against the fresh Linux setup and native Windows adapters.

From a clone:

```sh
python3.13 scripts/bootstrap_external_tools.py --dev --verify
```

Windows PowerShell:

```powershell
py -3.13 scripts/bootstrap_external_tools.py --dev --verify
```

The stages are:

1. Clone research tools and check out the exact commits in `external-tools.toml`.
   A dirty checkout at a different revision is never replaced automatically.
   Clones start without checking out default branches, avoiding filenames that
   newer upstream revisions may have introduced that Windows cannot represent.
2. Create `.venv` and install the project and upstream SpecGen dependencies.
   `constraints-tested.txt` records package versions exercised by the successful
   Linux evaluation. Platform-specific or development-only dependencies absent
   from that record are resolved normally; this is not a hash-locked wheelhouse.
   The default uses PyPI without inheriting extra package indexes. Pass
   `--respect-pip-config` only when you intentionally need your own index settings.
3. Download elan 4.2.4 for the native platform into `.runtime`, install
   `leanprover/lean4:v4.20.0`, and set it as the default **inside this private elan
   installation**. LeanInteract needs that private default outside project directories.
4. Check out the pinned Mathlib 4.20 commit and run `lake exe cache get` to download
   its dependencies and compiled artifacts. Source checkouts and binary caches
   remain untracked and are recreated on each host.
5. With `--verify`, run the positive, negative, and cross-document isolation
   checks in `scripts/check_lean_session.py`. Results go to
   `.runtime/lean-session-check.json`. API credentials are not needed for setup.

Allow several GB of free RAM for a full Mathlib import and substantial disk space
for toolchains and caches. An 8 GB Windows machine with about 1 GB free could not
complete the import without severe paging; run the full metrics on a larger host
when needed. Warm-up has a separate deadline from per-row checking.

## Optional and partial setup

```sh
python3.13 scripts/bootstrap_external_tools.py --tools-only
python3.13 scripts/bootstrap_external_tools.py --venv-only --dev
python3.13 scripts/bootstrap_external_tools.py --lean-only --verify
python3.13 scripts/bootstrap_external_tools.py --with-leanaide --verify
python3.13 scripts/bootstrap_external_tools.py --with-leanflow
```

LeanAide builds its pinned Lean 4.22 toolchain, submodules, cache,
`leanaide_process`, and `leanaidecore/LeanAideCore`. The latter is required by
runtime imports even when the executable has built successfully. The default
build concurrency is four threads and can be overridden with `LEAN_NUM_THREADS`.
LeanFlow is optional because its additional dependency/runtime requirements
are separate from the validated VERINA/CLEVER comparison. Dafny itself is also
optional and must be installed separately for Dafny evaluation.

The COPRA/ITP installs intentionally omit their full proof-search dependency
trees. The supported CLEVER SpecGen path uses the declared compatible packages;
this does not provision all COPRA theorem-proving features.

## Run and replay

After setup, use `.venv/bin/python` on Linux or `.venv/Scripts/python.exe` on
Windows. `vcg-bench` configures the private runtime in its own process without
requiring shell PATH edits. Explicit `ELAN_HOME` is respected. Python callers
can call `vcg_benchmark.runtime.configure_local_runtime()` themselves.

Run tests with UTF-8 enabled because upstream VERINA reads Unicode Lean files
using Python's default encoding:

```sh
.venv/bin/python -X utf8 -m unittest discover -s tests -v
```

On Windows use `.venv/Scripts/python.exe` instead. Native subprocess cleanup
tests need permission to terminate their own child processes; a restricted
execution sandbox may prevent this even when normal Windows execution works.

Provide `OPENAI_API_KEY` through the process environment for generation and
LLM-based metrics. Never put it in Git. Defaults for the comparison are OpenAI
Responses, `gpt-5.6`, and medium reasoning effort. Do not copy virtual environments,
Windows binaries, credentials, or machine-specific runtime paths between hosts.

```sh
.venv/bin/python scripts/run_random_specgen.py --out .eval-runs/new-run
.venv/bin/python scripts/run_remote_metrics.py \
  --generation-source .eval-runs/saved-generation-run \
  --out .eval-runs/new-evaluation-run
```

Copy the complete saved generation run separately before replay. The replay
validates sample/task hashes, preserves original generation identities and API
evidence, and never calls a generation agent. This explicitly handles Windows
paths in old identities rather than treating Linux paths as cache misses.
See [replay details](linux-generation-replay.md).

The September 2026 `finalize_remote_results`, `attach_leanaide_results`,
`package_remote_artifacts`, `remote_progress`, and migration/provisioning scripts
are retained as experiment utilities. They have dated run defaults and are not
the fresh-machine setup entry point. Use the commands above for new runs.
