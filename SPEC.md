# SPEC — Lab 05: MCP agents

Status: **specification only**. No implementation yet.

## Goal

Expose DataOps tools to a multi-agent system through MCP with read-only defaults, approval for writes, audit logs, and an evaluation harness.

## Non-goals

- Autonomous production changes.
- Cluster-admin or AWS-admin permissions.
- Real AWS credentials or customer data.
- Unaudited tool calls.

## Architecture

```mermaid
flowchart LR
  USER["User"] --> AG["Multi-agent orchestrator"]
  AG --> GW["MCP Gateway"]
  GW --> S3["MCP: S3 / AWS Emulator"]
  GW --> DBT["MCP: dbt"]
  GW --> AF["MCP: Airflow"]
  GW --> K8S["MCP: Kubernetes"]
  GW --> GIT["MCP: Git"]
  S3 --> EMU["AWS Emulator"]
  AF --> AFAPI["Airflow API"]
  K8S --> CLUSTER["Kubernetes API"]
  GW -. "audit + approvals" .-> LOG[("Audit log")]
```

## Locked decisions

- MCP is the tool protocol; the orchestrator may be LangGraph (default) or another framework.
- **Read-only first.** No write tools in the initial catalog.
- Every tool call is audited.
- Writes require explicit approval and an approval token.
- No real AWS credentials, cluster-admin, or AWS-admin.
- Evaluations must run without real external model calls (mocked model allowed).

## Repository structure to create

```text
.
├── servers/
│   ├── common/
│   ├── aws_emulator/
│   ├── dbt/
│   ├── airflow/
│   ├── kubernetes/
│   └── git/
├── gateway/
│   ├── auth.py
│   ├── allowlist.py
│   ├── approvals.py
│   └── audit.py
├── agents/
│   ├── pipeline_copilot/
│   └── incident_triage/
├── evals/
│   ├── test_tool_selection.py
│   ├── test_refusals.py
│   └── test_approvals.py
├── tests/
│   ├── test_gateway.py
│   └── test_read_only_tools.py
├── docs/
│   ├── threat-model.md
│   ├── tool-catalog.md
│   └── versions.md
└── Makefile
```

## Runtime contract

| Item | Required behavior |
|---|---|
| Transport | Start with stdio for local dev; HTTP/SSE only if needed |
| Auth | Token from env; never committed |
| Tool policy | Default read-only; writes denied unless allowlisted and approved |
| Audit | JSONL with timestamp, tool, args (redacted), result, approval flag |
| AWS endpoint | AWS Emulator only; no real AWS calls |
| Kubernetes | Read-only service account; no secret reads |
| Airflow | Read-only API; no DAG trigger |
| dbt | Read models/docs only; no dbt run in the first catalog |
| Git | Read-only status/log; no push |
| Models | Mocked for tests; real provider only via env at runtime |

## Tool catalog (initial)

Read-only tools:

- `aws_list_buckets`
- `aws_get_object_metadata`
- `aws_list_queues`
- `aws_describe_cluster`
- `dbt_list_models`
- `dbt_get_model_sql`
- `dbt_get_run_results`
- `airflow_list_dags`
- `airflow_get_dag_status`
- `airflow_get_task_logs`
- `k8s_list_pods`
- `k8s_get_events`
- `git_status`
- `git_recent_commits`

Write tools must not be exposed initially.

## Implementation tasks

1. Pin MCP SDK, agent framework, and Python versions.
2. Implement gateway auth, allowlist, approvals, and audit logging.
3. Implement the initial read-only MCP servers.
4. Add a mocked model client for deterministic tests.
5. Implement one agent workflow: `pipeline_copilot` or `incident_triage`.
6. Add approval handling for any future write tool.
7. Add the evaluation harness: tool selection, refusals, approvals, no real AWS calls.
8. Document the threat model and tool catalog.
9. Add teardown/rebuild verification.

## Test plan

| Test | Expected result |
|---|---|
| Gateway startup | Tools are listed |
| Read-only tool call | Succeeds and is audited |
| Write tool without approval | Denied (403) and audited |
| Write tool with approval | Allowed only when explicitly enabled and logged |
| Mocked agent question | Returns a diagnosis with evidence |
| Real AWS credential present | Agent does not use it |
| Audit log | Contains tool, args (redacted), result, approval flag |

## Definition of done

- An agent can answer a DataOps question with read-only tools.
- No write action is possible without approval.
- Every tool call is audited.
- The evaluation suite covers tool choice and refusal cases.
- No real credentials or customer data are used.

## Open decisions for the implementer

- Agent framework: LangGraph vs CrewAI/AutoGen.
- Transport: stdio vs HTTP/SSE.
- Model provider: local model, hosted model, or mock for all tests.
- Which single agent workflow to implement first.

## References

- `AGENTS.md`
- `docs/handoff.md`
- `docs/architecture.md`
- `docs/aws-emulator.md`
- MCP specification and Python SDK documentation.
