from __future__ import annotations

import json
from pathlib import Path


def dbt_list_models(project_dir: str) -> list[str]:
    target = Path(project_dir) / "target" / "manifest.json"
    if not target.exists():
        return []
    manifest = json.loads(target.read_text())
    return sorted(node["name"] for node in manifest.get("nodes", {}).values())


def dbt_get_model_sql(project_dir: str, model: str) -> str:
    target = Path(project_dir) / "target" / "manifest.json"
    manifest = json.loads(target.read_text())
    for node in manifest.get("nodes", {}).values():
        if node.get("name") == model:
            return node.get("compiled_code", node.get("raw_code", ""))
    raise KeyError(model)


def dbt_get_run_results(project_dir: str) -> list[dict]:
    results = Path(project_dir) / "target" / "run_results.json"
    if not results.exists():
        return []
    return json.loads(results.read_text()).get("results", [])
