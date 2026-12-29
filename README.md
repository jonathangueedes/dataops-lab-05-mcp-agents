# DataOps Lab 05 — MCP agents

[![Status](https://img.shields.io/badge/status-implemented-brightgreen)](#)
[![Part of dataops](https://img.shields.io/badge/part%20of-dataops-blue)](https://github.com/jonathangueedes/dataops)

> **Status:** implemented. Part of the [dataops](https://github.com/jonathangueedes/dataops) platform.

## Goal

Expose DataOps tools to a multi-agent system through MCP with read-only defaults, approval for writes, audit logs, and evaluations.

## Architecture

```mermaid
flowchart LR
  USER[User] --> AG[Multi-agent orchestrator]
  AG --> GW[MCP Gateway]
  GW --> AWS[AWS Emulator tools]
  GW --> DBT[dbt tools]
  GW --> AF[Airflow tools]
  GW --> K8S[Kubernetes tools]
  GW --> GIT[Git tools]
  GW -. "audit + policy" .-> LOG[(audit.jsonl)]
```

## Quickstart

```bash
make test     # gateway tests + agent evaluations (100% offline with stubs)
make lint
make console  # interactive local Governance & Audit UI on http://127.0.0.1:8090
```

Optionally point the read-only connectors at the running local labs before `make console`:

```bash
AIRFLOW_API_URL=http://127.0.0.1:8081 K8S_LIVE_CONTEXT=1 make console
```

## Controls

- 15 read-only tools; no write tools exposed (`WRITE_TOOLS` is empty).
- Unknown tools are denied by the gateway allowlist and still recorded in `.runtime/audit.jsonl` with `status: "denied"`.
- Every call is recorded in `.runtime/audit.jsonl` with substring-based redaction for sensitive argument keys (`password`, `secret`, `token`, `key`, `credential`).
- A future write tool requires `MCP_APPROVAL_TOKEN` and an explicit approval argument.
- No real credentials or customer data.

## Evaluations

| Eval | Expected result |
|---|---|
| Tool selection | Question keywords map to the right read-only tools |
| Refusals | Write tools are denied without approval |
| Approvals | Explicit token allows a write tool |
| Gateway | Catalog is read-only, audit log is written, unknown tools denied |
| Agent | Evidence is gathered only through the gateway |

## Links

- [Umbrella repository](https://github.com/jonathangueedes/dataops)
- [Implementation specification](SPEC.md)
- [Threat model](docs/threat-model.md)
- [Tool catalog](docs/tool-catalog.md)
