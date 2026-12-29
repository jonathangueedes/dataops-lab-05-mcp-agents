from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

from gateway.catalog import READ_ONLY_TOOLS, TOOL_SPECS, WRITE_TOOLS
from servers.common.audit import emit
from servers.common.policy import ToolPolicy

policy = ToolPolicy(
    read_only_tools=set(READ_ONLY_TOOLS),
    write_tools=set(WRITE_TOOLS),
    approval_token=os.environ.get("MCP_APPROVAL_TOKEN"),
)
audit_path = Path(os.environ.get("MCP_AUDIT_LOG", ".runtime/audit.jsonl"))


def call_tool(
    name: str,
    args: dict[str, Any] | None = None,
    approval_token: str | None = None,
    audit: bool = True,
) -> Any:
    args = args or {}
    try:
        policy.check(name, approval_token)
    except PermissionError as exc:
        if audit:
            emit(
                audit_path,
                name,
                args,
                None,
                approved=False,
                status="denied",
                error=str(exc),
            )
        raise
    result = TOOL_SPECS[name]["fn"](**args)
    if audit:
        approved = name in WRITE_TOOLS and approval_token == policy.approval_token
        emit(audit_path, name, args, result, approved, status="allowed")
    return result


mcp_server = MCPServer("dataops-gateway")

# Explicit wrappers so MCP clients receive real input schemas instead of **kwargs.


def aws_list_buckets() -> list[str]:
    """List buckets in the AWS Emulator (offline stub if unset)."""
    return call_tool("aws_list_buckets", {})


def aws_get_object_metadata(bucket: str, key: str) -> dict[str, Any]:
    """Read object metadata from a bucket."""
    return call_tool("aws_get_object_metadata", {"bucket": bucket, "key": key})


def aws_list_queues() -> list[str]:
    """List SQS queues."""
    return call_tool("aws_list_queues", {})


def aws_describe_cluster(cluster_id: str) -> str:
    """Describe an EMR cluster."""
    return call_tool("aws_describe_cluster", {"cluster_id": cluster_id})


def aws_get_execution_status(execution_arn: str) -> str:
    """Get Step Functions execution status."""
    return call_tool("aws_get_execution_status", {"execution_arn": execution_arn})


def dbt_list_models(project_dir: str) -> list[str]:
    """List dbt models from manifest.json."""
    return call_tool("dbt_list_models", {"project_dir": project_dir})


def dbt_get_model_sql(project_dir: str, model: str) -> str:
    """Read compiled SQL for a dbt model."""
    return call_tool("dbt_get_model_sql", {"project_dir": project_dir, "model": model})


def dbt_get_run_results(project_dir: str) -> list[dict[str, Any]]:
    """Read dbt run results."""
    return call_tool("dbt_get_run_results", {"project_dir": project_dir})


def airflow_list_dags() -> list[str]:
    """List Airflow DAGs."""
    return call_tool("airflow_list_dags", {})


def airflow_get_dag_status(dag_id: str) -> str:
    """Get Airflow DAG status."""
    return call_tool("airflow_get_dag_status", {"dag_id": dag_id})


def airflow_get_task_logs(dag_id: str, task_id: str) -> str:
    """Read Airflow task logs."""
    return call_tool("airflow_get_task_logs", {"dag_id": dag_id, "task_id": task_id})


def k8s_list_pods(namespace: str) -> list[str]:
    """List Kubernetes pods."""
    return call_tool("k8s_list_pods", {"namespace": namespace})


def k8s_get_events(namespace: str) -> list[str]:
    """List Kubernetes events."""
    return call_tool("k8s_get_events", {"namespace": namespace})


def git_status(repo: str) -> str:
    """Read git working tree status (read-only)."""
    return call_tool("git_status", {"repo": repo})


def git_recent_commits(repo: str, count: int = 5) -> list[str]:
    """Read recent commits (read-only), limited to 1..50."""
    count = max(1, min(count, 50))
    return call_tool("git_recent_commits", {"repo": repo, "count": count})


_WRAPPERS = [
    aws_list_buckets,
    aws_get_object_metadata,
    aws_list_queues,
    aws_describe_cluster,
    aws_get_execution_status,
    dbt_list_models,
    dbt_get_model_sql,
    dbt_get_run_results,
    airflow_list_dags,
    airflow_get_dag_status,
    airflow_get_task_logs,
    k8s_list_pods,
    k8s_get_events,
    git_status,
    git_recent_commits,
]

for _fn in _WRAPPERS:
    mcp_server.add_tool(
        _fn,
        name=_fn.__name__,
        description=TOOL_SPECS[_fn.__name__]["description"],
    )


def tool_names() -> list[str]:
    return sorted(TOOL_SPECS)
