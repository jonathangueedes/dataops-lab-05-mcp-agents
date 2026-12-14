from __future__ import annotations

from typing import Any


def aws_list_buckets(client: Any) -> list[str]:
    return [bucket["Name"] for bucket in client.list_buckets()["Buckets"]]


def aws_get_object_metadata(client: Any, bucket: str, key: str) -> dict[str, Any]:
    return client.head_object(Bucket=bucket, Key=key)


def aws_list_queues(client: Any) -> list[str]:
    return client.list_queues().get("QueueUrls", [])


def aws_describe_cluster(client: Any, cluster_id: str) -> str:
    return client.describe_cluster(ClusterId=cluster_id)["Cluster"]["Status"]


def aws_get_execution_status(client: Any, execution_arn: str) -> str:
    return client.describe_execution(executionArn=execution_arn)["status"]
