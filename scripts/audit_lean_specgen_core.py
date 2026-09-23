"""Reproducible audit of the 350 exported CLEVER/VERINA SpecGen rows.

No generation or paid API calls. Compatibility compilation is explicitly not
native-version certification. Review notes are separate, human-readable inputs.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from vcg_benchmark.datasets import load_tasks
from vcg_benchmark.lean_session import LeanSessionPool
from vcg_benchmark.metrics.lean.projection import project_specgen_artifact, with_mathlib_context

SOURCES = {"amitayusht/clever", "sunblaze-ucb/verina"}
DEFAULT_OUT = ROOT / "docs/audits/lean-specgen-core-2026-09-08"


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def normalized(text):
    return " ".join(text.split())


def uncomment(text):
    text = re.sub(r"/\-.*?\-/", "", text, flags=re.S)
    return re.sub(r"--[^\n]*", "", text)


def section(text, name):
    match = re.search(r"--\s*!benchmark @start " + name + r"\b[^\n]*\n(.*?)--\s*!benchmark @end " + name + r"\b", text, re.S)
    return match.group(1).strip() if match else ""


def git_info(path):
    def call(*args):
        return subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True,
                              encoding="utf-8", timeout=30).stdout.strip()
    return {"head": call("rev-parse", "HEAD"), "tracked_changes": call("diff", "--name-only")}


def build_records(out):
    tasks = load_tasks(backend="lean", source_datasets=SOURCES)
    notes_path = out / "review_notes.json"
    notes = json.loads(notes_path.read_text(encoding="utf-8")) if notes_path.exists() else {}
    clever = ROOT / ".external-tools/clever/src/lean4"
    verina = ROOT / ".external-tools/verina"
    helpers = (clever / "Imports/AllImports.lean").read_text(encoding="utf-8")
    helper_names = set(re.findall(r"(?m)^(?:noncomputable\s+)?(?:def|inductive|theorem|lemma|abbrev)\s+([\w']+)", uncomment(helpers)))
    native_clever = {}
    clever_by_signature = defaultdict(list)
    for path in (clever / "human_eval").glob("*.lean"):
        text = path.read_text(encoding="utf-8")
        match = re.search(r"-- start_def problem_spec\s*\n(.*?)-- end_def problem_spec", text, re.S)
        if match:
            native_clever.setdefault(normalized(match.group(1)), []).append(path)
            sig = re.search(r'function_signature:\s*"([^"\n]+)"', text)
            if sig:
                clever_by_signature[normalized(sig.group(1))].append((path, match.group(1)))
    records = []
    for index, task in enumerate(tasks):
        public = task.agent_task.to_json()
        is_verina = task.source_dataset == "sunblaze-ucb/verina"
        if is_verina:
            source_file = verina / "datasets/verina" / task.source_id / "task.lean"
            source = source_file.read_text(encoding="utf-8") if source_file.exists() else ""
            blocks = {n: section(source, n) for n in ("task_aux", "precond_aux", "precond", "postcond_aux", "postcond")}
            reconstructed = "\n\n".join(blocks[n] for n in ("precond_aux", "precond", "postcond_aux", "postcond") if blocks[n])
            source_match = normalized(reconstructed) == normalized(task.reference)
            custom = sorted(set(re.findall(r"(?m)^(?:def|inductive|abbrev|structure)\s+([\w']+)", blocks["task_aux"])))
            context_note = "Typed signature supplied; task-specific prelude omitted." if blocks["task_aux"] else "Typed signature supplied; no task_aux block in inspected source."
            target = "precondition_and_postcondition"
            native_version = "4.18.0"
        else:
            matches = native_clever.get(normalized(task.reference), [])
            candidates = clever_by_signature.get(normalized(task.source_id), [])
            source_file = matches[0] if len(matches) == 1 else (candidates[0][0] if len(candidates)==1 else None)
            source = source_file.read_text(encoding="utf-8") if source_file else ""
            source_match = bool(matches)
            local_names = set(re.findall(r"\b(?:let|def|inductive|abbrev)\s+([\w']+)", uncomment(task.reference)))
            prefix = source.split("-- start_def problem_spec", 1)[0]
            file_helpers = set(re.findall(r"(?m)^(?:noncomputable\s+)?(?:def|inductive|theorem|lemma|abbrev)\s+([\w']+)", uncomment(prefix)))
            custom = sorted(name for name in (helper_names | file_helpers) - local_names if re.search(r"\b"+re.escape(name)+r"\b", uncomment(task.reference)))
            context_note = "Only source-language signature supplied; exact Lean binder types and Imports.AllImports are not public."
            target = "implementation_parameterized_predicate"
            native_version = "4.24.0"
        review = notes.get(str(index), {})
        payload_hash = sha(json.dumps(public, sort_keys=True))
        if review and (review.get("input_sha256") != sha(task.input) or review.get("reference_sha256") != sha(task.reference) or review.get("agent_payload_sha256") != payload_hash):
            raise ValueError(f"Review notes are stale for row {index}")
        projection = project_specgen_artifact(task, task.reference, role="reference")
        artifact_path = out / "compatibility_sources" / f"row_{index:03d}.lean"
        artifact_path.parent.mkdir(parents=True, exist_ok=True)
        if projection.available:
            artifact_path.write_text(with_mathlib_context(projection.source), encoding="utf-8")
        records.append({
            "audit_index": index, "task_id": task.task_id, "source_dataset": task.source_dataset,
            "source_id": task.source_id, "task_family_id": task.task_family_id,
            "input_sha256": sha(task.input), "reference_sha256": sha(task.reference),
            "agent_payload_sha256": payload_hash,
            "agent_task": public, "reference": task.reference,
            "target_kind": target, "intent_review": review.get("intent", "not_reviewed"),
            "review_notes": review.get("notes", []),
            "reference_alignment": "concern" if review.get("reference_concern") else "not_certified",
            "license": task.license,
            "custom_helpers_not_in_agent_context": custom,
            "context_status": "missing_source_helpers" if custom else ("lean_signature_convention_not_supplied" if not is_verina else "no_missing_task_aux_detected"),
            "context_note": context_note,
            "source_file": str(source_file.relative_to(ROOT)).replace("\\", "/") if source_file else None,
            "source_file_sha256": sha(source) if source else None,
            "source_spec_text_matches_export": source_match,
            "source_postcondition_body_present": normalized(uncomment(blocks["postcond"])) in normalized(uncomment(task.reference)) if is_verina and blocks["postcond"] else None,
            "source_precondition_body_present": normalized(uncomment(blocks["precond"])) in normalized(uncomment(task.reference)) if is_verina and blocks["precond"] else None,
            "native_toolchain_required": native_version,
            "native_compilation": {"status": "unavailable", "reason": "No validated native reference check has been recorded for this row."},
            "compatibility_artifact": str(artifact_path.relative_to(ROOT)).replace("\\", "/") if projection.available else None,
            "compatibility_projection": projection.strategy if projection.available else projection.reason,
            "review_method": "single_assistant_static_screen; not independent human adjudication",
            "release_eligibility": "hold_pending_native_validation_and_adjudication",
        })
    return records


def duplicates(records):
    groups = []
    for field in ("input", "source_id", "reference"):
        buckets = defaultdict(list)
        for row in records:
            value = row["agent_task"]["input"] if field == "input" else row[field]
            buckets[normalized(value)].append(row["audit_index"])
        groups.extend({"kind": "exact_"+field, "rows": indices} for indices in buckets.values() if len(indices)>1)
    # Lexical candidates only; not semantic duplicate verdicts.
    token_sets = []
    for row in records:
        words = re.findall(r"[a-z0-9]+", row["agent_task"]["input"].lower())
        token_sets.append(set(zip(words, words[1:], words[2:])))
    near = []
    for i, left in enumerate(token_sets):
        for j in range(i+1,len(records)):
            right=token_sets[j]; score=len(left & right)/max(1,len(left | right))
            if score>=0.35:
                near.append({"rows":[i,j],"trigram_jaccard":round(score,4),"status":"candidate_requires_review"})
    # Read the actual adapter declaration rather than assuming its examples are stable.
    adapter = ROOT / "scripts/verina_vertex_specgen_agent.py"
    tree = ast.parse(adapter.read_text(encoding="utf-8"))
    demo_ids = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "FEWSHOT_IDS" for t in node.targets):
            demo_ids = ast.literal_eval(node.value)
    if demo_ids is None:
        raise ValueError("Cannot locate the VERINA adapter FEWSHOT_IDS declaration")
    demos = [{"method":"VERINA upstream", "source_id": sid,
              "rows":[r["audit_index"] for r in records if r["source_id"]==sid],
              "policy":"exclude from scored tasks for this adapter"}
             for sid in demo_ids]
    prompt = ROOT / ".external-tools/clever-prover/src/clever_prover/prompts/baselines/examples/FewShotSpecGeneration.md"
    text = prompt.read_text(encoding="utf-8")
    demos.append({"method":"CLEVER upstream", "prompt_sha256":sha(text),
                  "example_names":re.findall(r"(?m)^def (\w+)\(",text),
                  "exact_input_matches":[r["audit_index"] for r in records if normalized(r["agent_task"]["input"]) in normalized(text)],
                  "policy":"exact match scan only; related task families reviewed separately"})
    return {"exact_groups":groups,"lexical_candidates":near,"demonstrations":demos}


def write_row_review(records, out, duplicate_data):
    families = json.loads((out / "family_review.json").read_text(encoding="utf-8"))
    witness_path = out / "reference_counterexamples.lean"
    witness_result = json.loads((out / "counterexample_results.json").read_text(encoding="utf-8"))
    witnesses_valid = witness_result.get("returncode") == 0 and witness_result.get("source_sha256") == hashlib.sha256(witness_path.read_bytes()).hexdigest()
    witness_text = witness_path.read_text(encoding="utf-8")
    lines = ["# Review of all 350 core rows", "",
             "Zero-based audit indices refer to this frozen snapshot, not upstream numbering. "
             "All findings are a single-assistant static screen. A clean screen is not certification. "
             "The JSONL contains the complete public payload, private reference, hashes and source paths. "
             "Do not pass these evaluator audit artifacts to an agent.", "",
             "Every row is on hold pending independent adjudication and resolution of failed or missing compilation checks. "
             "Compatibility compilation is only of the harness projection in Lean 4.20.0; "
             "it does not certify the native reference or the full VERINA pre/post pair.", ""]
    for row in records:
        i = row["audit_index"]
        related = [f["family"] for f in families if i in f["rows"]]
        exact = [g for g in duplicate_data["exact_groups"] if i in g["rows"]]
        demos = [d["method"] for d in duplicate_data["demonstrations"] if i in d.get("rows", [])]
        row["reviewed_families"] = related
        row["duplicate_groups"] = exact
        row["used_as_demonstration_by"] = demos
        row["confirmed_counterexample"] = bool(witnesses_valid and i in (0, 7, 12, 44, 71)
                                                and row["reference"].strip() in witness_text)
        lines += [f"## Row {i:03d}: {row['source_id']}", "",
                  f"- Task ID: `{row['task_id']}`.",
                  f"- Recoverability: `{row['intent_review']}`.",
                  f"- Context: `{row['context_status']}`. {row['context_note']}",
                  f"- Detected omitted helpers/types: {', '.join(row['custom_helpers_not_in_agent_context']) or 'none detected (not a complete dependency proof)' }.",
                  f"- Target: `{row['target_kind']}`; reference alignment: `{row['reference_alignment']}`.",
                  f"- Wrong-output acceptance proved under Lean 4.20: `{row['confirmed_counterexample']}` (false means no such proof recorded, not correctness).",
                  f"- Native exported full contract: `{row['native_compilation']['status']}`, requires {row['native_toolchain_required']}. Upstream full contract: `{row.get('upstream_native_compilation', {}).get('status', 'not_run')}`. Compatibility projection: `{row['compatibility_compilation']['status']}`.",
                  f"- Reviewed families: {', '.join(related) or 'none identified; residual similarity not ruled out'}.",
                  f"- Exact-text groups: {json.dumps(exact)}. Text equality alone does not establish task equivalence.",
                  f"- Adapter demonstrations: {', '.join(demos) or 'no exact known overlap identified'}.",
                  f"- Native source: `{row['source_file']}`; exported text matches: `{row['source_spec_text_matches_export']}`.", ""]
        lines.extend(row["review_notes"])
        lines.append("")
    (out / "rows.md").write_text("\n".join(lines), encoding="utf-8")


def write_source_differences(records, out):
    differences = []
    for row in records:
        if row["source_spec_text_matches_export"] or not row["source_file"]:
            continue
        source = (ROOT / row["source_file"]).read_text(encoding="utf-8")
        if row["source_dataset"] == "sunblaze-ucb/verina":
            native = "\n\n".join(section(source, name) for name in
                                  ("precond_aux", "precond", "postcond_aux", "postcond")
                                  if section(source, name))
        else:
            native = re.search(r"-- start_def problem_spec\s*\n(.*?)-- end_def problem_spec", source, re.S).group(1)
        differences.append({"audit_index": row["audit_index"],
                            "source_file": row["source_file"],
                            "status": "text_difference_not_automatically_semantic_drift",
                            "native_specification": native,
                            "diff": "\n".join(difflib.unified_diff(
                                row["reference"].splitlines(), native.splitlines(),
                                fromfile="exported_reference", tofile="pinned_native_source", lineterm=""))})
    (out / "source_differences.json").write_text(json.dumps(differences, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def attach_native_results(records, out):
    latest = {}
    for name in ("verina", "clever"):
        path = out / f"native_results_{name}.jsonl"
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                result = json.loads(line)
                latest[(result["audit_index"], result["track"])] = result
    for row in records:
        for track, field in (("exported_contract", "native_compilation"), ("upstream_contract", "upstream_native_compilation")):
            result = latest.get((row["audit_index"], track))
            if result is None:
                continue
            path = ROOT / result["artifact"]
            if (result["reference_sha256"] != row["reference_sha256"] or
                    result["source_file_sha256"] != row["source_file_sha256"] or
                    not path.exists() or sha(path.read_text(encoding="utf-8")) != result["artifact_sha256"]):
                row[field] = {"status": "stale_result_not_used"}
            else:
                source = uncomment(path.read_text(encoding="utf-8"))
                row[field] = {**result,
                    "local_axiom_declarations": re.findall(r"(?m)^\s*axiom\s+(\S+)", source),
                    "local_admission_tokens": re.findall(r"\b(?:sorry|admit)\b", source)}
        if row.get("native_compilation", {}).get("status") == "failed":
            row["release_eligibility"] = "hold_native_reference_rejected"
        elif all(row.get(field, {}).get("status") == "passed" for field in ("native_compilation", "upstream_native_compilation")):
            row["release_eligibility"] = "hold_pending_adjudication"


def write_compilation_report(records, out):
    lines = ["# Reference typechecking follow-up", "",
             "All 350 Mathlib 4.20 harness-projection checks completed: 290 passed, 60 failed, zero timeouts. "
             "Native results below check full exported contracts and, separately, pinned upstream contracts. "
             "For VERINA this includes both preconditions and postconditions, their auxiliaries and required source types. "
             "Implementations and correctness proofs are excluded.", "",
             "## Mathlib 4.20 compatibility projection", "",
             "| Source | Passed | Failed | Unresolved |", "|---|---:|---:|---:|"]
    for source in sorted(SOURCES):
        selected = [r for r in records if r["source_dataset"] == source]
        counts = Counter(r["compatibility_compilation"]["status"] for r in selected)
        lines.append(f"| {source} | {counts['passed']} | {counts['failed']} | {len(selected)-counts['passed']-counts['failed']} |")
    lines += ["", "These compatibility failures must not all be counted as defective references. "
              "The 16 CLEVER failures include 15 rows needing AllImports helpers and one needing the source-local "
              "`check_derivative` definition. VERINA's projection can mistake auxiliary definitions for the target "
              "predicate and does not certify the full pre/post pair. "
              "See [compatibility_failures.json](compatibility_failures.json) for diagnostics.", "",
              "## Pinned native full contracts", "",
              "| Source | Lean | Contract | Passed | Failed | Unresolved |", "|---|---|---|---:|---:|---:|"]
    unresolved = 0
    for source in sorted(SOURCES):
        selected = [r for r in records if r["source_dataset"] == source]
        for field, label in (("native_compilation", "exported"), ("upstream_native_compilation", "upstream")):
            counts = Counter(r.get(field, {}).get("status", "not_run") for r in selected)
            unknown = len(selected)-counts['passed']-counts['failed']
            unresolved += unknown
            lines.append(f"| {source} | {selected[0]['native_toolchain_required']} | {label} | {counts['passed']} | {counts['failed']} | {unknown} |")
    lines += ["", "Native typechecking is complete." if unresolved == 0 else "Native typechecking remains incomplete; unresolved entries have no pass/fail verdict.", "",
              "A pass establishes elaboration/typechecking in the recorded context, not correctness of the contract. "
              "Native context can contain helpers unavailable to agents; public-context eligibility remains a separate gate. "
              "Imports are moved to the file header and duplicate imports are removed when embedding exported auxiliary blocks; "
              "predicate bodies are preserved. The assembler checks that splitting the exported pre/aux/post representation loses no text.", "",
              "VERINA uses its declared source imports, without adding a blanket Mathlib import. "
              "Source helpers already present verbatim (ignoring comments/whitespace) in an export are supplied only once. "
              "Row 237's suspected Int/Option type error was disproved: native elaboration inserts `some` on the integer side "
              "of the equality. Its separate complexity-contract concern remains.", "",
              "CLEVER exports 104, 116, 143 and 146 are rejected in the pinned 4.24 environment because they use "
              "`List.indexOf`. Their pinned upstream counterparts use `List.idxOf` and pass. This is a version/export "
              "compatibility finding, not a claim that those exports fail in every Lean version. The references were not repaired.", "",
              "The native context for VERINA rows 228 and 248 includes eight upstream Float axioms each. "
              "These are preserved and are not validated by an elaboration pass. Row results list local axiom declarations "
              "and admission tokens separately from diagnostics; this lexical inventory does not audit transitive library axioms.", "",
              "## Native failures", ""]
    failures = 0
    for row in records:
        for field, track in (("native_compilation", "exported_contract"), ("upstream_native_compilation", "upstream_contract")):
            result = row.get(field, {})
            if result.get("status") != "failed":
                continue
            failures += 1
            i = row["audit_index"]
            lines += [f"### Row {i:03d}: {row['source_id']} ({track})", "",
                      f"[Checked artifact](native_sources/{track}/row_{i:03d}.lean)", ""]
            messages = [d.get("message", "") for d in result.get("diagnostics", []) if d.get("severity") == 1]
            lines += ["```text", "\n\n".join(messages), "```", ""]
    if not failures:
        lines += ["No native failures recorded yet; consult the unresolved counts above.", ""]
    lines += ["## Reproduce", "", "```powershell",
              ".venv/Scripts/python.exe -X utf8 scripts/prepare_native_audit.py verina",
              ".venv/Scripts/python.exe -X utf8 scripts/prepare_native_audit.py clever",
              ".venv/Scripts/python.exe -X utf8 scripts/check_native_references.py verina",
              ".venv/Scripts/python.exe -X utf8 scripts/check_native_references.py clever",
              ".venv/Scripts/python.exe -X utf8 scripts/audit_lean_specgen_core.py", "```", "",
              "Provisioning needs network access and disk space. It creates isolated projects under `.external-tools/audit-native`; "
              "upstream checkouts remain the audit inputs. `native_environment_*.json` records versions, lockfile hashes and verified "
              "dependency commits; `native_results_*.jsonl` records per-artifact hashes, commands, diagnostics and timings. "
              "Results are checkpointed and reused only when artifact and environment fingerprints match."]
    (out / "REFERENCE_TYPECHECKS.md").write_text("\n".join(lines)+"\n", encoding="utf-8")


def compatibility_environment():
    binary = ROOT / ".external-tools/lean-runtime/lean-4.20.0-windows/bin"
    workspace = ROOT / ".external-tools/mathlib-v4.20.0"
    env = dict(os.environ)
    env["PATH"] = str(binary)+os.pathsep+env.get("PATH", "")
    env["PYTHONUTF8"]="1"
    libraries = [workspace / ".lake/build/lib/lean", *sorted((workspace / ".lake/packages").glob("*/.lake/build/lib/lean"))]
    env["LEAN_PATH"] = os.pathsep.join(str(p) for p in libraries)
    return binary, workspace, env


def check_counterexamples(out):
    binary, workspace, env = compatibility_environment()
    path = out / "reference_counterexamples.lean"
    command = [str(binary / "lean.exe"), "--json", str(path)]
    started = time.monotonic()
    proc = subprocess.run(command, cwd=workspace, env=env, capture_output=True,
                          text=True, encoding="utf-8", timeout=180)
    result = {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr,
              "version": "4.20.0", "elapsed_seconds": time.monotonic() - started,
              "command": command, "lean_path": env["LEAN_PATH"],
              "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    (out / "counterexample_results.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    if proc.returncode:
        raise RuntimeError("Counterexamples did not compile; see counterexample_results.json")


def compile_compat(records, out, workers):
    binary, workspace, env = compatibility_environment()
    cache_path=out/"compatibility_results.jsonl"
    cache={}
    if cache_path.exists():
        cache={r["audit_index"]:r for r in map(json.loads,cache_path.read_text(encoding="utf-8").splitlines())}
    def check(row):
        path=ROOT/row["compatibility_artifact"] if row["compatibility_artifact"] else None
        digest=sha(path.read_text(encoding="utf-8")) if path else ""
        previous=cache.get(row["audit_index"])
        if previous and previous.get("artifact_sha256")==digest and previous.get("engine")=="persistent-lsp-v1" and previous.get("status") in ("passed", "failed"):
            return previous
        result={"audit_index":row["audit_index"],"artifact_sha256":digest,"toolchain":"4.20.0","engine":"persistent-lsp-v1",
                "scope":"harness_projected_artifact_only; VERINA projection does not certify full precondition/postcondition pair"}
        if path is None:
            return {**result,"status":"projection_unavailable"}
        try:
            session = sessions.get(workspace)
            checked = session.check(path.read_text(encoding="utf-8"), timeout_sec=60)
            return {**result,"status":"passed" if checked.ok else "failed","returncode":0 if checked.ok else 1,
                    "stdout":json.dumps(checked.diagnostics, ensure_ascii=False),"stderr":"", "command":session.command,
                    "elapsed_sec":checked.elapsed_sec}
        except TimeoutError:
            return {**result,"status":"timeout"}
        except (OSError, RuntimeError) as exc:
            return {**result,"status":"unavailable", "reason":str(exc)}
    with LeanSessionPool(command=[str(binary/"lean.exe"), "--server"], env=env) as sessions, ThreadPoolExecutor(max_workers=workers) as pool, cache_path.open("w",encoding="utf-8") as stream:
        futures=[pool.submit(check,r) for r in records]
        for count,future in enumerate(as_completed(futures),1):
            result=future.result();stream.write(json.dumps(result,ensure_ascii=False)+"\n");stream.flush()
            if count%25==0: print(f"Compatibility compilation {count}/350",flush=True)
    return {r["audit_index"]:r for r in map(json.loads,cache_path.read_text(encoding="utf-8").splitlines())}


def main():
    parser=argparse.ArgumentParser();parser.add_argument("--out",type=Path,default=DEFAULT_OUT)
    parser.add_argument("--compile-compat",action="store_true");parser.add_argument("--workers",type=int,default=1)
    parser.add_argument("--check-counterexamples", action="store_true")
    args=parser.parse_args();out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if args.check_counterexamples:
        check_counterexamples(out)
    records=build_records(out)
    if args.compile_compat:
        results=compile_compat(records,out,args.workers)
    else:
        path=out/"compatibility_results.jsonl"
        results={r["audit_index"]:r for r in map(json.loads,path.read_text(encoding="utf-8").splitlines())} if path.exists() else {}
    for row in records:
        result=results.get(row["audit_index"],{"status":"not_run"})
        artifact = ROOT / row["compatibility_artifact"] if row["compatibility_artifact"] else None
        if result.get("artifact_sha256") and artifact and result["artifact_sha256"] != sha(artifact.read_text(encoding="utf-8")):
            result = {"status": "stale_result_not_used"}
        row["compatibility_compilation"]={k:v for k,v in result.items() if k not in ("stdout","stderr","command")}
    duplicate_data = duplicates(records)
    attach_native_results(records, out)
    write_row_review(records, out, duplicate_data)
    write_compilation_report(records, out)
    write_source_differences(records, out)
    (out/"rows.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in records),encoding="utf-8")
    (out/"duplicates.json").write_text(json.dumps(duplicate_data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    summary={"rows":len(records),"corpus_sha256":sha((ROOT/"datasets/specgen_lean/train.csv").read_text(encoding="utf-8")),
             "by_source":{s:{field:dict(Counter(r[field] for r in records if r["source_dataset"]==s)) for field in ("intent_review","context_status","reference_alignment","source_spec_text_matches_export","source_postcondition_body_present","source_precondition_body_present") } for s in sorted(SOURCES)},
             "compatibility_compilation":dict(Counter(r["compatibility_compilation"]["status"] for r in records)),
             "native_compilation": {source: {track: dict(Counter(r.get(track, {}).get("status", "not_run") for r in records if r["source_dataset"] == source))
                 for track in ("native_compilation", "upstream_native_compilation")} for source in sorted(SOURCES)},
             "upstreams":{name:git_info(ROOT/".external-tools"/name) for name in ("clever","verina","clever-prover")}}
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2),flush=True)

if __name__=="__main__": main()
