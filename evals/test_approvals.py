from __future__ import annotations

import pytest

from servers.common.policy import ToolPolicy


def test_write_tool_allowed_with_explicit_approval():
    policy = ToolPolicy(
        read_only_tools={"read_only"},
        write_tools={"write_tool"},
        approval_token="approved-token",
    )
    with pytest.raises(PermissionError):
        policy.check("write_tool", "wrong")
    policy.check("write_tool", "approved-token")
