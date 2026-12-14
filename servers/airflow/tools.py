from __future__ import annotations

from typing import Any


def airflow_list_dags(client: Any) -> list[str]:
    data = client.get("/api/v2/dags").get("dags", [])
    return [item["dag_id"] for item in data]


def airflow_get_dag_status(client: Any, dag_id: str) -> str:
    data = client.get(f"/api/v2/dags/{dag_id}/stats").get("stats", [])
    return str(data)


def airflow_get_task_logs(client: Any, dag_id: str, task_id: str) -> str:
    return client.get(f"/api/v2/dags/{dag_id}/tasks/{task_id}/logs").get("content", "")
