from __future__ import annotations

from typing import Any, Callable

from agents.model import Model
from gateway.catalog import TOOL_SPECS


def run(question: str, model: Model, call_tool: Callable[..., Any], **defaults: Any) -> dict[str, Any]:
    selected = model.plan(question)
    evidence: dict[str, Any] = {}
    for tool in selected:
        params = TOOL_SPECS.get(tool, {}).get("params", {})
        args = {key: defaults[key] for key in params if key in defaults}
        try:
            evidence[tool] = call_tool(tool, args)
        except PermissionError as exc:
            evidence[tool] = {"error": "denied", "detail": str(exc)}
    return {"question": question, "selected_tools": selected, "evidence": evidence}
