from __future__ import annotations

from typing import Any


def k8s_list_pods(client: Any, namespace: str) -> list[str]:
    return [pod.metadata.name for pod in client.list_pods(namespace)]


def k8s_get_events(client: Any, namespace: str) -> list[str]:
    return [str(event.message) for event in client.list_events(namespace)]
