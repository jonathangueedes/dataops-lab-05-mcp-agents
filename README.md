# DataOps Lab 05 — MCP agents

[![Status](https://img.shields.io/badge/status-shell-lightgrey)](#)
[![Part of dataops](https://img.shields.io/badge/part%20of-dataops-blue)](https://github.com/jonathangueedes/dataops)

> **Status:** shell. This repository contains the structure and architecture only.
> Part of the [dataops](https://github.com/jonathangueedes/dataops) platform.

## Goal

Expose DataOps tools to a multi-agent system through MCP, with scoped permissions and human approval for writes.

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

## Scope

- MCP servers for the AWS Emulator, dbt, Airflow, Kubernetes, and Git.
- A gateway with authentication, audit logs, and tool allowlists.
- Read-only tools first.
- Human-in-the-loop approval for write actions.
- Evaluation harness for tool selection and safety.

## Repository layout

```text
.
├── servers/       # MCP server implementations or wrappers
├── agents/        # multi-agent workflows and prompts
├── evals/         # tool-selection and safety evaluations
├── docs/          # threat model and design notes
├── Makefile
├── .env.example
└── README.md
```

## Acceptance criteria

- An agent can answer a DataOps question using read-only tools.
- A write action requires explicit approval.
- Every tool call is audited.
- The agent cannot reach real AWS credentials.
- The evaluation suite covers expected tool choices and refusal cases.

## Out of scope

- Autonomous production changes.
- Broad cluster-admin or AWS-admin permissions.
- Agents with access to customer data.

## Links

- [Umbrella repository](https://github.com/jonathangueedes/dataops)
- [Lab charter](https://github.com/jonathangueedes/dataops/blob/main/labs/05-mcp-agents/README.md)
- [Architecture](https://github.com/jonathangueedes/dataops/blob/main/docs/architecture.md)
