from __future__ import annotations

from agents.model import MockModel
from agents.orchestrator import run
from gateway.server import call_tool


def triage(question: str) -> dict:
    return run(
        question,
        MockModel(),
        lambda tool, args: call_tool(tool, args),
        dag_id="dataops_daily_pipeline",
        task_id="quality_gate",
        namespace="dataops",
        project_dir="/lab/dbt",
    )
