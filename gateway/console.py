from __future__ import annotations

import asyncio
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import gateway.server as server
from agents.incident_triage.agent import triage as run_incident_triage
from agents.pipeline_copilot.agent import investigate as run_pipeline_copilot
from gateway.catalog import TOOL_SPECS, WRITE_TOOLS

ROOT = Path(__file__).resolve().parents[1]


def catalog_payload() -> dict[str, Any]:
    tools = asyncio.run(server.mcp_server.list_tools())
    by_name = {tool.name: tool for tool in tools}
    items = []
    for name in server.tool_names():
        spec = TOOL_SPECS[name]
        schema = by_name[name].input_schema
        items.append(
            {
                "name": name,
                "domain": spec["domain"],
                "description": spec["description"],
                "access": "read-only",
                "parameters": list(schema.get("properties", {}).keys()),
                "input_schema": schema,
            }
        )
    return {
        "server": "dataops-gateway",
        "read_only_count": len(items),
        "write_count": len(WRITE_TOOLS),
        "connectors": {
            "airflow": os.environ.get("AIRFLOW_API_URL") or "offline-stub",
            "kubernetes": "live-kubectl-ro" if os.environ.get("K8S_LIVE_CONTEXT") == "1" else "offline-stub",
            "aws": os.environ.get("AWS_ENDPOINT_URL") or "offline-stub",
            "git": "local-repo-ro",
        },
        "tools": items,
    }


def audit_payload(limit: int = 40) -> list[dict[str, Any]]:
    path = server.audit_path
    if not path.exists():
        return []
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    records = []
    for line in reversed(lines[-limit:]):
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return records


def invoke_payload(body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    name = str(body.get("tool", ""))
    args = body.get("args") or {}
    approval_token = body.get("approval_token")
    try:
        result = server.call_tool(name, args, approval_token=approval_token, audit=True)
        return 200, {"status": "allowed", "tool": name, "result": result}
    except PermissionError as exc:
        return 403, {"status": "denied", "tool": name, "error": str(exc)}
    except Exception as exc:
        return 400, {"status": "error", "tool": name, "error": str(exc)}


def agent_payload(body: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    agent_name = str(body.get("agent", "pipeline_copilot"))
    question = str(body.get("question", "Show DAG status"))
    if agent_name == "incident_triage":
        result = run_incident_triage(question)
    else:
        result = run_pipeline_copilot(question)
    return 200, {"agent": agent_name, **result}


INDEX_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DataOps MCP Gateway &amp; Governance Console</title>
<style>
  :root {
    --bg: #f8fafc; --card: #ffffff; --ink: #0f172a; --muted: #64748b;
    --line: #e2e8f0; --blue: #2563eb; --green: #16a34a; --red: #dc2626;
    --amber: #d97706; --purple: #7c3aed;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--ink); }
  header { background: #0f172a; color: #f8fafc; padding: 18px 28px; display: flex; justify-content: space-between; align-items: center; }
  header h1 { margin: 0; font-size: 20px; }
  header p { margin: 4px 0 0; font-size: 13px; color: #94a3b8; }
  .pill-row { display: flex; gap: 10px; flex-wrap: wrap; }
  .pill { font-size: 12px; font-weight: 700; padding: 6px 12px; border-radius: 999px; background: #1e293b; border: 1px solid #334155; color: #38bdf8; }
  .pill.green { color: #4ade80; border-color: #166534; }
  .pill.red { color: #f87171; border-color: #991b1b; }
  main { max-width: 1380px; margin: 22px auto; padding: 0 24px 40px; display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 1fr); gap: 20px; }
  .card { background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 18px 20px; box-shadow: 0 1px 3px rgba(15,23,42,.04); min-width: 0; overflow: hidden; }
  .card h2 { margin: 0 0 12px; font-size: 16px; display: flex; justify-content: space-between; align-items: center; }
  .full { grid-column: 1 / -1; }
  .grid-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin-bottom: 4px; }
  .stat { background: #f8fafc; border: 1px solid var(--line); border-radius: 10px; padding: 12px 14px; min-width: 0; }
  .stat .label { font-size: 12px; color: var(--muted); font-weight: 600; }
  .stat .val { font-size: 22px; font-weight: 800; margin-top: 4px; }
  .stat .sub { font-size: 11.5px; color: var(--muted); margin-top: 2px; }
  .controls { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
  input, select { padding: 8px 11px; border: 1px solid #cbd5e1; border-radius: 8px; font-size: 13.5px; }
  input[type=text] { flex: 1; min-width: 200px; }
  button { padding: 8px 14px; border-radius: 8px; border: none; font-weight: 700; font-size: 13px; cursor: pointer; background: var(--blue); color: #fff; }
  button.secondary { background: #e2e8f0; color: #0f172a; }
  button.danger { background: var(--red); color: #fff; }
  button.chip { background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe; font-weight: 600; padding: 5px 10px; font-size: 12px; }
  pre { background: #0f172a; color: #e2e8f0; padding: 12px 14px; border-radius: 8px; overflow: auto; font-size: 11.5px; max-height: 290px; margin: 10px 0 0; white-space: pre-wrap; word-break: break-word; }
  table { width: 100%; border-collapse: collapse; font-size: 12.5px; table-layout: fixed; }
  th, td { text-align: left; padding: 8px 8px; border-bottom: 1px solid var(--line); vertical-align: top; word-break: break-word; }
  th { font-size: 11.5px; text-transform: uppercase; letter-spacing: .04em; color: var(--muted); background: #f8fafc; }
  .badge { display: inline-block; font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 999px; }
  .b-allowed { background: #dcfce7; color: #166534; }
  .b-denied { background: #fee2e2; color: #991b1b; }
  .b-domain { background: #ede9fe; color: #5b21b6; }
  .b-ro { background: #e0f2fe; color: #075985; }
  code { font-family: "DejaVu Sans Mono", Menlo, Consolas, monospace; font-size: 12px; }
</style>
</head>
<body>
<header>
  <div>
    <h1>DataOps MCP Gateway &amp; Governance Console</h1>
    <p>Lab 05 — Allowlist read-only, bloqueio de escrita sem aprovação e trilha de auditoria com redação de segredos</p>
  </div>
  <div class="pill-row">
    <span class="pill green" id="pill-ro">15 Read-Only Tools</span>
    <span class="pill red" id="pill-wo">0 Write Tools</span>
    <span class="pill" id="pill-conn">MCP SDK 2.3.0</span>
  </div>
</header>

<main>
  <section class="card full">
    <div class="grid-stats">
      <div class="stat"><div class="label">Catálogo MCP (Allowlist)</div><div class="val" id="stat-ro">15</div><div class="sub">100% read-only por padrão</div></div>
      <div class="stat"><div class="label">Tools de Escrita Expostas</div><div class="val" style="color:#16a34a" id="stat-wo">0</div><div class="sub">Exigem MCP_APPROVAL_TOKEN</div></div>
      <div class="stat"><div class="label">Airflow Connector</div><div class="val" style="font-size:15px" id="stat-af">...</div><div class="sub">GET read-only /api/v2</div></div>
      <div class="stat"><div class="label">Kubernetes Connector</div><div class="val" style="font-size:15px" id="stat-k8s">...</div><div class="sub">pods &amp; events (read-only)</div></div>
    </div>
  </section>

  <section class="card">
    <h2>Agente DataOps via MCP Gateway <span class="badge b-ro">MockModel + Allowlist</span></h2>
    <div class="controls">
      <select id="agent-select">
        <option value="pipeline_copilot">pipeline_copilot</option>
        <option value="incident_triage">incident_triage</option>
      </select>
      <input type="text" id="agent-question" value="Show DAG status for dataops_daily_pipeline" />
      <button onclick="runAgent()">Executar Agente</button>
    </div>
    <div class="controls">
      <button class="chip" onclick="preset('Show DAG status for dataops_daily_pipeline')">DAG status (Airflow 3)</button>
      <button class="chip" onclick="preset('Why did the pipeline fail?')">Triagem de falha (Airflow + dbt + K8s)</button>
      <button class="chip" onclick="preset('List recent commits')">Git commits</button>
      <button class="danger" onclick="testDenied()">Testar bloqueio: drop_all (403)</button>
    </div>
    <pre id="agent-output">Clique em "Executar Agente" ou num atalho acima para inspecionar as evidências coletadas via MCP Gateway.</pre>
  </section>

  <section class="card">
    <h2>Trilha de Auditoria (.runtime/audit.jsonl) <button class="secondary" onclick="loadAudit()">Atualizar</button></h2>
    <div style="max-height: 365px; overflow: auto;">
      <table>
        <thead><tr><th>Status</th><th>Tool</th><th>Args (redacted)</th><th>Detalhe</th></tr></thead>
        <tbody id="audit-body"></tbody>
      </table>
    </div>
  </section>

  <section class="card full">
    <h2>Catálogo MCP Registrado (15 tools read-only com JSON Schema real)</h2>
    <table>
      <thead><tr><th>Tool</th><th>Domínio</th><th>Acesso</th><th>Parâmetros</th><th>Descrição</th><th>Ação</th></tr></thead>
      <tbody id="catalog-body"></tbody>
    </table>
  </section>
</main>

<script>
const REPO_ROOT = "__REPO_ROOT__";

async function loadCatalog() {
  const res = await fetch('/api/catalog');
  const data = await res.json();
  document.getElementById('stat-ro').textContent = data.read_only_count;
  document.getElementById('stat-wo').textContent = data.write_count;
  document.getElementById('stat-af').textContent = data.connectors.airflow;
  document.getElementById('stat-k8s').textContent = data.connectors.kubernetes;
  const tbody = document.getElementById('catalog-body');
  tbody.innerHTML = data.tools.map(t => `
    <tr>
      <td><code>${t.name}</code></td>
      <td><span class="badge b-domain">${t.domain}</span></td>
      <td><span class="badge b-ro">${t.access}</span></td>
      <td><code>${t.parameters.join(', ') || '(none)'}</code></td>
      <td>${t.description}</td>
      <td><button class="chip" onclick="quickTool('${t.name}')">Testar</button></td>
    </tr>
  `).join('');
}

async function loadAudit() {
  const res = await fetch('/api/audit');
  const rows = await res.json();
  const tbody = document.getElementById('audit-body');
  if (!rows.length) {
    tbody.innerHTML = '<tr><td colspan="4" style="color:#64748b">Nenhum evento registrado ainda.</td></tr>';
    return;
  }
  tbody.innerHTML = rows.map(r => {
    const cls = r.status === 'denied' ? 'b-denied' : 'b-allowed';
    const detail = r.error ? r.error : (typeof r.result === 'string' ? r.result.slice(0, 80) : JSON.stringify(r.result).slice(0, 80));
    return `<tr>
      <td><span class="badge ${cls}">${(r.status || 'allowed').toUpperCase()}</span></td>
      <td><code>${r.tool}</code></td>
      <td><code>${JSON.stringify(r.args)}</code></td>
      <td><code>${detail}</code></td>
    </tr>`;
  }).join('');
}

function preset(q) {
  document.getElementById('agent-question').value = q;
  runAgent();
}

async function runAgent() {
  const agent = document.getElementById('agent-select').value;
  const question = document.getElementById('agent-question').value;
  const res = await fetch('/api/agent', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({agent, question})
  });
  const data = await res.json();
  document.getElementById('agent-output').textContent = JSON.stringify(data, null, 2);
  loadAudit();
}

async function testDenied() {
  const res = await fetch('/api/invoke', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({tool: 'drop_all', args: {target: 'prod_orders', aws_secret_access_key: 'super-secret-demo'}})
  });
  const data = await res.json();
  document.getElementById('agent-output').textContent = `HTTP ${res.status}\n` + JSON.stringify(data, null, 2);
  loadAudit();
}

async function quickTool(name) {
  const defaults = {
    airflow_get_dag_status: {dag_id: 'dataops_daily_pipeline'},
    airflow_get_task_logs: {dag_id: 'dataops_daily_pipeline', task_id: 'dbt_build'},
    k8s_list_pods: {namespace: 'airflow'},
    k8s_get_events: {namespace: 'airflow'},
    git_status: {repo: REPO_ROOT},
    git_recent_commits: {repo: REPO_ROOT, count: 5},
    aws_get_object_metadata: {bucket: 'raw', key: 'orders.parquet'},
    aws_describe_cluster: {cluster_id: 'j-0000000000001'},
    aws_get_execution_status: {execution_arn: 'arn:aws:states:us-east-1:000000000000:execution:demo'},
    dbt_list_models: {project_dir: '/lab/dbt'},
    dbt_get_model_sql: {project_dir: '/lab/dbt', model: 'fct_orders'},
    dbt_get_run_results: {project_dir: '/lab/dbt'},
  };
  const res = await fetch('/api/invoke', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({tool: name, args: defaults[name] || {}})
  });
  const data = await res.json();
  document.getElementById('agent-output').textContent = `HTTP ${res.status}\n` + JSON.stringify(data, null, 2);
  loadAudit();
}

loadCatalog();
loadAudit();
</script>
</body>
</html>
"""


class ConsoleHandler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: Any) -> None:
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        if self.path == "/":
            raw = INDEX_HTML.replace("__REPO_ROOT__", str(ROOT)).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        elif self.path == "/api/catalog":
            self._send_json(200, catalog_payload())
        elif self.path == "/api/audit":
            self._send_json(200, audit_payload())
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        if self.path == "/api/invoke":
            code, payload = invoke_payload(body)
            self._send_json(code, payload)
        elif self.path == "/api/agent":
            code, payload = agent_payload(body)
            self._send_json(code, payload)
        else:
            self._send_json(404, {"error": "not found"})

    def log_message(self, fmt: str, *args: Any) -> None:
        pass


def main() -> None:
    host = os.environ.get("MCP_CONSOLE_HOST", "127.0.0.1")
    port = int(os.environ.get("MCP_CONSOLE_PORT", "8090"))
    srv = ThreadingHTTPServer((host, port), ConsoleHandler)
    print(f"MCP Governance Console listening on http://{host}:{port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
