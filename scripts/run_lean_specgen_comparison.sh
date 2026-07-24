#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_dir"

sample_count="${1:-20}"
sample_seed="${2:-20260723}"
run_name="${3:-lean-specgen-random-${sample_count}-seed-${sample_seed}-$(date +%Y%m%d-%H%M%S)}"
run_root=".eval-runs/${run_name}"
leanaide_run="${run_root}/leanaide"
claude_run="${run_root}/claude-vertex"
dashboard_dir="${run_root}/dashboard"
server_log="${run_root}/leanaide-server.log"
server_pid=""

mkdir -p "$run_root"

cleanup() {
  if [[ -n "$server_pid" ]] && kill -0 "$server_pid" 2>/dev/null; then
    kill -TERM "$server_pid" 2>/dev/null || true
    for _ in {1..10}; do
      if ! kill -0 "$server_pid" 2>/dev/null; then
        break
      fi
      sleep 0.2
    done
    if kill -0 "$server_pid" 2>/dev/null; then
      kill -KILL "$server_pid" 2>/dev/null || true
    fi
    wait "$server_pid" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

export PYTHONPATH="${PYTHONPATH:-src}"
export VCG_GTED_NUM_SERVERS="${VCG_GTED_NUM_SERVERS:-2}"
export VCG_LEAN_TYPECHECK_TIMEOUT_SEC="${VCG_LEAN_TYPECHECK_TIMEOUT_SEC:-60}"
export VCG_LEAN_BEQ_TIMEOUT_SEC="${VCG_LEAN_BEQ_TIMEOUT_SEC:-180}"
export VCG_LEAN_GTED_TIMEOUT_SEC="${VCG_LEAN_GTED_TIMEOUT_SEC:-300}"
export VCG_LEANSCORER_TOTAL_TIMEOUT_SEC="${VCG_LEANSCORER_TOTAL_TIMEOUT_SEC:-300}"
export LEANAIDE_URL="${LEANAIDE_URL:-http://127.0.0.1:7654}"
export LEANAIDE_API_TASK="${LEANAIDE_API_TASK:-translate_def}"
export LEANAIDE_HTTP_TIMEOUT_SEC="${LEANAIDE_HTTP_TIMEOUT_SEC:-900}"

if [[ -z "${GOOGLE_OAUTH_ACCESS_TOKEN:-}" ]]; then
  echo "Validating Google authentication..."
  if ! gcloud auth print-access-token >/dev/null; then
    echo >&2
    echo "Google authentication is unavailable. Run 'gcloud auth login' and retry." >&2
    exit 1
  fi
fi

# LeanAide caches model responses, including transport-error payloads. Preserve
# and remove only cache entries poisoned by a previous expired-auth run.
failed_cache_dir="${run_root}/quarantined-auth-failure-cache"
while IFS= read -r cached_response; do
  mkdir -p "$failed_cache_dir"
  mv "$cached_response" "$failed_cache_dir/"
done < <(
  rg -l -F "gcloud.auth.print-access-token" \
    .external-tools/LeanAide/.leanaide_cache/chat 2>/dev/null || true
)

require_predictions() {
  local agent_label="$1"
  local results_path="$2"
  local prediction_count
  prediction_count="$(
    jq -s '[.[] | select((.prediction // "") | length > 0)] | length' "$results_path"
  )"
  if [[ "$prediction_count" -eq 0 ]]; then
    echo "${agent_label} produced no predictions; stopping before reporting metrics." >&2
    echo "First error:" >&2
    jq -r 'select((.error // "") != "") | .error' "$results_path" | head -1 >&2
    exit 1
  fi
  echo "${agent_label}: ${prediction_count}/${sample_count} rows produced predictions."
}

print_unavailable_reasons() {
  local agent_label="$1"
  local results_path="$2"
  echo
  echo "${agent_label} unavailable-metric reasons:"
  jq -s -r '
    [
      .[]
      | (.metrics.metric_details // {})
      | to_entries[]
      | select(.value.available == false)
      | "\(.key): \(.value.reason)"
    ]
    | group_by(.)
    | if length == 0
      then "none"
      else .[] | "\(length)x \(.[0])"
      end
  ' "$results_path"
}

echo "Sample: ${sample_count} rows, seed ${sample_seed}"
echo "Output: ${run_root}"

.venv/bin/python -c '
import sys
from vcg_benchmark.datasets import load_tasks

count = int(sys.argv[1])
seed = int(sys.argv[2])
for index, task in enumerate(
    load_tasks(
        backend="lean",
        stage="specgen",
        sample_cases=count,
        random_seed=seed,
    ),
    1,
):
    print(f"{index:02d}\t{task.task_id}")
' "$sample_count" "$sample_seed" | tee "${run_root}/sample-task-ids.tsv"

echo
echo "Starting LeanAide server..."
.venv/bin/python scripts/leanaide_vertex_server.py \
  --leanaide-repo .external-tools/LeanAide \
  >"$server_log" 2>&1 &
server_pid="$!"

for _ in {1..180}; do
  if curl -fsS "$LEANAIDE_URL" >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$server_pid" 2>/dev/null; then
    echo "LeanAide server exited during startup. See ${server_log}" >&2
    exit 1
  fi
  sleep 1
done
if ! curl -fsS "$LEANAIDE_URL" >/dev/null 2>&1; then
  echo "LeanAide server did not become ready. See ${server_log}" >&2
  exit 1
fi

echo
echo "Evaluating LeanAide..."
.venv/bin/vcg-bench run \
  --backend lean \
  --stage specgen \
  --sample-cases "$sample_count" \
  --random-seed "$sample_seed" \
  --out-dir "$leanaide_run" \
  --agent-name leanaide \
  --agent-version vertex-translate-def-v1 \
  --agent-timeout-sec 900 \
  --timeout-sec 30 \
  --disable-leanscorer \
  --abort-on-auth-error \
  --typecheck-workers "${VCG_TYPECHECK_WORKERS:-4}" \
  --beq-workers "${VCG_BEQ_WORKERS:-1}" \
  --gted-batch-size "${VCG_GTED_BATCH_SIZE:-32}" \
  --agent .venv/bin/python scripts/leanaide_agent.py

require_predictions "LeanAide" "$leanaide_run/results.jsonl"

echo
echo "Evaluating prompted Claude Vertex..."
.venv/bin/vcg-bench run \
  --backend lean \
  --stage specgen \
  --sample-cases "$sample_count" \
  --random-seed "$sample_seed" \
  --out-dir "$claude_run" \
  --agent-name claude-vertex \
  --agent-version prompted-one-pass-v1 \
  --agent-timeout-sec 900 \
  --timeout-sec 30 \
  --disable-leanscorer \
  --abort-on-auth-error \
  --typecheck-workers "${VCG_TYPECHECK_WORKERS:-4}" \
  --beq-workers "${VCG_BEQ_WORKERS:-1}" \
  --gted-batch-size "${VCG_GTED_BATCH_SIZE:-32}" \
  --agent .venv/bin/python scripts/claude_vertex_lean_agent.py

require_predictions "Claude Vertex" "$claude_run/results.jsonl"
print_unavailable_reasons "LeanAide" "$leanaide_run/results.jsonl"
print_unavailable_reasons "Claude Vertex" "$claude_run/results.jsonl"

echo
echo "Comparison"
jq -s -r '
  ["Agent","Dataset","Rows","Typecheck","BEq+","GTED","LeanScorer",
   "TS","TO","SO","BF","Coverage","TC","SF"],
  (.[] | .groups[] | [
    .agent.name,
    .source_dataset,
    .count,
    (.metrics.typecheck_ok // "n/a"),
    (.metrics.beq // "n/a"),
    (.metrics.gted // "n/a"),
    (.metrics.leanscorer // "n/a"),
    (.metrics.signal_coverage_cell.counts.TS // "n/a"),
    (.metrics.signal_coverage_cell.counts.TO // "n/a"),
    (.metrics.signal_coverage_cell.counts.SO // "n/a"),
    (.metrics.signal_coverage_cell.counts.BF // "n/a"),
    (.metrics.signal_coverage_cell.coverage // "n/a"),
    (.metrics.signal_coverage_cell.tc // "n/a"),
    (.metrics.signal_coverage_cell.sf // "n/a")
  ]) | @tsv
' "$leanaide_run/summary.json" "$claude_run/summary.json" \
  | tee "${run_root}/comparison.tsv" \
  | column -t -s $'\t'

echo
echo "Generating dashboard..."
.venv/bin/vcg-bench dashboard \
  --results "$leanaide_run" "$claude_run" \
  --out-dir "$dashboard_dir" \
  --title "Lean SpecGen: LeanAide vs Prompted Claude Vertex — Random ${sample_count}"

echo
echo "Done."
echo "Table: ${run_root}/comparison.tsv"
echo "Dashboard: ${dashboard_dir}/index.html"

if [[ "${OPEN_DASHBOARD:-0}" == "1" ]]; then
  open "${dashboard_dir}/index.html"
fi
