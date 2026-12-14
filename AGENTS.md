# AGENTS.md

This repository is the implementation of **DataOps Lab 05 — MCP agents**.

Before changing anything, read the umbrella context:

1. <https://github.com/jonathangueedes/dataops/blob/main/AGENTS.md>
2. <https://github.com/jonathangueedes/dataops/blob/main/docs/handoff.md>
3. `SPEC.md` and `docs/threat-model.md`

## Local scope

MCP gateway with read-only DataOps tools, deterministic multi-agent orchestration, audit logging, approval policy, and evaluations.

## Current state

Implemented. `make test` passes 11 tests/evals; no external services or model calls.

## Rules

- Read-only tools first; `WRITE_TOOLS` stays empty.
- New tools go in `gateway/catalog.py` with a description and parameter contract.
- Any write capability needs approval and an eval test.
- Never log raw credentials; redact via `servers.common.audit.redact`.
- Pin `mcp` and `pytest`; no external model API.
- Update the README Mermaid diagram and umbrella handoff when the architecture changes.

## Commands

```bash
make test
make lint
```
