# Windows and kevserv Git workflow

Both development checkouts share `origin`:

```text
https://github.com/EmergenceAI/vcg-benchmark.git
```

The integration branch is `codex/reproducible-setup-and-sync`. Work on that branch
on both machines until it is reviewed and merged. Start each work session with:

```sh
git status --short
git pull --ff-only
```

Commit on the machine where you made the changes, then publish:

```sh
git add <specific-files>
git commit -m "Describe the change"
git push
```

On the other machine, `git pull --ff-only` receives those commits. This is an
explicit synchronization workflow: no background process commits, pushes, resets,
or overwrites uncommitted work. If branches diverge, inspect and merge/rebase
deliberately rather than force-pushing. Only one machine should edit the same
branch at a time. `pull.ff=only` is configured per checkout.

For another fresh checkout:

```sh
git clone --branch codex/reproducible-setup-and-sync https://github.com/EmergenceAI/vcg-benchmark.git
cd vcg-benchmark
git config pull.ff only
python3.13 scripts/bootstrap_external_tools.py --dev --verify
```

Git synchronizes code, manifests, tests, and documentation. `.venv`, `.runtime`,
`.external-tools`, `.eval-runs`, and credentials are intentionally excluded.
Recreate runtimes through bootstrap. Transfer evaluation artifacts separately,
verify their hashes, and use provenance-preserving metrics replay; never rewrite
generation fingerprints merely to make an old cache appear native to a new host.

The original Windows and server experiment snapshots are preserved separately
from the shared development checkout. Use the development checkout for future
code changes; retain the snapshots as evaluation provenance.

## Current checkout locations

- Windows: `C:\Users\sriji\OneDrive - The Ohio State University\Internship_Summer_2026\vcg-benchmark`
- kevserv: `/home/nair.203/research/vcg-benchmark`
- Preserved server experiment: `/home/nair.203/research/vcg-benchmark-migration-20260910`

The kevserv development checkout reuses the freshly bootstrapped environment
through local symlinks for `.venv`, `.runtime`, and `.external-tools` into
`/home/nair.203/research/vcg-setup-validation-20260910`. Keep that directory while
using these links. The editable `vcg-benchmark` installation points at the Git
checkout, so subsequent pulls change the imported code. This reuse is confined
to one Linux host; new machines run bootstrap to create their own installations.

Git push authentication was checked with `git push --dry-run` on kevserv.
