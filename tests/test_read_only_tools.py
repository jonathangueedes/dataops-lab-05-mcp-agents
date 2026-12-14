from __future__ import annotations

import json
from pathlib import Path

import gateway.server as server
from agents.model import MockModel
from agents.orchestrator import run


def test_dbt_models_from_manifest(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    (target / "manifest.json").write_text(
        json.dumps({"nodes": {"model.a": {"name": "fct_orders"}}})
    )
    result = server.call_tool("dbt_list_models", {"project_dir": str(tmp_path)}, audit=False)
    assert result == ["fct_orders"]


def test_aws_stub_is_offline():
    assert server.call_tool("aws_list_buckets", {}, audit=False) == []


def test_agent_uses_read_only_tools(tmp_path, monkeypatch):
    monkeypatch.setattr(server, "audit_path", tmp_path / "audit.jsonl")
    result = run(
        "why did the pipeline fail?",
        MockModel(),
        lambda tool, args: server.call_tool(tool, args, audit=False),
        dag_id="dataops_daily_pipeline",
        task_id="dbt_build",
        namespace="airflow",
        project_dir=str(tmp_path),
    )
    assert len(result["selected_tools"]) == 3
    assert set(result["evidence"]) == set(result["selected_tools"])
