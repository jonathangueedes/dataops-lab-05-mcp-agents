from __future__ import annotations

from typing import Any, Callable

from gateway.clients import airflow_client, aws_client, k8s_client
from servers.airflow.tools import airflow_get_dag_status, airflow_get_task_logs, airflow_list_dags
from servers.aws_emulator.tools import (
    aws_describe_cluster,
    aws_get_execution_status,
    aws_get_object_metadata,
    aws_list_buckets,
    aws_list_queues,
)
from servers.dbt.tools import dbt_get_model_sql, dbt_get_run_results, dbt_list_models
from servers.git.tools import git_recent_commits, git_status
from servers.kubernetes.tools import k8s_get_events, k8s_list_pods

TOOL_SPECS: dict[str, dict[str, Any]] = {
    "aws_list_buckets": {
        "domain": "aws",
        "description": "List buckets in the AWS Emulator (offline stub if unset).",
        "fn": lambda: aws_list_buckets(aws_client()),
        "params": {},
    },
    "aws_get_object_metadata": {
        "domain": "aws",
        "description": "Read object metadata.",
        "fn": lambda bucket, key: aws_get_object_metadata(aws_client(), bucket, key),
        "params": {"bucket": str, "key": str},
    },
    "aws_list_queues": {
        "domain": "aws",
        "description": "List SQS queues.",
        "fn": lambda: aws_list_queues(aws_client()),
        "params": {},
    },
    "aws_describe_cluster": {
        "domain": "aws",
        "description": "Describe an EMR cluster.",
        "fn": lambda cluster_id: aws_describe_cluster(aws_client(), cluster_id),
        "params": {"cluster_id": str},
    },
    "aws_get_execution_status": {
        "domain": "aws",
        "description": "Get Step Functions execution status.",
        "fn": lambda execution_arn: aws_get_execution_status(aws_client(), execution_arn),
        "params": {"execution_arn": str},
    },
    "dbt_list_models": {
        "domain": "dbt",
        "description": "List dbt models from manifest.json.",
        "fn": dbt_list_models,
        "params": {"project_dir": str},
    },
    "dbt_get_model_sql": {
        "domain": "dbt",
        "description": "Read compiled SQL for a dbt model.",
        "fn": dbt_get_model_sql,
        "params": {"project_dir": str, "model": str},
    },
    "dbt_get_run_results": {
        "domain": "dbt",
        "description": "Read dbt run results.",
        "fn": dbt_get_run_results,
        "params": {"project_dir": str},
    },
    "airflow_list_dags": {
        "domain": "airflow",
        "description": "List Airflow DAGs.",
        "fn": lambda: airflow_list_dags(airflow_client()),
        "params": {},
    },
    "airflow_get_dag_status": {
        "domain": "airflow",
        "description": "Get Airflow DAG status.",
        "fn": lambda dag_id: airflow_get_dag_status(airflow_client(), dag_id),
        "params": {"dag_id": str},
    },
    "airflow_get_task_logs": {
        "domain": "airflow",
        "description": "Read Airflow task logs.",
        "fn": lambda dag_id, task_id: airflow_get_task_logs(airflow_client(), dag_id, task_id),
        "params": {"dag_id": str, "task_id": str},
    },
    "k8s_list_pods": {
        "domain": "kubernetes",
        "description": "List Kubernetes pods.",
        "fn": lambda namespace: k8s_list_pods(k8s_client(), namespace),
        "params": {"namespace": str},
    },
    "k8s_get_events": {
        "domain": "kubernetes",
        "description": "List Kubernetes events.",
        "fn": lambda namespace: k8s_get_events(k8s_client(), namespace),
        "params": {"namespace": str},
    },
    "git_status": {
        "domain": "git",
        "description": "Read git status (read-only).",
        "fn": git_status,
        "params": {"repo": str},
    },
    "git_recent_commits": {
        "domain": "git",
        "description": "Read recent commits (read-only).",
        "fn": git_recent_commits,
        "params": {"repo": str, "count": int},
    },
}

READ_ONLY_TOOLS = set(TOOL_SPECS)
WRITE_TOOLS: set[str] = set()
