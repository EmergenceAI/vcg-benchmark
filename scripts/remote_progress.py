from pathlib import Path
import json, collections
r=Path(__file__).resolve().parents[1]
out=r/".eval-runs/random10-linux-20260910"
print((out/"status.json").read_text())
for p in sorted(out.glob("*/results.jsonl")):
    rows=[json.loads(x) for x in p.read_text().splitlines()]
    print(p.parent.name, "rows",len(rows),"phase", rows[0]["agent"].get("metric_report_phase"))
    for name in ("typecheck_ok","beq","gted","leanscorer"):
        print(name, [d["metrics"].get(name) for d in rows])
    reasons=collections.Counter(detail.get("reason") for d in rows for detail in d["metrics"].get("metric_details",{}).values() if isinstance(detail,dict) and detail.get("available") is False)
    print("unavailable",dict(reasons))
