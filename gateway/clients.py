from __future__ import annotations

import os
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
    return StubClient()


def k8s_client() -> Any:
    return StubClient()
