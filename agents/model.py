from __future__ import annotations

from typing import Protocol


class Model(Protocol):
    def plan(self, question: str) -> list[str]: ...


class MockModel:
    """Deterministic planner for offline evaluation. No external API calls."""

    RULES = (
        ("pipeline", ["airflow_get_task_logs", "dbt_get_run_results", "k8s_get_events"]),
        ("dbt", ["dbt_get_run_results", "dbt_list_models"]),
        ("dag", ["airflow_list_dags", "airflow_get_dag_status"]),
        ("bucket", ["aws_list_buckets"]),
        ("commit", ["git_recent_commits"]),
    )

    def plan(self, question: str) -> list[str]:
        lowered = question.lower()
        for keyword, tools in self.RULES:
            if keyword in lowered:
                return tools
        return ["git_status"]
