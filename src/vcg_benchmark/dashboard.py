"""Static dashboard generation for benchmark result JSONL files.

The dashboard is a self-contained HTML artifact: no web server and no external
JavaScript dependencies. Python prepares a compact payload, then an inline
template renders metric distributions in the browser.
"""

from __future__ import annotations

from collections import defaultdict
import html
import json
from pathlib import Path
from typing import Any, Iterable

from .metrics.catalog import CATALOG_BY_BACKEND, LEAN_PROOFGEN_CATALOG


METRIC_DIRECTIONS = {
    definition.name: definition.direction
    for definitions in CATALOG_BY_BACKEND.values()
    for definition in definitions
    if definition.direction
}
METRIC_DIRECTIONS.update(
    {
        definition.name: definition.direction
        for definition in LEAN_PROOFGEN_CATALOG
        if definition.direction
    }
)

METRIC_GROUPS = (
    {
        "id": "compiler",
        "title": "Compiler typecheck",
        "description": "Lean elaboration and type validity.",
        "metrics": {"typecheck_ok"},
    },
    {
        "id": "verina_tests",
        "title": "Behavioral tests (Verina examples · Lean Post2Exe)",
        "description": "Executable positive and negative postcondition examples.",
        "metrics": {
            "positive_test_recall",
            "negative_test_rejection",
            "behavioral_balanced_accuracy",
            "verina_pass_at_1",
            "soundness_status",
            "completeness_status",
        },
    },
    {
        "id": "required_inputs",
        "title": "Required-input tests",
        "description": "Finite precondition acceptance on bundled inputs.",
        "metrics": {"required_input_recall"},
    },
    {
        "id": "reference_similarity",
        "title": "Reference similarity",
        "description": "Text and logical-atom comparisons with the reference specification.",
        "metrics": {"normalized_exact_match", "signature_f1", "logical_atom_f1"},
    },
    {
        "id": "beq",
        "title": "BEq semantic equivalence",
        "description": "Equivalence check against the reference.",
        "metrics": {"beq"},
    },
    {
        "id": "gted",
        "title": "GTED structural distance",
        "description": "Tree-edit comparison with the reference.",
        "metrics": {"gted"},
    },
    {
        "id": "signal_coverage",
        "title": "Signal coverage",
        "description": "Coverage of benchmark specification signals.",
        "metrics": {"signal_coverage_cell"},
    },
    {
        "id": "runtime",
        "title": "Evaluation runtime",
        "description": "Time recorded by the evaluator.",
        "metrics": {"evaluation_time_sec"},
    },
)

_METRIC_GROUP_BY_NAME = {
    name: group for group in METRIC_GROUPS for name in group["metrics"]
}
_METRIC_GROUP_ORDER = {group["id"]: index for index, group in enumerate(METRIC_GROUPS)}


def _metric_group(name: str) -> dict[str, str]:
    group = _METRIC_GROUP_BY_NAME.get(name)
    if group is None:
        return {
            "id": "other",
            "title": "Other metrics",
            "description": "Metrics without a registered evaluation-method group.",
            "order": len(METRIC_GROUPS),
        }
    return {
        **{key: str(group[key]) for key in ("id", "title", "description")},
        "order": _METRIC_GROUP_ORDER[group["id"]],
    }


_KNOWN_AGENT_PRESENTATION = {
    "claude-vertex": (
        "Prompted",
        [
            "Single-pass prompted baseline through the configured model provider.",
            "No retrieval, tool loop, or verifier-guided refinement.",
            "Harness retries only transient transport/provider failures.",
            "Uses benchmark normalization before metric evaluation.",
        ],
    ),
    "leanaide": (
        "LeanAide",
        [
            "Calls LeanAide's translate_def endpoint.",
            "Applies endpoint-specific normalization and candidate recovery.",
            "Uses specialized Lean translation machinery for syntax/signature fidelity.",
            "Pipeline constraints can narrow generated outputs.",
        ],
    ),
    "verina-upstream-vertex": (
        "VERINA",
        [
            "Runs upstream VERINA DSPy SpecGen.",
            "Uses published demonstrations and structured pre/postcondition fields.",
            "Applies upstream cleaners plus a Lean renderer.",
            "Few-shot generation is verifier-independent.",
        ],
    ),
    "clever-upstream-on-verina": (
        "CLEVER",
        [
            "Runs upstream CLEVER SpecGeneratorTool.",
            "Uses published system and few-shot prompts.",
            "Adapts outputs to VERINA signatures with a signature adapter.",
            "Specification-focused examples; no verifier-guided repair loop.",
        ],
    ),
    "clever-upstream-vertex": (
        "CLEVER",
        [
            "Runs upstream CLEVER SpecGeneratorTool.",
            "Uses published system and few-shot prompts.",
            "Uses the benchmark task signature directly for CLEVER-source rows.",
            "Specification-focused examples; no verifier-guided repair loop.",
        ],
    ),
    "leanflow": (
        "LeanFlow",
        [
            "Runs LeanFlow's document formalization workflow.",
            "Builds source-linked formalization context before generation.",
            "Uses LeanFlow parsing and output extraction.",
            "Records metered provider usage when available.",
        ],
    ),
    "prompted_baseline": (
        "Prompted",
        [
            "Single-pass stage-aware Lean prompt.",
            "No retrieval, tool loop, or verifier-guided refinement.",
            "Harness retries only transient transport/provider failures.",
            "Uses benchmark normalization before metric evaluation.",
        ],
    ),
}

_KNOWN_AGENT_ALIASES = {
    "clever": "clever-upstream-on-verina",
    "clever-upstream": "clever-upstream-on-verina",
    "prompted-model": "prompted_baseline",
    "prompted-baseline": "prompted_baseline",
    "verina": "verina-upstream-vertex",
    "verina-upstream": "verina-upstream-vertex",
}


def _agent_presentation(name: str) -> tuple[str, list[str]]:
    """Return a compact plot label and evidence-safe architectural description."""
    normalized = name.strip().lower()
    presentation_key = _KNOWN_AGENT_ALIASES.get(normalized, normalized)
    if presentation_key in _KNOWN_AGENT_PRESENTATION:
        return _KNOWN_AGENT_PRESENTATION[presentation_key]
    words = [word for word in name.replace("_", "-").split("-") if word]
    abbreviation = "".join(word[0].upper() for word in words[:5]) or "Agent"
    return (
        abbreviation,
        [
            "Benchmark agent registered from result metadata.",
            "No architecture-specific description is registered in this dashboard build.",
            "Uses benchmark normalization before metric evaluation.",
        ],
    )


def _model_display_name(model: str) -> str:
    """Return a compact human label for the generation model."""
    raw = model.strip()
    if not raw:
        return ""
    normalized = raw.lower()
    known = {
        "gpt-5.6": "GPT-5.6",
        "gpt-5.6-sol": "GPT-5.6 Sol",
        "gpt-5.6-terra": "GPT-5.6 Terra",
        "gpt-5.6-luna": "GPT-5.6 Luna",
        "claude-fable": "Claude Fable",
        "claude-sonnet-4-5": "Claude Sonnet 4.5",
        "claude-sonnet-4-6": "Claude Sonnet 4.6",
    }
    if normalized in known:
        return known[normalized]
    if normalized.startswith("gpt-"):
        return "GPT-" + raw[4:].replace("-", " ").title()
    if normalized.startswith("claude-"):
        return "Claude " + raw[7:].replace("-", " ").title()
    return raw


def _agent_display_name(name: str) -> str:
    """Return a human-facing agent name without legacy transport tags."""
    cleaned = (
        name.strip()
        .replace("_vertex", "")
        .replace("-vertex", "")
        .replace("_", " ")
    )
    return cleaned or name


def _result_path(path: Path) -> Path:
    """Accept either a run directory or a direct `results.jsonl` path."""
    if path.is_dir():
        return path / "results.jsonl"
    return path


def load_result_rows(paths: Iterable[Path]) -> list[dict[str, Any]]:
    """Load benchmark result rows from result files or run directories."""
    rows: list[dict[str, Any]] = []
    for raw_path in paths:
        path = _result_path(raw_path)
        with path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    row = json.loads(line)
                    row["_result_file"] = str(path)
                    rows.append(row)
    return rows


def _metric_value(value: Any) -> float | str | None:
    """Convert result values into dashboard-plottable scalar values."""
    if value is None:
        return None
    if isinstance(value, bool):
        return 1.0 if value else 0.0
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        return value
    return None


def _metric_type(values: list[float | str]) -> str:
    """Infer a simple visualization type from observed metric values."""
    if values and all(isinstance(value, (int, float)) for value in values):
        distinct = set(values)
        if distinct <= {0.0, 1.0}:
            return "boolean"
        return "numeric"
    return "categorical"


def _backend_for_row(row: dict[str, Any]) -> str:
    """Infer backend for older result rows that predate the `backend` field."""
    backend = str(row.get("backend") or "").strip()
    if backend:
        return backend
    language = str(row.get("language") or "").strip().lower()
    if language in {"lean", "lean4"}:
        return "lean"
    metrics = row.get("metrics") or {}
    if "reference_format_ok" in metrics or "prediction_verify_ok" in metrics:
        return "dafny"
    if "reference_import_ok" in metrics or "prediction_uses_sorry_or_admit" in metrics:
        return "lean"
    return ""


def build_dashboard_payload(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Convert raw rows into a compact dashboard payload."""
    metric_values: dict[str, list[float | str]] = defaultdict(list)
    metric_series: dict[str, dict[str, list[float | str]]] = defaultdict(
        lambda: defaultdict(list)
    )
    metric_names_seen: set[str] = set()
    agent_names: set[str] = set()
    agent_runtime: dict[str, dict[str, Any]] = {}
    groups: dict[str, dict[str, Any]] = {}
    for row in rows:
        agent = row.get("agent") or {}
        backend = _backend_for_row(row)
        group_key = "|".join(
            [
                backend,
                str(agent.get("name", "")),
                str(agent.get("version", "")),
                str(row.get("source_dataset", "")),
            ]
        )
        group = groups.setdefault(
            group_key,
            {
                "key": group_key,
                "backend": backend,
                "agent": agent.get("name", ""),
                "version": agent.get("version", ""),
                "source_dataset": row.get("source_dataset", ""),
                "count": 0,
                "model": agent.get("model", ""),
                "metric_profile": agent.get("metric_profile", ""),
                "generation_success": 0,
                "generation_failures": 0,
                "generation_retries": 0,
                "input_tokens": 0,
                "output_tokens": 0,
                "provider_responses": 0,
                "beq_available": 0,
                "gted_available": 0,
                "invalid_references": 0,
                "_metric_values": defaultdict(list),
            },
        )
        group["count"] += 1
        status = str(agent.get("generation_status", "success" if not row.get("error") else ""))
        group["generation_success"] += status == "success"
        group["generation_failures"] += status == "permanent_failure"
        group["generation_retries"] += int(agent.get("generation_retry_count", 0) or 0)
        group["provider_responses"] += row.get("provider_response") is not None
        usage = agent.get("usage")
        if isinstance(usage, dict):
            group["input_tokens"] += int(usage.get("input_tokens", usage.get("prompt_tokens", 0)) or 0)
            group["output_tokens"] += int(usage.get("output_tokens", usage.get("completion_tokens", 0)) or 0)
        details = (row.get("metrics") or {}).get("metric_details")
        if isinstance(details, dict):
            invalid_reference = False
            for metric_name in ("beq", "gted"):
                detail = details.get(metric_name)
                if isinstance(detail, dict):
                    group[f"{metric_name}_available"] += bool(detail.get("available"))
                    invalid_reference = invalid_reference or str(detail.get("reason", "")).startswith(
                        "invalid_reference:"
                    )
            group["invalid_references"] += invalid_reference
        agent_name = str(agent.get("name", "") or "unnamed-agent")
        agent_names.add(agent_name)
        runtime = agent_runtime.setdefault(
            agent_name,
            {
                "model": str(agent.get("model", "") or ""),
                "generation_retries": 0,
            },
        )
        runtime["generation_retries"] += int(agent.get("generation_retry_count", 0) or 0)
        for name, raw_value in (row.get("metrics") or {}).items():
            if name == "leanscorer":
                continue
            # Nested dictionaries are diagnostic detail payloads; only scalar
            # top-level metrics are plotted.
            if isinstance(raw_value, dict):
                continue
            metric_names_seen.add(name)
            value = _metric_value(raw_value)
            if value is not None:
                metric_values[name].append(value)
                metric_series[name][agent_name].append(value)
                group["_metric_values"][name].append(value)
    metrics = [
        {
            "name": name,
            **_metric_group(name),
            "type": _metric_type(values) if values else "numeric",
            "direction": METRIC_DIRECTIONS.get(name, ""),
            "count": len(values),
            "values": values,
            "series": [
                {
                    "agent": agent_name,
                    "count": len(metric_series[name].get(agent_name, [])),
                    "values": metric_series[name].get(agent_name, []),
                }
                for agent_name in sorted(agent_names)
            ],
        }
        for name in sorted(metric_names_seen)
        for values in [metric_values.get(name, [])]
    ]
    table_columns = sorted(metric_names_seen)
    table_rows = []
    public_groups = []
    for group in sorted(groups.values(), key=lambda item: item["key"]):
        metric_summary: dict[str, Any] = {}
        for name in table_columns:
            values = group["_metric_values"].get(name, [])
            if not values:
                metric_summary[name] = None
            elif all(isinstance(value, (int, float)) for value in values):
                metric_summary[name] = round(
                    sum(float(value) for value in values) / len(values), 4
                )
            else:
                counts: dict[str, int] = {}
                for value in values:
                    key = str(value)
                    counts[key] = counts.get(key, 0) + 1
                metric_summary[name] = counts
        public_group = {key: value for key, value in group.items() if key != "_metric_values"}
        public_groups.append(public_group)
        table_rows.append({**public_group, "metrics": metric_summary})
    agents = []
    abbreviations: dict[str, int] = {}
    for name in sorted(agent_names):
        abbreviation, description = _agent_presentation(name)
        abbreviations[abbreviation] = abbreviations.get(abbreviation, 0) + 1
        suffix = abbreviations[abbreviation]
        if suffix > 1:
            abbreviation = f"{abbreviation}{suffix}"
        runtime = agent_runtime[name]
        model_label = _model_display_name(str(runtime["model"]))
        agents.append(
            {
                "name": name,
                "display_name": _agent_display_name(name),
                "abbreviation": abbreviation,
                "description": " ".join(description),
                "description_bullets": description,
                "model": runtime["model"],
                "model_label": model_label,
                "generation_retries": runtime["generation_retries"],
            }
        )
    return {
        "row_count": len(rows),
        "agents": agents,
        "groups": public_groups,
        "metrics": metrics,
        "table_columns": table_columns,
        "table_rows": table_rows,
    }


def _html_template(payload: dict[str, Any], title: str) -> str:
    """Return the older single-metric dashboard template."""
    data = json.dumps(payload, sort_keys=True).replace("</", "<\\/")
    escaped_title = html.escape(title)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escaped_title}</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f7f8fa;
      --panel: #ffffff;
      --ink: #18202f;
      --muted: #637083;
      --line: #d9dee7;
      --accent: #0f766e;
      --accent-soft: #ccfbf1;
      --warn: #b45309;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
    }}
    header {{
      padding: 28px 36px 18px;
      background: var(--panel);
      border-bottom: 1px solid var(--line);
    }}
    h1 {{
      margin: 0 0 8px;
      font-size: 28px;
      font-weight: 720;
      letter-spacing: 0;
    }}
    .meta {{
      color: var(--muted);
      font-size: 14px;
    }}
    main {{
      padding: 24px 36px 40px;
      display: grid;
      gap: 20px;
    }}
    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: end;
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 16px;
    }}
    label {{
      display: grid;
      gap: 6px;
      font-size: 12px;
      font-weight: 650;
      color: var(--muted);
      text-transform: uppercase;
    }}
    select, input {{
      min-width: 220px;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 9px 10px;
      background: white;
      color: var(--ink);
      font-size: 14px;
    }}
    .summary {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 12px;
    }}
    .summary div, .plot-panel, .groups {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
    }}
    .summary div {{
      padding: 14px 16px;
    }}
    .summary strong {{
      display: block;
      font-size: 24px;
    }}
    .summary span {{
      color: var(--muted);
      font-size: 13px;
    }}
    .plot-panel {{
      padding: 18px;
      min-height: 420px;
    }}
    .plot-title {{
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: baseline;
      margin-bottom: 12px;
    }}
    .plot-title h2 {{
      margin: 0;
      font-size: 18px;
      letter-spacing: 0;
    }}
    .plot-title span {{
      color: var(--muted);
      font-size: 13px;
    }}
    svg {{
      width: 100%;
      height: 390px;
      display: block;
    }}
    .axis, .grid {{
      stroke: var(--line);
      stroke-width: 1;
    }}
    .tick-label {{
      fill: var(--muted);
      font-size: 11px;
    }}
    .violin {{
      fill: var(--accent-soft);
      stroke: var(--accent);
      stroke-width: 1.4;
    }}
    .point {{
      fill: var(--accent);
      opacity: 0.42;
    }}
    .median {{
      stroke: var(--warn);
      stroke-width: 2;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }}
    th, td {{
      padding: 10px 12px;
      border-bottom: 1px solid var(--line);
      text-align: left;
    }}
    th {{
      color: var(--muted);
      font-size: 12px;
      text-transform: uppercase;
    }}
    .groups {{
      overflow: hidden;
    }}
    @media (max-width: 700px) {{
      header, main {{ padding-left: 18px; padding-right: 18px; }}
      select, input {{ min-width: 100%; }}
      .toolbar {{ display: grid; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>{escaped_title}</h1>
    <div class="meta">Static SpecGen benchmark dashboard</div>
  </header>
  <main>
    <section class="summary">
      <div><strong id="row-count">0</strong><span>result rows</span></div>
      <div><strong id="metric-count">0</strong><span>plottable metrics</span></div>
      <div><strong id="group-count">0</strong><span>agent/source groups</span></div>
    </section>
    <section class="toolbar">
      <label>Metric
        <select id="metric-select"></select>
      </label>
      <label>Metric type
        <select id="type-select">
          <option value="numeric">Numeric</option>
          <option value="boolean">Boolean</option>
          <option value="all">All plottable</option>
        </select>
      </label>
      <label>Search
        <input id="metric-search" placeholder="compile, f1, latency">
      </label>
    </section>
    <section class="plot-panel">
      <div class="plot-title">
        <h2 id="plot-heading">Metric distribution</h2>
        <span id="plot-subtitle"></span>
      </div>
      <svg id="plot" role="img" aria-label="Metric violin plot"></svg>
    </section>
    <section class="groups">
      <table>
        <thead><tr><th>Backend</th><th>Agent</th><th>Version</th><th>Source Dataset</th><th>Rows</th></tr></thead>
        <tbody id="groups-body"></tbody>
      </table>
    </section>
  </main>
  <script id="dashboard-data" type="application/json">{data}</script>
  <script>
    const payload = JSON.parse(document.getElementById('dashboard-data').textContent);
    const metricSelect = document.getElementById('metric-select');
    const typeSelect = document.getElementById('type-select');
    const searchInput = document.getElementById('metric-search');
    const svg = document.getElementById('plot');
    const heading = document.getElementById('plot-heading');
    const subtitle = document.getElementById('plot-subtitle');

    document.getElementById('row-count').textContent = payload.row_count;
    document.getElementById('metric-count').textContent = payload.metrics.filter(m => m.type !== 'categorical').length;
    document.getElementById('group-count').textContent = payload.groups.length;

    document.getElementById('groups-body').innerHTML = payload.groups.map(group => `
      <tr>
        <td>${{escapeHtml(group.backend)}}</td>
        <td>${{escapeHtml(group.agent || '-')}}</td>
        <td>${{escapeHtml(group.version || '-')}}</td>
        <td>${{escapeHtml(group.source_dataset || '-')}}</td>
        <td>${{group.count}}</td>
      </tr>
    `).join('');

    function escapeHtml(value) {{
      return String(value).replace(/[&<>"']/g, ch => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[ch]));
    }}

    function currentMetrics() {{
      const type = typeSelect.value;
      const search = searchInput.value.trim().toLowerCase();
      return payload.metrics
        .filter(metric => metric.type !== 'categorical')
        .filter(metric => type === 'all' || metric.type === type)
        .filter(metric => !search || metric.name.toLowerCase().includes(search));
    }}

    function refreshMetricOptions() {{
      const previous = metricSelect.value;
      const metrics = currentMetrics();
      metricSelect.innerHTML = metrics.map(metric =>
        `<option value="${{escapeHtml(metric.name)}}">${{escapeHtml(metric.name)}} (${{metric.count}})</option>`
      ).join('');
      if (metrics.some(metric => metric.name === previous)) {{
        metricSelect.value = previous;
      }}
      drawSelected();
    }}

    function quantile(values, q) {{
      if (!values.length) return null;
      const sorted = values.slice().sort((a, b) => a - b);
      const pos = (sorted.length - 1) * q;
      const base = Math.floor(pos);
      const rest = pos - base;
      return sorted[base + 1] === undefined ? sorted[base] : sorted[base] + rest * (sorted[base + 1] - sorted[base]);
    }}

    function density(values, ticks) {{
      if (!values.length) return ticks.map(x => [x, 0]);
      const min = Math.min(...values);
      const max = Math.max(...values);
      const spread = Math.max(max - min, 0.02);
      const bandwidth = spread / 8 || 0.08;
      return ticks.map(x => {{
        const sum = values.reduce((acc, value) => {{
          const z = (x - value) / bandwidth;
          return acc + Math.exp(-0.5 * z * z);
        }}, 0);
        return [x, sum / (values.length * bandwidth)];
      }});
    }}

    function drawSelected() {{
      const metric = payload.metrics.find(item => item.name === metricSelect.value) || currentMetrics()[0];
      if (!metric) {{
        svg.innerHTML = '';
        heading.textContent = 'No plottable metric';
        subtitle.textContent = '';
        return;
      }}
      metricSelect.value = metric.name;
      const values = metric.values.filter(value => typeof value === 'number');
      heading.textContent = metric.name;
      subtitle.textContent = `${{metric.type}}, n=${{values.length}}, mean=${{mean(values)}}`;
      drawViolin(values);
    }}

    function mean(values) {{
      if (!values.length) return '-';
      return (values.reduce((a, b) => a + b, 0) / values.length).toFixed(3);
    }}

    function drawViolin(values) {{
      const width = 920;
      const height = 390;
      const margin = {{top: 22, right: 36, bottom: 42, left: 58}};
      svg.setAttribute('viewBox', `0 0 ${{width}} ${{height}}`);
      if (!values.length) {{
        svg.innerHTML = '<text x="460" y="190" text-anchor="middle" class="tick-label">No numeric values</text>';
        return;
      }}
      let min = Math.min(...values);
      let max = Math.max(...values);
      if (min === max) {{
        min -= 0.5;
        max += 0.5;
      }}
      const padding = (max - min) * 0.08;
      min -= padding;
      max += padding;
      const plotTop = margin.top;
      const plotBottom = height - margin.bottom;
      const center = width / 2;
      const maxHalfWidth = Math.min(220, (width - margin.left - margin.right) / 3);
      const y = value => plotBottom - ((value - min) / (max - min)) * (plotBottom - plotTop);
      const ticks = Array.from({{length: 72}}, (_, i) => min + (i / 71) * (max - min));
      const densities = density(values, ticks);
      const maxDensity = Math.max(...densities.map(item => item[1])) || 1;
      const right = densities.map(([value, d]) => `${{center + d / maxDensity * maxHalfWidth}},${{y(value)}}`).join(' ');
      const left = densities.slice().reverse().map(([value, d]) => `${{center - d / maxDensity * maxHalfWidth}},${{y(value)}}`).join(' ');
      const q1 = quantile(values, 0.25);
      const med = quantile(values, 0.5);
      const q3 = quantile(values, 0.75);
      const axisTicks = Array.from({{length: 6}}, (_, i) => min + (i / 5) * (max - min));
      const jitterValues = values.slice(0, 600);
      const points = jitterValues.map((value, i) => {{
        const jitter = ((i * 47) % 101) / 100 - 0.5;
        return `<circle class="point" cx="${{center + jitter * maxHalfWidth * 1.65}}" cy="${{y(value)}}" r="2.2" />`;
      }}).join('');
      svg.innerHTML = `
        <line class="axis" x1="${{margin.left}}" y1="${{plotBottom}}" x2="${{width - margin.right}}" y2="${{plotBottom}}" />
        <line class="axis" x1="${{margin.left}}" y1="${{plotTop}}" x2="${{margin.left}}" y2="${{plotBottom}}" />
        ${{axisTicks.map(tick => `
          <line class="grid" x1="${{margin.left}}" y1="${{y(tick)}}" x2="${{width - margin.right}}" y2="${{y(tick)}}" />
          <text class="tick-label" x="${{margin.left - 8}}" y="${{y(tick) + 4}}" text-anchor="end">${{tick.toFixed(3)}}</text>
        `).join('')}}
        <polygon class="violin" points="${{right}} ${{left}}" />
        <line class="median" x1="${{center - maxHalfWidth * 0.82}}" y1="${{y(med)}}" x2="${{center + maxHalfWidth * 0.82}}" y2="${{y(med)}}" />
        <line class="axis" x1="${{center - maxHalfWidth * 0.45}}" y1="${{y(q1)}}" x2="${{center + maxHalfWidth * 0.45}}" y2="${{y(q1)}}" />
        <line class="axis" x1="${{center - maxHalfWidth * 0.45}}" y1="${{y(q3)}}" x2="${{center + maxHalfWidth * 0.45}}" y2="${{y(q3)}}" />
        ${{points}}
        <text class="tick-label" x="${{center}}" y="${{height - 12}}" text-anchor="middle">Violin density with sampled row points; orange line is median</text>
      `;
    }}

    typeSelect.addEventListener('change', refreshMetricOptions);
    searchInput.addEventListener('input', refreshMetricOptions);
    metricSelect.addEventListener('change', drawSelected);
    refreshMetricOptions();
  </script>
</body>
</html>
"""


def _html_grid_template(payload: dict[str, Any], title: str) -> str:
    """Return the current dashboard template with one card per metric."""
    data = json.dumps(payload, sort_keys=True).replace("</", "<\\/")
    escaped_title = html.escape(title)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escaped_title}</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f5f6f8;
      --panel: #ffffff;
      --ink: #1c2433;
      --muted: #667085;
      --line: #d9dee8;
      --accent: #2563eb;
      --accent-soft: #dbeafe;
      --accent-2: #7c3aed;
      --accent-soft-2: #ede9fe;
      --median: #b45309;
      --good: #0f766e;
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
    }}
    header {{
      position: sticky;
      top: 0;
      z-index: 10;
      background: rgba(255, 255, 255, 0.96);
      border-bottom: 1px solid var(--line);
      padding: 12px 22px;
      backdrop-filter: blur(10px);
    }}
    h1 {{
      margin: 0 0 4px;
      font-size: 21px;
      font-weight: 720;
      letter-spacing: 0;
    }}
    .meta {{
      color: var(--muted);
      font-size: 13px;
    }}
    main {{
      padding: 12px 22px 24px;
      display: grid;
      gap: 16px;
    }}
    .summary {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 10px;
    }}
    .summary div, .toolbar, .card, .groups, .agent-key {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
    }}
    .summary div {{
      padding: 12px 14px;
    }}
    .summary strong {{
      display: block;
      font-size: 22px;
      line-height: 1.1;
    }}
    .summary span {{
      color: var(--muted);
      font-size: 12px;
    }}
    .agent-key {{
      padding: 12px 14px;
    }}
    .agent-key h2 {{
      margin: 0 0 10px;
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
    }}
    .agent-key-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 16px 24px;
    }}
    .agent-key-item {{
      display: grid;
      grid-template-columns: 13px 1fr;
      gap: 8px;
      align-items: start;
    }}
    .agent-swatch {{
      width: 11px;
      height: 11px;
      border-radius: 3px;
      margin-top: 3px;
    }}
    .agent-key-title {{
      font-size: 12px;
      font-weight: 750;
      line-height: 1.25;
    }}
    .agent-key-title .model {{
      color: var(--muted);
      font-weight: 650;
    }}
    .agent-key-bullets {{
      color: var(--muted);
      font-size: 11px;
      line-height: 1.35;
      margin: 5px 0 0 0;
      padding-left: 13px;
    }}
    .agent-key-bullets li {{
      margin: 1px 0;
      padding-left: 1px;
    }}
    .toolbar {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: end;
      padding: 12px;
    }}
    label {{
      display: grid;
      gap: 5px;
      font-size: 11px;
      font-weight: 700;
      color: var(--muted);
      text-transform: uppercase;
    }}
    select, input {{
      min-width: 210px;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 8px 9px;
      font-size: 13px;
      color: var(--ink);
      background: white;
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(260px, 1fr));
      gap: 10px;
      align-items: stretch;
    }}
    .metric-group-heading {{
      grid-column: 1 / -1;
      display: flex;
      align-items: baseline;
      gap: 10px;
      padding: 14px 2px 2px;
      border-bottom: 1px solid var(--line);
    }}
    .metric-group-heading h2 {{
      margin: 0;
      font-size: 16px;
    }}
    .metric-group-heading p {{
      margin: 0;
      color: var(--muted);
      font-size: 12px;
    }}
    .metric-group-heading .group-count {{
      margin-left: auto;
      color: var(--muted);
      font-size: 11px;
      white-space: nowrap;
    }}
    .card {{
      min-height: 218px;
      padding: 10px;
      display: grid;
      grid-template-rows: auto 1fr auto;
      gap: 8px;
      overflow: hidden;
    }}
    .card h2 {{
      margin: 0;
      font-size: 14px;
      font-weight: 700;
      letter-spacing: 0;
      overflow-wrap: anywhere;
    }}
    .direction {{
      color: var(--good);
      font-size: 16px;
      font-weight: 800;
    }}
    .card .sub {{
      color: var(--muted);
      font-size: 11px;
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .card svg {{
      width: 100%;
      height: 152px;
      display: block;
    }}
    .axis, .grid-line {{
      stroke: var(--line);
      stroke-width: 1;
    }}
    .tick-label {{
      fill: var(--muted);
      font-size: 9px;
    }}
    .violin {{
      stroke-width: 1.2;
    }}
    .point {{
      opacity: 0.38;
    }}
    .median {{
      stroke: var(--median);
      stroke-width: 2;
    }}
    .empty {{
      color: var(--muted);
      background: var(--panel);
      border: 1px dashed var(--line);
      border-radius: 8px;
      padding: 28px;
      text-align: center;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
    }}
    th, td {{
      padding: 9px 11px;
      border-bottom: 1px solid var(--line);
      text-align: left;
    }}
    th {{
      color: var(--muted);
      font-size: 11px;
      text-transform: uppercase;
    }}
    .groups {{
      overflow: auto;
    }}
    .tabs {{
      display: flex;
      gap: 6px;
      border-bottom: 1px solid var(--line);
    }}
    .tab-button {{
      border: 1px solid var(--line);
      border-bottom: 0;
      border-radius: 7px 7px 0 0;
      padding: 9px 15px;
      background: #eef1f5;
      color: var(--muted);
      font-weight: 700;
      cursor: pointer;
    }}
    .tab-button.active {{
      background: var(--panel);
      color: var(--ink);
    }}
    .tab-panel[hidden] {{
      display: none;
    }}
    .comparison-table {{
      min-width: max-content;
    }}
    .comparison-table th {{
      position: sticky;
      top: 0;
      background: var(--panel);
      white-space: nowrap;
    }}
    .comparison-table td {{
      white-space: nowrap;
      font-variant-numeric: tabular-nums;
    }}
    .legend {{
      display: flex;
      flex-wrap: wrap;
      gap: 5px 10px;
      color: var(--muted);
      font-size: 10px;
    }}
    .legend-swatch {{
      content: "";
      display: inline-block;
      width: 8px;
      height: 8px;
      border-radius: 2px;
      margin-right: 4px;
    }}
    .percentage-grid {{
      min-height: 152px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(110px, 1fr));
      gap: 8px;
      align-items: stretch;
    }}
    .percentage {{
      display: grid;
      place-content: center;
      gap: 4px;
      text-align: center;
      border: 1px solid var(--line);
      border-radius: 7px;
    }}
    .percentage strong {{
      font-size: 30px;
      line-height: 1;
      font-variant-numeric: tabular-nums;
    }}
    .percentage span {{
      color: var(--muted);
      font-size: 10px;
    }}
    @media (max-width: 1100px) {{
      .grid {{ grid-template-columns: repeat(2, minmax(260px, 1fr)); }}
    }}
    @media (max-width: 720px) {{
      header, main {{ padding-left: 14px; padding-right: 14px; }}
      .grid {{ grid-template-columns: 1fr; }}
      .toolbar {{ display: grid; }}
      select, input {{ min-width: 100%; }}
    }}
  </style>
</head>
<body>
  <header>
    <h1>{escaped_title}</h1>
    <div class="meta">Paired agent distributions · one compact card per metric</div>
  </header>
  <main>
    <section class="summary">
      <div><strong id="row-count">0</strong><span>result rows</span></div>
      <div><strong id="metric-count">0</strong><span>visible metrics</span></div>
      <div><strong id="group-count">0</strong><span>agent/source groups</span></div>
      <div><strong id="shown-count">0</strong><span>rendered cards</span></div>
    </section>
    <section class="agent-key" aria-label="Agent legend">
      <h2>Agents</h2>
      <div id="agent-key-grid" class="agent-key-grid"></div>
    </section>
    <nav class="tabs" aria-label="Dashboard views">
      <button class="tab-button active" type="button" data-tab="charts-panel">Charts</button>
      <button class="tab-button" type="button" data-tab="table-panel">Comparison table</button>
    </nav>
    <div id="charts-panel" class="tab-panel">
    <section class="toolbar">
      <label>Metric type
        <select id="type-select">
          <option value="all">All plottable</option>
          <option value="numeric">Numeric</option>
          <option value="boolean">Boolean</option>
        </select>
      </label>
      <label>Search
        <input id="metric-search" placeholder="compile, f1, latency">
      </label>
      <label>Minimum rows
        <select id="min-count">
          <option value="0">All</option>
          <option value="1">1+</option>
          <option value="3">3+</option>
          <option value="10">10+</option>
          <option value="30">30+</option>
        </select>
      </label>
    </section>
    <section id="metrics-grid" class="grid" aria-label="Metric violin grid"></section>
    <section class="groups">
      <table>
        <thead><tr><th>Backend</th><th>Agent</th><th>Version</th><th>Source Dataset</th><th>Rows</th></tr></thead>
        <tbody id="groups-body"></tbody>
      </table>
    </section>
    </div>
    <div id="table-panel" class="tab-panel" hidden>
      <section class="groups">
        <table class="comparison-table">
          <thead id="comparison-head"></thead>
          <tbody id="comparison-body"></tbody>
        </table>
      </section>
    </div>
  </main>
  <script id="dashboard-data" type="application/json">{data}</script>
  <script>
    const payload = JSON.parse(document.getElementById('dashboard-data').textContent);
    const typeSelect = document.getElementById('type-select');
    const searchInput = document.getElementById('metric-search');
    const minCount = document.getElementById('min-count');
    const grid = document.getElementById('metrics-grid');
    const agentByName = new Map(payload.agents.map((agent, index) => [agent.name, {{...agent, index}}]));
    const colorWheel = [
      {{stroke: '#2563eb', fill: '#dbeafe'}},
      {{stroke: '#dc2626', fill: '#fee2e2'}},
      {{stroke: '#059669', fill: '#d1fae5'}},
      {{stroke: '#7c3aed', fill: '#ede9fe'}},
      {{stroke: '#d97706', fill: '#fef3c7'}},
      {{stroke: '#0891b2', fill: '#cffafe'}},
      {{stroke: '#db2777', fill: '#fce7f3'}},
      {{stroke: '#65a30d', fill: '#ecfccb'}},
    ];

    function agentInfo(name) {{
      return agentByName.get(name) || {{name, abbreviation: name, description: '', index: 0}};
    }}

    function agentColor(name) {{
      return colorWheel[agentInfo(name).index % colorWheel.length];
    }}

    document.getElementById('row-count').textContent = payload.row_count;
    document.getElementById('group-count').textContent = payload.groups.length;
    document.getElementById('agent-key-grid').innerHTML = payload.agents.map(agent => {{
      const color = agentColor(agent.name);
      const displayName = agent.display_name || agent.name;
      const modelName = agent.model_label || agent.model || '';
      const labelModel = modelName ? ` <span class="model">(${{escapeHtml(modelName)}})</span>` : '';
      const bullets = [
        modelName ? `Generation model: ${{modelName}}` : '',
        ...(agent.description_bullets || [agent.description]).filter(Boolean),
        `Observed generation retries: ${{agent.generation_retries}}`,
      ].filter(Boolean);
      return `<div class="agent-key-item">
        <span class="agent-swatch" style="background:${{color.stroke}}"></span>
        <div>
          <div class="agent-key-title">${{escapeHtml(agent.abbreviation)}} — ${{escapeHtml(displayName)}}${{labelModel}}</div>
          <ul class="agent-key-bullets">${{bullets.map(item => `<li>${{escapeHtml(item)}}</li>`).join('')}}</ul>
        </div>
      </div>`;
    }}).join('');

    document.getElementById('groups-body').innerHTML = payload.groups.map(group => `
      <tr>
        <td>${{escapeHtml(group.backend || '-')}}</td>
        <td>${{escapeHtml(group.agent || '-')}}</td>
        <td>${{escapeHtml(group.version || '-')}}</td>
        <td>${{escapeHtml(group.source_dataset || '-')}}</td>
        <td>${{group.count}}</td>
      </tr>
    `).join('');

    function escapeHtml(value) {{
      return String(value).replace(/[&<>"']/g, ch => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[ch]));
    }}

    function formatTableValue(value) {{
      if (value === null || value === undefined) return 'n/a';
      if (typeof value === 'number') return Number.isInteger(value) ? String(value) : value.toFixed(4);
      if (typeof value === 'object') {{
        return Object.entries(value).map(([name, count]) => `${{name}}=${{count}}`).join(', ');
      }}
      return String(value);
    }}

    const fixedColumns = [
      ['backend', 'Backend'],
      ['agent', 'Agent'],
      ['version', 'Version'],
      ['source_dataset', 'Source dataset'],
      ['count', 'Rows'],
      ['model', 'Model'],
      ['metric_profile', 'Profile'],
      ['generation_success', 'Generated'],
      ['generation_failures', 'Gen failures'],
      ['generation_retries', 'Retries'],
      ['input_tokens', 'Input tokens'],
      ['output_tokens', 'Output tokens'],
      ['beq_available', 'BEq available'],
      ['gted_available', 'GTED available'],
      ['invalid_references', 'Invalid refs'],
    ];
    document.getElementById('comparison-head').innerHTML = `<tr>${{
      fixedColumns.map(([, label]) => `<th>${{escapeHtml(label)}}</th>`).join('')
    }}${{
      payload.table_columns.map(name => `<th>${{escapeHtml(name)}}</th>`).join('')
    }}</tr>`;
    document.getElementById('comparison-body').innerHTML = payload.table_rows.map(row => `<tr>${{
      fixedColumns.map(([name]) => `<td>${{escapeHtml(formatTableValue(row[name]))}}</td>`).join('')
    }}${{
      payload.table_columns.map(name => `<td>${{escapeHtml(formatTableValue(row.metrics[name]))}}</td>`).join('')
    }}</tr>`).join('');

    document.querySelectorAll('.tab-button').forEach(button => {{
      button.addEventListener('click', () => {{
        document.querySelectorAll('.tab-button').forEach(item => item.classList.remove('active'));
        document.querySelectorAll('.tab-panel').forEach(panel => panel.hidden = true);
        button.classList.add('active');
        document.getElementById(button.dataset.tab).hidden = false;
      }});
    }});

    function plottableMetrics() {{
      const type = typeSelect.value;
      const search = searchInput.value.trim().toLowerCase();
      const minimum = Number(minCount.value);
      return payload.metrics
        .filter(metric => metric.type !== 'categorical')
        .filter(metric => type === 'all' || metric.type === type)
        .filter(metric => metric.count >= minimum)
        .filter(metric => !search || metric.name.toLowerCase().includes(search));
    }}

    function quantile(values, q) {{
      if (!values.length) return null;
      const sorted = values.slice().sort((a, b) => a - b);
      const pos = (sorted.length - 1) * q;
      const base = Math.floor(pos);
      const rest = pos - base;
      return sorted[base + 1] === undefined ? sorted[base] : sorted[base] + rest * (sorted[base + 1] - sorted[base]);
    }}

    function mean(values) {{
      if (!values.length) return '-';
      return (values.reduce((a, b) => a + b, 0) / values.length).toFixed(3);
    }}

    function percentageValue(values) {{
      if (!values.length) return '—';
      const rate = values.reduce((a, b) => a + b, 0) / values.length;
      return `${{(rate * 100).toFixed(1)}}%`;
    }}

    function drawPercentages(series) {{
      return `<div class="percentage-grid">${{series.map(item => {{
        const color = agentColor(item.agent);
        return `
        <div class="percentage" style="background:${{color.fill}};border-color:${{color.stroke}}">
          <strong>${{percentageValue(item.values)}}</strong>
          <span>${{escapeHtml(agentInfo(item.agent).abbreviation)}} · n=${{item.values.length}}</span>
        </div>`;
      }}).join('')}}</div>`;
    }}

    function directionArrow(metric) {{
      if (metric.type !== 'numeric') return '';
      if (metric.direction === 'higher') {{
        return '<span class="direction" title="Higher is better" aria-label="higher is better">↑</span>';
      }}
      if (metric.direction === 'lower') {{
        return '<span class="direction" title="Lower is better" aria-label="lower is better">↓</span>';
      }}
      return '';
    }}

    function density(values, ticks) {{
      if (!values.length) return ticks.map(x => [x, 0]);
      const min = Math.min(...values);
      const max = Math.max(...values);
      const spread = Math.max(max - min, 0.02);
      const bandwidth = spread / 8 || 0.08;
      return ticks.map(x => {{
        const sum = values.reduce((acc, value) => {{
          const z = (x - value) / bandwidth;
          return acc + Math.exp(-0.5 * z * z);
        }}, 0);
        return [x, sum / (values.length * bandwidth)];
      }});
    }}

    function drawViolinSvg(series) {{
      const width = 340;
      const height = 152;
      const margin = {{top: 8, right: 10, bottom: 26, left: 34}};
      const allValues = series.flatMap(item => item.values).filter(value => typeof value === 'number');
      if (!allValues.length) {{
        return `<svg viewBox="0 0 ${{width}} ${{height}}"><text x="150" y="95" text-anchor="middle" class="tick-label">No values</text></svg>`;
      }}
      let min = Math.min(...allValues);
      let max = Math.max(...allValues);
      if (min === max) {{
        min -= 0.5;
        max += 0.5;
      }}
      const padding = (max - min) * 0.08;
      min -= padding;
      max += padding;
      const plotTop = margin.top;
      const plotBottom = height - margin.bottom;
      const y = value => plotBottom - ((value - min) / (max - min)) * (plotBottom - plotTop);
      const ticks = Array.from({{length: 52}}, (_, i) => min + (i / 51) * (max - min));
      const axisTicks = Array.from({{length: 4}}, (_, i) => min + (i / 3) * (max - min));
      const slotWidth = (width - margin.left - margin.right) / Math.max(series.length, 1);
      const violins = series.map((item, seriesIndex) => {{
        const values = item.values.filter(value => typeof value === 'number');
        if (!values.length) return '';
        const center = margin.left + slotWidth * (seriesIndex + 0.5);
        const maxHalfWidth = Math.min(48, slotWidth * 0.34);
        const densities = density(values, ticks);
        const maxDensity = Math.max(...densities.map(point => point[1])) || 1;
        const right = densities.map(([value, d]) => `${{center + d / maxDensity * maxHalfWidth}},${{y(value)}}`).join(' ');
        const left = densities.slice().reverse().map(([value, d]) => `${{center - d / maxDensity * maxHalfWidth}},${{y(value)}}`).join(' ');
        const med = quantile(values, 0.5);
        const color = agentColor(item.agent);
        const points = values.slice(0, 40).map((value, i) => {{
          const jitter = ((i * 47) % 101) / 100 - 0.5;
          return `<circle class="point" style="fill:${{color.stroke}}" cx="${{center + jitter * maxHalfWidth * 1.6}}" cy="${{y(value)}}" r="1.4" />`;
        }}).join('');
        return `
          <polygon class="violin" style="fill:${{color.fill}};stroke:${{color.stroke}}" points="${{right}} ${{left}}" />
          <line class="median" x1="${{center - maxHalfWidth * 0.72}}" y1="${{y(med)}}" x2="${{center + maxHalfWidth * 0.72}}" y2="${{y(med)}}" />
          ${{points}}
          <text class="tick-label" x="${{center}}" y="${{height - 8}}" text-anchor="middle">${{escapeHtml(agentInfo(item.agent).abbreviation)}}</text>
        `;
      }}).join('');
      return `<svg viewBox="0 0 ${{width}} ${{height}}">
        <line class="axis" x1="${{margin.left}}" y1="${{plotBottom}}" x2="${{width - margin.right}}" y2="${{plotBottom}}" />
        <line class="axis" x1="${{margin.left}}" y1="${{plotTop}}" x2="${{margin.left}}" y2="${{plotBottom}}" />
        ${{axisTicks.map(tick => `
          <line class="grid-line" x1="${{margin.left}}" y1="${{y(tick)}}" x2="${{width - margin.right}}" y2="${{y(tick)}}" />
          <text class="tick-label" x="${{margin.left - 5}}" y="${{y(tick) + 3}}" text-anchor="end">${{tick.toFixed(2)}}</text>
        `).join('')}}
        ${{violins}}
      </svg>`;
    }}

    function renderGrid() {{
      const metrics = plottableMetrics();
      document.getElementById('metric-count').textContent = payload.metrics.filter(metric => metric.type !== 'categorical').length;
      document.getElementById('shown-count').textContent = metrics.length;
      if (!metrics.length) {{
        grid.innerHTML = '<div class="empty">No metrics match the current filters.</div>';
        return;
      }}
      const groups = new Map();
      for (const metric of metrics) {{
        const key = metric.id;
        if (!groups.has(key)) groups.set(key, {{group: metric, metrics: []}});
        groups.get(key).metrics.push(metric);
      }}
      grid.innerHTML = Array.from(groups.values())
        .sort((left, right) => left.group.order - right.group.order)
        .map(({{group, metrics: members}}) => `
        <div class="metric-group-heading" data-metric-group="${{escapeHtml(group.id)}}">
          <h2>${{escapeHtml(group.title)}}</h2>
          <p>${{escapeHtml(group.description)}}</p>
          <span class="group-count">${{members.length}} metric${{members.length === 1 ? '' : 's'}}</span>
        </div>
        ${{members.map(metric => {{
        const numericSeries = metric.series.map(item => ({{
          ...item,
          values: item.values.filter(value => typeof value === 'number')
        }}));
        const values = numericSeries.flatMap(item => item.values);
        const visualization = metric.type === 'boolean'
          ? drawPercentages(numericSeries)
          : drawViolinSvg(numericSeries);
        const footer = metric.type === 'boolean'
          ? ''
          : `<div class="legend">${{numericSeries.map(item => {{
              const color = agentColor(item.agent);
              return `<span class="legend-item"><span class="legend-swatch" style="background:${{color.stroke}}"></span>${{escapeHtml(agentInfo(item.agent).abbreviation)}} μ=${{mean(item.values)}} · n=${{item.values.length}}</span>`;
            }}).join('')}}</div>`;
        return `<article class="card">
          <div>
            <h2 title="${{escapeHtml(metric.name)}}">${{escapeHtml(metric.name)}} ${{directionArrow(metric)}}</h2>
            <div class="sub"><span>${{metric.type}}</span><span>n=${{values.length}}</span></div>
          </div>
          ${{visualization}}
          ${{footer}}
        </article>`;
      }}).join('')}}
      `).join('');
    }}

    typeSelect.addEventListener('change', renderGrid);
    searchInput.addEventListener('input', renderGrid);
    minCount.addEventListener('change', renderGrid);
    renderGrid();
  </script>
</body>
</html>
"""


def write_dashboard(
    *,
    result_paths: Iterable[Path],
    out_dir: Path,
    title: str = "Lean SpecGen evaluation",
) -> Path:
    """Write a static dashboard and return its HTML path.

    `dashboard-data.json` mirrors the embedded payload so callers can inspect or
    reuse the prepared data without scraping the HTML.
    """
    rows = load_result_rows(result_paths)
    payload = build_dashboard_payload(rows)
    out_dir.mkdir(parents=True, exist_ok=True)
    html_path = out_dir / "index.html"
    html_path.write_text(_html_grid_template(payload, title), encoding="utf-8")
    (out_dir / "dashboard-data.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return html_path
