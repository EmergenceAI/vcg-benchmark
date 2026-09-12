"""Validate provenance, paired coverage and dashboard policy of a finished replay."""
import argparse
import hashlib
import json
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("run",type=Path)
parser.add_argument("--source",type=Path,default=Path(".eval-runs/experiments-20260910-161031/verina"))
args=parser.parse_args()
manifest=json.loads((args.run / "manifest.json").read_text(encoding="utf-8"))
assert manifest["status"]=="complete"
assert manifest["preflight"]["compile_ok"] is True
assert all(c["passed"] for c in json.loads((args.run / "controls.json").read_text(encoding="utf-8")))
counts={};task_sets=[];behavior=0;recall=0
for file in sorted(args.run.glob("*/results.jsonl")):
    original={r["task_id"]:r for r in [json.loads(l) for l in (args.source / file.parent.name / "results.jsonl").read_text(encoding="utf-8").splitlines()]}
    rows=[json.loads(l) for l in file.read_text(encoding="utf-8").splitlines()]
    counts[file.parent.name]=len(rows)
    ids={r["task_id"] for r in rows};assert len(ids)==len(rows)==187
    task_sets.append(ids)
    assert sum(r["replay"]["phase"]=="pilot" for r in rows)==5
    for row in rows:
        old=original[row["task_id"]]
        assert row["prediction"]==old["prediction"] and row["reference"]==old["reference"]
        assert row["source_id"] not in {"verina_basic_15","verina_basic_44"}
        assert row["replay"]["prediction_sha256"]==hashlib.sha256(row["prediction"].encode()).hexdigest()
        metrics=row["metrics"];assert metrics["leanscorer"] is None
        assert metrics["metric_details"]["leanscorer"]["reason"]=="not_needed_for_this_experiment"
        if metrics.get("behavioral_balanced_accuracy") is not None:
            behavior+=1
            raw=metrics["metric_details"]["positive_test_recall"]["raw"]
            assert raw["execution_coverage"]==1
            assert len(raw["case_outcomes"])==raw["positive_count"]+raw["negative_count"]
        else:
            assert metrics.get("positive_test_recall") is None
            assert metrics.get("negative_test_rejection") is None
            assert metrics.get("verina_pass_at_1") is None
        recall+=metrics.get("required_input_recall") is not None
assert all(ids==task_sets[0] for ids in task_sets)
payload=json.loads((args.run / "dashboard/dashboard-data.json").read_text(encoding="utf-8"))
assert payload["row_count"]==935
assert "leanscorer" not in payload["table_columns"]
assert all(m["name"]!="leanscorer" for m in payload["metrics"])
report={"passed":True,"row_counts":counts,"paired_task_count":187,"behavior_available":behavior,"required_input_recall_available":recall,"source_predictions_and_references_unchanged":True,"leanscorer_excluded":True}
(args.run / "validation.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
print(json.dumps(report,indent=2))
