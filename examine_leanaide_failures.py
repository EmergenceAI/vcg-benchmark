import json

FILE = ".eval-runs/lean-specgen-full-common-6073/leanaide/generations.jsonl"

with open(FILE, "r", encoding="utf-8") as f:
    for line in f:
        data = json.loads(line)
        if data.get("status") == "failure":
            print(f"Failure found for task_id: {data.get('task_id')}")
            print(json.dumps(data, indent=2))

        if data.get("leanaide_result") == "failure":
            print(f"Leanaide failure found for task_id: {data.get('task_id')}")
            print(json.dumps(data, indent=2))

        if data.get("result") is None:
            print(f"Result returned a false for task_id: {data.get('task_id')}")
            print(json.dumps(data, indent=2))
