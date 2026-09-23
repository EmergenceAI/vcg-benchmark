"""Summarize replay availability without treating unavailable cases as failures."""
import argparse
from collections import Counter
import json
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    args=parser.parse_args()
    summary={}
    for file in sorted(args.run.glob("*/results.jsonl")):
        rows=[json.loads(line) for line in file.read_text(encoding="utf-8").splitlines() if line.strip()]
        details=[r["metrics"].get("metric_details",{}) for r in rows]
        reasons=Counter(d.get("positive_test_recall",{}).get("reason", "missing_detail") for r,d in zip(rows,details) if r["metrics"].get("behavioral_balanced_accuracy") is None)
        values=[r["metrics"]["behavioral_balanced_accuracy"] for r in rows if r["metrics"].get("behavioral_balanced_accuracy") is not None]
        recall=[r["metrics"]["required_input_recall"] for r in rows if r["metrics"].get("required_input_recall") is not None]
        summary[file.parent.name]={"rows":len(rows),"generated":sum(bool(r.get("prediction")) for r in rows),
            "behavior_available":len(values),"behavior_unavailable_reasons":dict(reasons),
            "all_tests_pass":sum(r["metrics"].get("verina_pass_at_1")==1 for r in rows),
            "mean_balanced_accuracy_among_available":sum(values)/len(values) if values else None,
            "required_input_recall_available":len(recall),"mean_required_input_recall_among_available":sum(recall)/len(recall) if recall else None,
            "reference_input_eligibility":dict(Counter(d.get("required_input_recall",{}).get("raw",{}).get("reference_input_eligibility",{}).get("status","not_reached") for d in details)),
            "pilot_rows":sum(r.get("replay",{}).get("phase")=="pilot" for r in rows)}
    (args.run / "coverage_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    text=["# Revised evaluator results", "", "Unavailable cases are not counted as semantic failures. Means use only available cases and are not directly comparable when coverage differs. Behavioral execution and required-input recall were replayed; typecheck, BEq and GTED values in the dashboard are retained historical metrics.", "", "| Agent | Rows | Generated | Behavior available | All tests pass | Input recall available |", "|---|---:|---:|---:|---:|---:|"]
    for agent,s in summary.items():
        text.append(f'| {agent} | {s["rows"]} | {s["generated"]} | {s["behavior_available"]} | {s["all_tests_pass"]} | {s["required_input_recall_available"]} |')
    (args.run / "SUMMARY.md").write_text("\n".join(text)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2))

if __name__=="__main__": main()
