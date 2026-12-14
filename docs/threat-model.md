# Threat model

## Trust boundaries

- The agent is **not** trusted with write actions by default.
- Tools are the only path to external systems; no direct SDK/CLI access is given to the model.
- The gateway enforces an allowlist; unknown tools are denied.
- The audit log records every tool call with redacted arguments.

## Controls

- Read-only tools only. `WRITE_TOOLS` is empty; future write tools require `MCP_APPROVAL_TOKEN`.
- AWS/Airflow/Kubernetes tools use offline stubs unless an endpoint is explicitly configured.
- No real AWS credentials or customer data in the lab.
- Git tools run `status`/`log` only; no push or checkout.
- Model is deterministic (`MockModel`) for evaluation; no external API calls.

## Residual risks

- A future write tool could be added without review; require a PR and ADR for any allowlist change.
- Stub clients can be replaced with real endpoints; keep them scoped to localhost labs.
- Audit log is local JSONL; ship it to a log system before any real deployment.

## Rules for changes

- New tools must be added to `gateway/catalog.py` with a description and parameter contract.
- Any write capability must be accompanied by an approval flow and an eval test.
- Never log raw credentials; use `servers.common.audit.redact`.
