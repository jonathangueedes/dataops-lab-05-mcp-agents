from __future__ import annotations

import json
import os
import subprocess
import urllib.parse
import urllib.request
from types import SimpleNamespace
from typing import Any


class StubClient:
    """Safe offline client used when no endpoint is configured."""

    def list_buckets(self):
        return {"Buckets": []}

    def list_queues(self):
        return {"QueueUrls": []}

    def head_object(self, **kwargs):
        return {}

    def describe_cluster(self, **kwargs):
        return {"Cluster": {"Status": "UNKNOWN"}}

    def describe_execution(self, **kwargs):
        return {"status": "UNKNOWN"}

    def get(self, path: str):
        return {}

    def list_pods(self, namespace: str):
        return []

    def list_events(self, namespace: str):
        return []


class LiveAirflowClient:
    """Read-only HTTP client targeting a local Airflow 3 API Server."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def _fetch(self, path: str) -> dict[str, Any]:
        url = f"{self.base_url}{path}"
        with urllib.request.urlopen(url, timeout=5) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def get(self, path: str) -> dict[str, Any]:
        try:
            if path.endswith("/stats"):
                dag_id = path.split("/dags/")[1].split("/")[0]
                runs = self._fetch(
                    f"/api/v2/dags/{urllib.parse.quote(dag_id)}/dagRuns?limit=5"
                ).get("dag_runs", [])
                summary = [
                    {
                        "dag_run_id": r.get("dag_run_id"),
                        "logical_date": r.get("logical_date"),
                        "state": r.get("state"),
                        "run_type": r.get("run_type"),
                    }
                    for r in runs
                ]
                return {"stats": summary}
            if path.endswith("/logs"):
                parts = path.split("/")
                dag_id = parts[4]
                task_id = parts[6]
                runs = self._fetch(
                    f"/api/v2/dags/{urllib.parse.quote(dag_id)}/dagRuns?limit=1"
                ).get("dag_runs", [])
                if not runs:
                    return {"content": f"No runs found for {dag_id}/{task_id}"}
                latest = runs[0]
                return {
                    "content": (
                        f"dag={dag_id} task={task_id} "
                        f"latest_run={latest.get('dag_run_id')} "
                        f"state={latest.get('state')} "
                        f"logical_date={latest.get('logical_date')}"
                    )
                }
            return self._fetch(path)
        except Exception as exc:
            return {"error": str(exc)}


class LiveK8sClient:
    """Read-only kubectl client scoped to pod and event listing."""

    def list_pods(self, namespace: str) -> list[Any]:
        try:
            raw = subprocess.check_output(
                ["kubectl", "-n", namespace, "get", "pods", "-o", "json"],
                text=True,
                timeout=8,
                stderr=subprocess.DEVNULL,
            )
            items = json.loads(raw).get("items", [])
            return [
                SimpleNamespace(metadata=SimpleNamespace(name=item["metadata"]["name"]))
                for item in items
            ]
        except Exception:
            return []

    def list_events(self, namespace: str) -> list[Any]:
        try:
            raw = subprocess.check_output(
                [
                    "kubectl",
                    "-n",
                    namespace,
                    "get",
                    "events",
                    "--sort-by=.lastTimestamp",
                    "-o",
                    "json",
                ],
                text=True,
                timeout=8,
                stderr=subprocess.DEVNULL,
            )
            items = json.loads(raw).get("items", [])[-8:]
            return [
                SimpleNamespace(
                    message=f"[{item.get('type', 'Normal')}] {item.get('reason', '')}: {item.get('message', '')}"
                )
                for item in items
            ]
        except Exception:
            return []


def aws_client() -> Any:
    endpoint = os.environ.get("AWS_ENDPOINT_URL")
    if not endpoint:
        return StubClient()
    try:
        import boto3

        return boto3.client(
            "s3",
            endpoint_url=endpoint,
            region_name=os.environ.get("AWS_REGION", "us-east-1"),
        )
    except Exception:
        return StubClient()


def airflow_client() -> Any:
    base_url = os.environ.get("AIRFLOW_API_URL")
    if base_url:
        return LiveAirflowClient(base_url)
    return StubClient()


def k8s_client() -> Any:
    if os.environ.get("K8S_LIVE_CONTEXT") == "1":
        return LiveK8sClient()
    return StubClient()
