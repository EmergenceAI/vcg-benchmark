#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_dir"

sample_count="${1:-20}"
sample_seed="${2:-20260723}"
run_name="${3:-lean-specgen-random-${sample_count}-seed-${sample_seed}-$(date +%Y%m%d-%H%M%S)}"
source_dataset="${4:-}"
run_root=".eval-runs/${run_name}"
leanaide_run="${run_root}/leanaide"
claude_run="${run_root}/prompted-model"
dashboard_dir="${run_root}/dashboard"
server_log="${run_root}/leanaide-server.log"
server_pid=""
server_owned="0"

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
export VCG_GTED_INTERNAL_TIMEOUT_SEC="${VCG_GTED_INTERNAL_TIMEOUT_SEC:-3600}"
export VCG_LEAN_TYPECHECK_TIMEOUT_SEC="${VCG_LEAN_TYPECHECK_TIMEOUT_SEC:-1800}"
export VCG_LEAN_BEQ_TIMEOUT_SEC="${VCG_LEAN_BEQ_TIMEOUT_SEC:-3600}"
export VCG_LEAN_GTED_TIMEOUT_SEC="${VCG_LEAN_GTED_TIMEOUT_SEC:-7200}"
export LEANAIDE_URL="${LEANAIDE_URL:-http://127.0.0.1:7654}"
export LEANAIDE_API_TASK="${LEANAIDE_API_TASK:-translate_def}"
export LEANAIDE_HTTP_TIMEOUT_SEC="${LEANAIDE_HTTP_TIMEOUT_SEC:-3600}"
export LEANAIDE_STARTUP_TIMEOUT_SEC="${LEANAIDE_STARTUP_TIMEOUT_SEC:-1800}"
export VCG_LLM_PROVIDER="${VCG_LLM_PROVIDER:-openai}"
export OPENAI_MODEL="${OPENAI_MODEL:-gpt-5.6}"
# Override these when your Vertex contract or model pricing differs.
export VCG_VERTEX_INPUT_USD_PER_MILLION="${VCG_VERTEX_INPUT_USD_PER_MILLION:-3}"
export VCG_VERTEX_OUTPUT_USD_PER_MILLION="${VCG_VERTEX_OUTPUT_USD_PER_MILLION:-15}"

if [[ "$VCG_LLM_PROVIDER" == "openai" ]]; then
  if [[ -z "${OPENAI_API_KEY:-}" ]]; then
    echo "OPENAI_API_KEY is required when VCG_LLM_PROVIDER=openai." >&2
    exit 1
  fi
elif [[ -z "${GOOGLE_OAUTH_ACCESS_TOKEN:-}" ]]; then
  echo "Validating legacy Google authentication..."
  gcloud auth print-access-token >/dev/null || exit 1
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

echo "Sample: ${sample_count} rows, seed ${sample_seed}, source ${source_dataset:-all}"
echo "Output: ${run_root}"

if [[ "${LEAN_COMMON_METRICS_ONLY:-0}" == "1" ]]; then
  echo "Auditing all Lean SpecGen reference projections..."
  if [[ "${LEAN_PREFLIGHT_COMPILE:-0}" == "1" ]]; then
    .venv/bin/python scripts/preflight_lean_specgen.py \
      --out "${run_root}/reference-projection-audit.json" \
      --compile \
      --workers "${LEAN_PREFLIGHT_WORKERS:-4}"
  else
    .venv/bin/python scripts/preflight_lean_specgen.py \
      --out "${run_root}/reference-projection-audit.json"
  fi
fi

.venv/bin/python -c '
import sys
from vcg_benchmark.datasets import load_tasks

count = int(sys.argv[1])
seed = int(sys.argv[2])
source = sys.argv[3]
for index, task in enumerate(
    load_tasks(
        backend="lean",
        stage="specgen",
        sample_cases=count,
        random_seed=seed,
        source_datasets={source} if source else None,
    ),
    1,
):
    print(f"{index:02d}\t{task.task_id}")
' "$sample_count" "$sample_seed" "$source_dataset" | tee "${run_root}/sample-task-ids.tsv"

echo
server_http_code="$(curl -sS -o /dev/null -w '%{http_code}' "$LEANAIDE_URL" 2>/dev/null || true)"
if [[ "$server_http_code" == "200" ]]; then
  echo "Reusing persistent LeanAide server at ${LEANAIDE_URL}."
elif [[ "$server_http_code" == "503" ]]; then
  echo "Waiting for persistent LeanAide server already starting at ${LEANAIDE_URL}."
elif [[ "$server_http_code" == "000" || -z "$server_http_code" ]]; then
  echo "Starting run-owned LeanAide server..."
  .venv/bin/python scripts/leanaide_vertex_server.py \
    --leanaide-repo .external-tools/LeanAide \
    >"$server_log" 2>&1 &
  server_pid="$!"
  server_owned="1"
  echo "LeanAide server started with PID ${server_pid}."
else
  echo "LeanAide endpoint returned HTTP ${server_http_code}; inspect or stop the persistent server." >&2
  exit 1
fi

startup_deadline=$((SECONDS + LEANAIDE_STARTUP_TIMEOUT_SEC))
while (( SECONDS < startup_deadline )); do
  if curl -fsS "$LEANAIDE_URL" >/dev/null 2>&1; then
    break
  fi
  if [[ "$server_owned" == "1" ]] && ! kill -0 "$server_pid" 2>/dev/null; then
    echo "LeanAide server exited during startup. See ${server_log}" >&2
    exit 1
  fi
  sleep 1
done
if ! curl -fsS "$LEANAIDE_URL" >/dev/null 2>&1; then
  echo "LeanAide backend did not become ready within ${LEANAIDE_STARTUP_TIMEOUT_SEC}s." >&2
  echo "Recent server output:" >&2
  tail -20 "$server_log" >&2
  exit 1
fi
echo "LeanAide backend is ready."

run_agent() {
  local out_dir="$1"
  local agent_name="$2"
  local agent_version="$3"
  local agent_script="$4"
  local phase="$5"
  local run_args=(
    --backend lean \
    --stage specgen \
    --sample-cases "$sample_count" \
    --random-seed "$sample_seed" \
    --out-dir "$out_dir" \
    --agent-name "$agent_name" \
    --agent-version "$agent_version" \
    --agent-timeout-sec 3600 \
    --timeout-sec 3600 \
    --disable-leanscorer \
    --abort-on-auth-error \
    --generation-workers "${VCG_GENERATION_WORKERS:-6}" \
    --validation-workers "${VCG_VALIDATION_WORKERS:-4}" \
    --typecheck-workers "${VCG_TYPECHECK_WORKERS:-4}" \
    --beq-workers "${VCG_BEQ_WORKERS:-2}" \
    --gted-workers "${VCG_GTED_WORKERS:-2}" \
    --gted-batch-size "${VCG_GTED_BATCH_SIZE:-2}"
  )
  if [[ -n "$source_dataset" ]]; then
    run_args+=(--source-dataset "$source_dataset")
  fi
  if [[ "${LEAN_COMMON_METRICS_ONLY:-0}" == "1" ]]; then
    run_args+=(--metric-profile lean-specgen-common-v1)
  fi
  if [[ "${LEAN_ALLOW_PERMANENT_GENERATION_FAILURES:-0}" == "1" ]]; then
    run_args+=(--allow-permanent-generation-failures)
  fi
  if [[ "${LEAN_REFRESH_GENERATION_CACHE:-0}" == "1" && "$phase" == "--generation-only" ]]; then
    run_args+=(--refresh)
  fi
  .venv/bin/vcg-bench run \
    "${run_args[@]}" \
    "$phase" \
    --agent .venv/bin/python "$agent_script"
}

echo
echo "Generating and caching LeanAide answers..."
run_agent "$leanaide_run" leanaide configured-provider-translate-def-v2 \
  scripts/leanaide_agent.py --generation-only

echo
echo "Generating and caching prompted model answers..."
run_agent "$claude_run" prompted-model one-pass-v2 \
  scripts/claude_vertex_lean_agent.py --generation-only

echo
echo "Computing LeanAide metrics from cache..."
run_agent "$leanaide_run" leanaide configured-provider-translate-def-v2 \
  scripts/leanaide_agent.py --metrics-only

echo
echo "Computing prompted model metrics from cache..."
run_agent "$claude_run" prompted-model one-pass-v2 \
  scripts/claude_vertex_lean_agent.py --metrics-only

require_predictions "Prompted model" "$claude_run/results.jsonl"
print_unavailable_reasons "LeanAide" "$leanaide_run/results.jsonl"
print_unavailable_reasons "Prompted model" "$claude_run/results.jsonl"

echo
echo "Comparison"
if [[ "${LEAN_COMMON_METRICS_ONLY:-0}" == "1" ]]; then
  jq -s -r '
  ["Agent","Dataset","Rows","Typecheck","Exact match","Signature F1",
   "Logical atom F1","BEq+","GTED","TS","TO","SO","BF","Coverage","TC","SF"],
  (.[] | .groups[] | [
    .agent.name, .source_dataset, .count,
    (.metrics.typecheck_ok // "n/a"),
    (.metrics.normalized_exact_match // "n/a"),
    (.metrics.signature_f1 // "n/a"),
    (.metrics.logical_atom_f1 // "n/a"),
    (.metrics.beq // "n/a"), (.metrics.gted // "n/a"),
    (.metrics.signal_coverage_cell.counts.TS // "n/a"),
    (.metrics.signal_coverage_cell.counts.TO // "n/a"),
    (.metrics.signal_coverage_cell.counts.SO // "n/a"),
    (.metrics.signal_coverage_cell.counts.BF // "n/a"),
    (.metrics.signal_coverage_cell.coverage // "n/a"),
    (.metrics.signal_coverage_cell.tc // "n/a"),
    (.metrics.signal_coverage_cell.sf // "n/a")
  ]) | @tsv
' "$leanaide_run/summary.json" "$claude_run/summary.json"
else
  jq -s -r '
  ["Agent","Dataset","Rows","Typecheck","Exact match","Signature F1",
   "Logical atom F1","Positive recall","Negative rejection",
   "Balanced accuracy","Soundness","Completeness","VERINA pass@1",
   "BEq+","GTED","TS","TO","SO","BF","Coverage","TC","SF"],
  (.[] | .groups[] | [
    .agent.name,
    .source_dataset,
    .count,
    (.metrics.typecheck_ok // "n/a"),
    (.metrics.normalized_exact_match // "n/a"),
    (.metrics.signature_f1 // "n/a"),
    (.metrics.logical_atom_f1 // "n/a"),
    (.metrics.positive_test_recall // "n/a"),
    (.metrics.negative_test_rejection // "n/a"),
    (.metrics.behavioral_balanced_accuracy // "n/a"),
    ((.metrics.soundness_status // "n/a") | if type == "object" then tojson else . end),
    ((.metrics.completeness_status // "n/a") | if type == "object" then tojson else . end),
    (.metrics.verina_pass_at_1 // "n/a"),
    (.metrics.beq // "n/a"),
    (.metrics.gted // "n/a"),
    (.metrics.signal_coverage_cell.counts.TS // "n/a"),
    (.metrics.signal_coverage_cell.counts.TO // "n/a"),
    (.metrics.signal_coverage_cell.counts.SO // "n/a"),
    (.metrics.signal_coverage_cell.counts.BF // "n/a"),
    (.metrics.signal_coverage_cell.coverage // "n/a"),
    (.metrics.signal_coverage_cell.tc // "n/a"),
    (.metrics.signal_coverage_cell.sf // "n/a")
  ]) | @tsv
' "$leanaide_run/summary.json" "$claude_run/summary.json"
fi \
  | tee "${run_root}/comparison.tsv" \
  | column -t -s $'\t'

echo
echo "Generating dashboard..."
.venv/bin/vcg-bench dashboard \
  --results "$leanaide_run" "$claude_run" \
  --out-dir "$dashboard_dir" \
  --title "Lean SpecGen: LeanAide vs Prompted Model — Random ${sample_count}"

echo
echo "Done."
echo "Table: ${run_root}/comparison.tsv"
echo "Dashboard: ${dashboard_dir}/index.html"
echo "Open locally: open \"${dashboard_dir}/index.html\""
echo "Or serve the run: .venv/bin/python -m http.server 8000 --directory \"${run_root}\""
echo "Then visit: http://localhost:8000/dashboard/"

if [[ "${OPEN_DASHBOARD:-0}" == "1" ]]; then
  open "${dashboard_dir}/index.html"
fi
