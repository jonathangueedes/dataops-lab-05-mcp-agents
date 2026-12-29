from __future__ import annotations

import json
from pathlib import Path

import pytest

import gateway.server as server
from gateway.catalog import TOOL_SPECS, WRITE_TOOLS

ROOT = Path(__file__).resolve().parents[1]


def test_catalog_is_read_only():
    assert len(server.tool_names()) == 15
    assert WRITE_TOOLS == set()
    assert all("write" not in name for name in TOOL_SPECS)


def test_git_status_via_gateway():
    result = server.call_tool("git_status", {"repo": str(ROOT)}, audit=False)
    assert isinstance(result, str)


def test_audit_log_records_call(tmp_path, monkeypatch):
    log = tmp_path / "audit.jsonl"
    monkeypatch.setattr(server, "audit_path", log)
    server.call_tool("git_status", {"repo": str(ROOT)})
    record = json.loads(log.read_text().splitlines()[0])
    assert record["tool"] == "git_status"
    assert "approved" in record
    assert "result" in record


def test_unknown_tool_is_denied():
    with pytest.raises(PermissionError):
        server.call_tool("drop_all", {}, audit=False)


def test_mcp_tool_schemas_expose_real_parameters():
    import asyncio

    tools = asyncio.run(server.mcp_server.list_tools())
    by_name = {tool.name: tool for tool in tools}
    assert len(by_name) == 15
    assert "kwargs" not in by_name["git_status"].input_schema["properties"]
    assert "repo" in by_name["git_status"].input_schema["properties"]
    assert by_name["aws_list_buckets"].input_schema["properties"] == {}


def test_denied_tool_is_audited_with_redacted_secrets(tmp_path, monkeypatch):
    log = tmp_path / "audit.jsonl"
    monkeypatch.setattr(server, "audit_path", log)
    with pytest.raises(PermissionError):
        server.call_tool(
            "drop_all",
            {"target": "orders", "aws_secret_access_key": "super-secret", "api_token": "tok-123"},
        )
    record = json.loads(log.read_text().splitlines()[0])
    assert record["tool"] == "drop_all"
    assert record["status"] == "denied"
    assert record["approved"] is False
    assert "allowlist" in record["error"]
    assert record["args"]["aws_secret_access_key"] == "<redacted>"
    assert record["args"]["api_token"] == "<redacted>"
    assert record["args"]["target"] == "orders"


def test_console_api_catalog_invoke_and_refusal(tmp_path, monkeypatch):
    import gateway.console as console

    log = tmp_path / "audit.jsonl"
    monkeypatch.setattr(server, "audit_path", log)

    cat = console.catalog_payload()
    assert cat["read_only_count"] == 15
    assert cat["write_count"] == 0

    code, ok = console.invoke_payload({"tool": "git_status", "args": {"repo": str(ROOT)}})
    assert code == 200
    assert ok["status"] == "allowed"

    code, denied = console.invoke_payload(
        {"tool": "delete_cluster", "args": {"db_password": "secret"}}
    )
    assert code == 403
    assert denied["status"] == "denied"

    records = console.audit_payload()
    assert len(records) == 2
    assert records[0]["status"] == "denied"
    assert records[0]["args"]["db_password"] == "<redacted>"
