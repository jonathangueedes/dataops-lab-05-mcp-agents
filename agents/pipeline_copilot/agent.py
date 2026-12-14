from __future__ import annotations

from agents.model import MockModel
from agents.orchestrator import run
from gateway.server import call_tool


def investigate(question: str) -> dict:
    return run(
        question,
        MockModel(),
        lambda tool, args: call_tool(tool, args),
        dag_id="dataops_daily_pipeline",
        task_id="dbt_build",
        namespace="airflow",
        project_dir="/lab/dbt",
    )
