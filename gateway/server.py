from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

from gateway.catalog import READ_ONLY_TOOLS, TOOL_SPECS, WRITE_TOOLS
from servers.common.audit import emit
from servers.common.policy import ToolPolicy

policy = ToolPolicy(
    read_only_tools=set(READ_ONLY_TOOLS),
    write_tools=set(WRITE_TOOLS),
    approval_token=os.environ.get("MCP_APPROVAL_TOKEN"),
)
audit_path = Path(os.environ.get("MCP_AUDIT_LOG", ".runtime/audit.jsonl"))


def call_tool(
    name: str,
    args: dict[str, Any] | None = None,
    approval_token: str | None = None,
    audit: bool = True,
) -> Any:
    args = args or {}
    policy.check(name, approval_token)
    result = TOOL_SPECS[name]["fn"](**args)
    if audit:
        approved = name in WRITE_TOOLS and approval_token == policy.approval_token
        emit(audit_path, name, args, result, approved)
    return result


mcp_server = MCPServer("dataops-gateway")


def _make_wrapper(name: str):
    def wrapper(**kwargs):
        return call_tool(name, kwargs)

    wrapper.__name__ = name
    return wrapper


for _name, _spec in TOOL_SPECS.items():
    mcp_server.add_tool(
        _make_wrapper(_name),
        name=_name,
        description=_spec["description"],
    )


def tool_names() -> list[str]:
    return sorted(TOOL_SPECS)
