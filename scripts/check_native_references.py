"""Check full exported and upstream contracts in an isolated pinned project."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import subprocess

from vcg_benchmark.lean_session import LeanSession
from audit_lean_specgen_core import ROOT, DEFAULT_OUT, normalized, section, sha, uncomment


def split_export(reference):
    """Decode the export's blank-separated auxiliary/pre/post representation.

    Only blank boundaries before unindented text split blocks. Preserve every
    block and check the precondition against the independently audited source.
    """
    chunks = re.split(r"\n[ \t]*\n(?=\S)", reference.strip())
    def declaration(chunk):
        chunk = re.sub(r"^\s*@\[[^\]]*\]\s*", "", uncomment(chunk).strip())
        return bool(re.match(r"(?:noncomputable\s+)?(?:def|abbrev|structure|inductive|import|open|attribute|set_option)\b", chunk))
    pre_aux = []
    while chunks and declaration(chunks[0]):
        pre_aux.append(chunks.pop(0))
    if len(chunks) < 2:
        raise ValueError("Cannot identify both exported precondition and postcondition")
    pre = chunks.pop(0)
    post_aux = []
    while len(chunks) > 1 and declaration(chunks[0]):
        post_aux.append(chunks.pop(0))
    parts = ["\n\n".join(pre_aux), pre, "\n\n".join(post_aux), "\n\n".join(chunks)]
    if normalized("\n\n".join(p for p in parts if p)) != normalized(reference):
        raise ValueError("Export reconstruction lost text")
    return parts


def declaration_header(source, name):
    end_aux = re.search(r"--\s*!benchmark @end " + name + r"_aux\b[^\n]*\n", source)
    start_body = re.search(r"--\s*!benchmark @start " + name + r"\b", source)
    if not end_aux or not start_body:
        raise ValueError(f"Missing {name} declaration markers")
    return source[end_aux.end():start_body.start()].strip()


def artifacts(row):
    source = (ROOT / row["source_file"]).read_text(encoding="utf-8")
    if row["source_dataset"] == "amitayusht/clever":
        marker = re.search(r"(?m)^--+\s*start_def problem_spec[^\n]*\n", source)
        header = source[:marker.start()]
        imports = list(dict.fromkeys(re.findall(r"(?m)^import[^\n]+", header)))
        header = "\n".join(imports) + "\nset_option autoImplicit false\n" + re.sub(r"(?m)^import[^\n]+\n?", "", header)
        native = re.split(r"(?m)^--+\s*end_def problem_spec\b", source[marker.end():], maxsplit=1)[0]
        return {"exported_contract": header + row["reference"] + "\n",
                "upstream_contract": header + native + "\n"}
    context = "\n\n".join(section(source, name) for name in ("import", "task_aux", "solution_aux") if section(source, name))
    header = context + "\n\n"
    headers = [declaration_header(source, name) for name in ("precond", "postcond")]
    native = [section(source, name) for name in ("precond_aux", "precond", "postcond_aux", "postcond")]
    exported = split_export(row["reference"])
    # Unchanged native precondition must occupy exactly the recovered pre block.
    # The four known changed preconditions were explicitly flagged in the audit.
    if row["source_precondition_body_present"] and normalized(exported[1]) != normalized(native[1]):
        if normalized(uncomment(exported[1])) != normalized(uncomment(native[1])):
            raise ValueError(f"Ambiguous export precondition boundary: row {row['audit_index']}")
    def render(parts):
        preaux, pre, postaux, post = parts
        local_header = header
        if parts is exported:
            exported_aux = normalized(uncomment(preaux + "\n\n" + postaux))
            # Some exports already include solution_aux helpers. Supply only
            # missing context; retain the exported copy byte-for-byte.
            blocks = re.split(r"\n[ \t]*\n(?=\S)", header.strip())
            local_header = "\n\n".join(block for block in blocks
                if not normalized(uncomment(block)) or normalized(uncomment(block)) not in exported_aux) + "\n\n"
        # Stored bodies strip the first line's source indentation, not the rest.
        assembled = local_header + preaux + "\n\n" + headers[0] + "\n  " + pre + "\n\n" + postaux + "\n\n" + headers[1] + "\n  " + post + "\n"
        # Exports sometimes repeat source imports after an `open` command.
        # Imports belong in the file header, not between declarations.
        imports = list(dict.fromkeys(re.findall(r"(?m)^import[^\n]+", assembled)))
        body = re.sub(r"(?m)^import[^\n]+\n?", "", assembled)
        return "\n".join(imports) + "\n\n" + body.lstrip()
    return {"exported_contract": render(exported), "upstream_contract": render(native)}


def main():
    assembler_fingerprint = sha(Path(__file__).read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser()
    parser.add_argument("source", choices=["verina", "clever"])
    parser.add_argument("--generate-only", action="store_true")
    parser.add_argument("--init-timeout", type=float, default=1800,
                        help="Seconds allowed for cold native imports (separate from row checks)")
    args = parser.parse_args()
    rows = [json.loads(line) for line in (DEFAULT_OUT / "rows.jsonl").read_text(encoding="utf-8").splitlines()]
    rows = [r for r in rows if r["source_dataset"].endswith("/" + args.source)]
    prepared = []
    for row in rows:
        for track, text in artifacts(row).items():
            path = DEFAULT_OUT / "native_sources" / track / f"row_{row['audit_index']:03d}.lean"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            prepared.append((row, track, path))
    print(f"Prepared {len(prepared)} full contracts", flush=True)
    if args.generate_only:
        return
    workspace = ROOT / ".external-tools/audit-native" / args.source
    environment = json.loads((workspace / "audit-environment.json").read_text())
    manifest = json.loads((workspace / "lake-manifest.json").read_text())
    if sha((workspace / "lake-manifest.json").read_text()) != environment["manifest_sha256"]:
        # The preparer hashes raw bytes; normalize neither content nor line endings.
        import hashlib
        if hashlib.sha256((workspace / "lake-manifest.json").read_bytes()).hexdigest() != environment["manifest_sha256"]:
            raise RuntimeError("Prepared environment manifest changed")
    environment["dependencies"] = {}
    for package in manifest["packages"]:
        actual = subprocess.check_output(["git", "-C", str(workspace / ".lake/packages" / package["name"]), "rev-parse", "HEAD"], text=True).strip()
        if actual != package["rev"]:
            raise RuntimeError(f"Dependency revision changed: {package['name']}")
        environment["dependencies"][package["name"]] = actual
    (DEFAULT_OUT / f"native_environment_{args.source}.json").write_text(json.dumps(environment, indent=2)+"\n", encoding="utf-8")
    version = environment["version"]
    binary = ROOT / f".external-tools/lean-runtime/lean-{version}-windows/bin"
    env = {"PATH": str(binary) + os.pathsep + os.environ.get("PATH", ""),
           "LEAN_PATH": os.pathsep.join(("\\\\?\\" if os.name == "nt" else "") + str(p) for p in [workspace / ".lake/build/lib/lean",
                *sorted((workspace / ".lake/packages").glob("*/.lake/build/lib/lean"))])}
    command = [str(binary / "lean.exe"), "-j2", "--server"]
    output = DEFAULT_OUT / f"native_results_{args.source}.jsonl"
    previous = [json.loads(line) for line in output.read_text(encoding="utf-8").splitlines()] if output.exists() else []
    cache = {(r["audit_index"], r["track"]): r for r in previous}
    fingerprint = sha(json.dumps(environment, sort_keys=True))
    def import_header(path):
        return "".join(line + "\n" for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("import "))
    prepared.sort(key=lambda item: ("import Mathlib\n" in import_header(item[2]), import_header(item[2]), item[0]["audit_index"], item[1]))
    header = ""
    print(f"Warming Lean {version} imports (budget {args.init_timeout:g}s)", flush=True)
    with LeanSession(workspace, command=command, env=env, header=header,
                     init_timeout_sec=args.init_timeout) as session, output.open("a", encoding="utf-8") as stream:
        print("Native imports ready", flush=True)
        for count, (row, track, path) in enumerate(prepared, 1):
            source = path.read_text(encoding="utf-8")
            record = {"audit_index": row["audit_index"], "track": track, "toolchain": version,
                      "artifact": str(path.relative_to(ROOT)).replace("\\", "/"),
                      "artifact_sha256": sha(source), "environment_sha256": fingerprint,
                      "source_file_sha256": row["source_file_sha256"], "reference_sha256": row["reference_sha256"],
                      "assembler_sha256": assembler_fingerprint,
                      "command": command, "scope": "full_contract_with_native_source_context; excludes_implementation_and_correctness_proof"}
            old = cache.get((row["audit_index"], track), {})
            if old.get("artifact_sha256") == record["artifact_sha256"] and old.get("environment_sha256") == fingerprint and old.get("status") in ("passed", "failed"):
                continue
            try:
                needed_header = import_header(path)
                if needed_header != session.header:
                    session.header = needed_header
                    print(f"Warming import group: {needed_header.strip() or '(Lean core)'}", flush=True)
                    session.check(needed_header, timeout_sec=args.init_timeout)
                checked = session.check(source, timeout_sec=60)
                record.update(status="passed" if checked.ok else "failed", diagnostics=checked.diagnostics, elapsed_sec=checked.elapsed_sec)
            except (TimeoutError, RuntimeError, OSError) as exc:
                record.update(status="unavailable", reason=str(exc))
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
            stream.flush()
            if count % 25 == 0:
                print(f"Native {args.source}: {count}/{len(prepared)}", flush=True)
    latest = {(r["audit_index"], r["track"]): r for r in map(json.loads, output.read_text(encoding="utf-8").splitlines())}
    print(Counter((r["track"], r["status"]) for r in latest.values()), flush=True)


if __name__ == "__main__":
    main()
