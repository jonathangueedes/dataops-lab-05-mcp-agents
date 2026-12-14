# AGENTS.md

This repository is the implementation shell for **DataOps Lab 05 — MCP agents**.

Before changing anything, read the umbrella context:

1. <https://github.com/jonathangueedes/dataops/blob/main/AGENTS.md>
2. <https://github.com/jonathangueedes/dataops/blob/main/docs/handoff.md>
3. <https://github.com/jonathangueedes/dataops/blob/main/docs/architecture.md>
4. <https://github.com/jonathangueedes/dataops/blob/main/docs/aws-emulator.md>

5. `SPEC.md` (implementation specification for this lab)

## Local scope

Expose DataOps tools to a multi-agent system through MCP, with scoped permissions and human approval for writes.

In scope: MCP servers for the AWS Emulator, dbt, Airflow, Kubernetes, and Git; a gateway; read-only tools; approvals; audit logs; evaluations.

## Current state

Shell only. No implementation. `make up` is a placeholder. The README contains the lab architecture in Mermaid.

## Rules

- Read-only tools first. Writes require explicit human approval.
- The agent must not reach real AWS credentials.
- Audit every tool call.
- Do not give cluster-admin or AWS-admin permissions.
- Pin MCP SDK, server, and model versions.
- Update the README Mermaid diagram if the implementation changes the architecture.
- Update the umbrella handoff when the lab state changes.

## Next task

1. Choose the MCP Python SDK and the agent framework.
2. Add the MCP gateway skeleton with authentication and audit logging.
3. Add read-only MCP servers for S3/emulator, dbt, Airflow, Kubernetes, and Git.
4. Add one agent workflow: pipeline copilot or incident triage.
5. Add the evaluation harness and refusal/approval tests.
