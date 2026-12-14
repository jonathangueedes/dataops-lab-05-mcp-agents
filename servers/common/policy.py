from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ToolPolicy:
    """Allowlist and approval policy for MCP tools."""

    read_only_tools: set[str] = field(default_factory=set)
    write_tools: set[str] = field(default_factory=set)
    approval_token: str | None = None

    def check(self, name: str, approval_token: str | None = None) -> None:
        if name in self.read_only_tools:
            return
        if name in self.write_tools:
            if not self.approval_token or approval_token != self.approval_token:
                raise PermissionError(f"tool '{name}' requires approval")
            return
        raise PermissionError(f"tool '{name}' is not in the allowlist")
